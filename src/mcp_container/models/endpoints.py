"""Endpoint model."""

from __future__ import annotations

from mcp_container.models.base import PortainerModel


class Endpoint(PortainerModel):
    id: int
    name: str
    type: int
    url: str
    status: int
    public_url: str = ""

    @classmethod
    def from_api(cls, data: dict) -> Endpoint:
        return cls(
            id=data.get("Id", 0),
            name=data.get("Name", ""),
            type=data.get("Type", 0),
            url=data.get("URL", ""),
            status=data.get("Status", 0),
            public_url=data.get("PublicURL", ""),
        )
