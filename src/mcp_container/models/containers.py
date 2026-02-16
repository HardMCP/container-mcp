"""Container models."""

from __future__ import annotations

from mcp_container.models.base import PortainerModel


class Container(PortainerModel):
    id: str
    name: str
    image: str
    state: str
    status: str
    created: int = 0
    ports: list[dict] = []
    stack_name: str = ""

    @classmethod
    def from_api(cls, data: dict) -> Container:
        names = data.get("Names", [])
        name = names[0].lstrip("/") if names else ""
        labels = data.get("Labels") or {}
        return cls(
            id=data.get("Id", ""),
            name=name,
            image=data.get("Image", ""),
            state=data.get("State", ""),
            status=data.get("Status", ""),
            created=data.get("Created", 0),
            ports=data.get("Ports", []),
            stack_name=labels.get("com.docker.compose.project", ""),
        )

    def __str__(self) -> str:
        port_str = ", ".join(
            f"{p.get('PublicPort', '?')}:{p.get('PrivatePort', '?')}/{p.get('Type', 'tcp')}"
            for p in self.ports
        ) if self.ports else "none"
        return (
            f"===\n"
            f"id: {self.id[:12]}\n"
            f"name: {self.name}\n"
            f"image: {self.image}\n"
            f"state: {self.state}\n"
            f"status: {self.status}\n"
            f"ports: {port_str}\n"
            f"stack: {self.stack_name}\n"
            f"==="
        )


class ContainerStats(PortainerModel):
    cpu_percent: float = 0.0
    memory_usage: int = 0
    memory_limit: int = 0
    network_rx: int = 0
    network_tx: int = 0

    @classmethod
    def from_api(cls, data: dict) -> ContainerStats:
        cpu_delta = 0.0
        cpu_stats = data.get("cpu_stats", {})
        precpu_stats = data.get("precpu_stats", {})
        cpu_usage = cpu_stats.get("cpu_usage", {}).get("total_usage", 0)
        precpu_usage = precpu_stats.get("cpu_usage", {}).get("total_usage", 0)
        system_delta = cpu_stats.get("system_cpu_usage", 0) - precpu_stats.get("system_cpu_usage", 0)
        num_cpus = cpu_stats.get("online_cpus", 1) or 1
        if system_delta > 0:
            cpu_delta = ((cpu_usage - precpu_usage) / system_delta) * num_cpus * 100.0

        mem = data.get("memory_stats", {})
        mem_usage = mem.get("usage", 0)
        mem_limit = mem.get("limit", 0)

        networks = data.get("networks", {})
        rx = sum(n.get("rx_bytes", 0) for n in networks.values())
        tx = sum(n.get("tx_bytes", 0) for n in networks.values())

        return cls(
            cpu_percent=round(cpu_delta, 2),
            memory_usage=mem_usage,
            memory_limit=mem_limit,
            network_rx=rx,
            network_tx=tx,
        )

    def __str__(self) -> str:
        mem_mb = self.memory_usage / (1024 * 1024)
        limit_mb = self.memory_limit / (1024 * 1024)
        return (
            f"===\n"
            f"cpu: {self.cpu_percent}%\n"
            f"memory: {mem_mb:.1f}MB / {limit_mb:.1f}MB\n"
            f"network_rx: {self.network_rx}\n"
            f"network_tx: {self.network_tx}\n"
            f"==="
        )
