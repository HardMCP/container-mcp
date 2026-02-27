"""Container provider registry."""

from __future__ import annotations

from hardmcp.config import ProviderConfig
from mcp_container.client import ContainerClient

REGISTRY: dict[str, type[ContainerClient]] = {}

_client: ContainerClient | None = None


def _ensure_registry() -> dict[str, type[ContainerClient]]:
    if not REGISTRY:
        from mcp_container.providers.portainer import PortainerClient

        REGISTRY["portainer"] = PortainerClient
    return REGISTRY


def create_client(config: ProviderConfig) -> ContainerClient:
    """Create a provider client from config."""
    registry = _ensure_registry()
    ptype = config.provider_type.lower() or "portainer"
    cls = registry.get(ptype)
    if cls is None:
        raise ValueError(
            f"Unknown container provider type '{ptype}'. Supported: {', '.join(registry)}"
        )
    global _client
    _client = cls(config)
    return _client


def get_client() -> ContainerClient:
    """Get the singleton client. Must call create_client() first."""
    if _client is None:
        raise RuntimeError("No container client initialized. Call create_client() first.")
    return _client
