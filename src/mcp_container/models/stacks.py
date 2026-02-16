"""Stack model."""

from __future__ import annotations

from mcp_container.models.base import PortainerModel


class GitConfig(PortainerModel):
    repo_url: str = ""
    branch: str = ""
    compose_path: str = ""


class Stack(PortainerModel):
    id: int
    name: str
    type: int
    status: int
    endpoint_id: int
    creation_date: int = 0
    env: list[dict] = []
    git_config: GitConfig | None = None

    @classmethod
    def from_api(cls, data: dict) -> Stack:
        git = data.get("GitConfig")
        git_config = None
        if git:
            git_config = GitConfig(
                repo_url=git.get("URL", ""),
                branch=git.get("ReferenceName", ""),
                compose_path=git.get("ConfigFilePath", ""),
            )
        return cls(
            id=data.get("Id", 0),
            name=data.get("Name", ""),
            type=data.get("Type", 0),
            status=data.get("Status", 0),
            endpoint_id=data.get("EndpointId", 0),
            creation_date=data.get("CreationDate", 0),
            env=data.get("Env", []),
            git_config=git_config,
        )

    def __str__(self) -> str:
        lines = [
            "===",
            f"id: {self.id}",
            f"name: {self.name}",
            f"type: {self.type}",
            f"status: {self.status}",
            f"endpoint_id: {self.endpoint_id}",
            f"creation_date: {self.creation_date}",
        ]
        if self.env:
            env_str = ", ".join(f"{e.get('name', '')}={e.get('value', '')}" for e in self.env)
            lines.append(f"env: {env_str}")
        if self.git_config:
            lines.append(f"git_repo: {self.git_config.repo_url}")
            lines.append(f"git_branch: {self.git_config.branch}")
            lines.append(f"git_compose: {self.git_config.compose_path}")
        lines.append("===")
        return "\n".join(lines)
