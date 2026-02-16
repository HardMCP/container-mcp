"""Network model."""

from __future__ import annotations

from mcp_container.models.base import PortainerModel


class Network(PortainerModel):
    id: str
    name: str
    driver: str = ""
    scope: str = ""
    containers: list[str] = []

    @classmethod
    def from_api(cls, data: dict) -> Network:
        containers_map = data.get("Containers") or {}
        container_names = [c.get("Name", "") for c in containers_map.values()] if isinstance(containers_map, dict) else []
        return cls(
            id=data.get("Id", ""),
            name=data.get("Name", ""),
            driver=data.get("Driver", ""),
            scope=data.get("Scope", ""),
            containers=container_names,
        )

    def __str__(self) -> str:
        cont = ", ".join(self.containers) if self.containers else "none"
        return (
            f"===\n"
            f"id: {self.id[:12]}\n"
            f"name: {self.name}\n"
            f"driver: {self.driver}\n"
            f"scope: {self.scope}\n"
            f"containers: {cont}\n"
            f"==="
        )
