"""Configuration — env-based provider config."""

from __future__ import annotations

import os
import re
from functools import lru_cache
from typing import Any


def parse_providers(prefix: str) -> dict[str, dict[str, Any]]:
    """Parse {PREFIX}__{NAME}__{FIELD} env vars into named config dicts."""
    pattern = re.compile(rf"^{prefix}__(\w+)__(\w+)$", re.IGNORECASE)
    providers: dict[str, dict[str, Any]] = {}
    for key, value in os.environ.items():
        m = pattern.match(key)
        if m:
            name = m.group(1).lower()
            field = m.group(2).lower()
            providers.setdefault(name, {})[field] = value
    return providers


@lru_cache
def _load_providers() -> dict[str, dict[str, Any]]:
    """Load all container provider configs."""
    return parse_providers("CONTAINER_PROVIDER")


def get_provider_names() -> list[str]:
    """Return all configured provider instance names."""
    return list(_load_providers().keys())


def get_provider_config(name: str = "") -> dict[str, Any]:
    """Get config dict for a named provider."""
    providers = _load_providers()
    if not providers:
        raise RuntimeError(
            "No container providers configured. Set CONTAINER_PROVIDER__<NAME>__<FIELD> env vars."
        )
    if not name:
        name = next(iter(providers))
    if name not in providers:
        raise RuntimeError(
            f"Container provider '{name}' not found. Available: {', '.join(providers)}"
        )
    return providers[name]


_clients: dict[str, Any] = {}

_REGISTRY: dict[str, type] = {}


def _get_registry() -> dict[str, type]:
    if not _REGISTRY:
        from mcp_container.clients.portainer import PortainerClient
        _REGISTRY["portainer"] = PortainerClient
    return _REGISTRY


def get_client(name: str = ""):
    """Get or create a ContainerClient for the named provider."""
    cfg = get_provider_config(name)
    resolved = name or next(iter(_load_providers()))
    if resolved not in _clients:
        ptype = cfg.get("type", "portainer").lower()
        registry = _get_registry()
        cls = registry.get(ptype)
        if cls is None:
            raise ValueError(
                f"Unknown provider type '{ptype}' for CONTAINER_PROVIDER__{resolved.upper()}. "
                f"Supported: {', '.join(registry)}"
            )
        _clients[resolved] = cls(cfg, name=resolved)
    return _clients[resolved]


def get_all_clients() -> dict[str, Any]:
    """Get all configured clients."""
    return {name: get_client(name) for name in get_provider_names()}
