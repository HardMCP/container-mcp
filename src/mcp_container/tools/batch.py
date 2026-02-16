"""Anthropic Batch Export — generate JSONL for batch API processing."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path

from mcp_container.clients import get_client
from mcp_container.models.containers import Container

DEFAULT_BATCH_MODEL = os.environ.get("MCP_BATCH_MODEL", "claude-sonnet-4-20250514")

TEMPLATES = {
    "health_check": (
        "Analyze this container's health and resource usage. "
        "Flag any concerns about uptime, state, or configuration.\n\n{container_text}"
    ),
    "security_audit": (
        "Perform a security audit on this container. Check for common issues: "
        "running as root, exposed ports, privileged mode, outdated images.\n\n{container_text}"
    ),
    "optimize": (
        "Suggest optimizations for this container's resource usage, image size, "
        "networking, and deployment configuration.\n\n{container_text}"
    ),
}


async def export_container_batch(
    endpoint_id: int = 1,
    prompt_template: str = "health_check",
) -> str:
    """Fetch all containers and export as Anthropic JSONL batch file.

    Args:
        endpoint_id: Portainer endpoint ID.
        prompt_template: One of "health_check", "security_audit", "optimize".

    Returns:
        Path to the generated JSONL file.
    """
    template = TEMPLATES.get(prompt_template)
    if not template:
        raise ValueError(f"Unknown template '{prompt_template}'. Use: {', '.join(TEMPLATES)}")

    client = get_client()
    raw = await client.list_containers(endpoint_id, all=True)
    containers = [Container.from_api(c) for c in raw]

    out = Path(tempfile.mkdtemp()) / f"batch_{prompt_template}.jsonl"
    with out.open("w") as f:
        for container in containers:
            entry = {
                "custom_id": f"container-{container.id[:12]}",
                "params": {
                    "model": DEFAULT_BATCH_MODEL,
                    "max_tokens": 1024,
                    "messages": [
                        {
                            "role": "user",
                            "content": template.format(container_text=str(container)),
                        }
                    ],
                },
            }
            f.write(json.dumps(entry) + "\n")

    return str(out)
