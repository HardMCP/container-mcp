"""Image model."""

from __future__ import annotations

from mcp_container.models.base import PortainerModel


class Image(PortainerModel):
    id: str
    tags: list[str] = []
    size_mb: float = 0.0
    created: int = 0

    @classmethod
    def from_api(cls, data: dict) -> Image:
        return cls(
            id=data.get("Id", ""),
            tags=data.get("RepoTags") or [],
            size_mb=round(data.get("Size", 0) / (1024 * 1024), 2),
            created=data.get("Created", 0),
        )

    def __str__(self) -> str:
        tags = ", ".join(self.tags) if self.tags else "untagged"
        return (
            f"===\n"
            f"id: {self.id[:19]}\n"
            f"tags: {tags}\n"
            f"size: {self.size_mb}MB\n"
            f"created: {self.created}\n"
            f"==="
        )
