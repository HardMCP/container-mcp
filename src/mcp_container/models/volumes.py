"""Volume model."""

from __future__ import annotations

from mcp_container.models.base import PortainerModel


class Volume(PortainerModel):
    name: str
    driver: str = ""
    mountpoint: str = ""
    created: str = ""
    labels: dict[str, str] = {}

    @classmethod
    def from_api(cls, data: dict) -> Volume:
        return cls(
            name=data.get("Name", ""),
            driver=data.get("Driver", ""),
            mountpoint=data.get("Mountpoint", ""),
            created=data.get("CreatedAt", ""),
            labels=data.get("Labels") or {},
        )

    def __str__(self) -> str:
        label_str = ", ".join(f"{k}={v}" for k, v in self.labels.items()) if self.labels else "none"
        return (
            f"===\n"
            f"name: {self.name}\n"
            f"driver: {self.driver}\n"
            f"mountpoint: {self.mountpoint}\n"
            f"labels: {label_str}\n"
            f"==="
        )
