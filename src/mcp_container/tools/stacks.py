"""Stack tools — full lifecycle management (no delete)."""

from fastmcp import FastMCP

from mcp_container.clients import get_client
from mcp_container.models.stacks import Stack


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def list_stacks(endpoint_id: int | None = None, provider: str = "") -> str:
        """List all stacks in Portainer, optionally filtered by endpoint.

        Requires: Authenticated user with endpoint access

        Args:
            endpoint_id: Filter stacks to a specific endpoint. If None, returns all stacks.
            provider: Provider instance name. Empty = default provider.
        """
        client = get_client(provider)
        data = await client.list_stacks()
        if endpoint_id is not None:
            data = [s for s in data if s.get("EndpointId") == endpoint_id]
        stacks = [Stack.from_api(s) for s in data]
        return "\n".join(str(s) for s in stacks)

    @mcp.tool()
    async def get_stack(stack_id: int, provider: str = "") -> str:
        """Get detailed information about a specific stack.

        Requires: Authenticated user with endpoint access

        Args:
            stack_id: The numeric ID of the stack.
            provider: Provider instance name. Empty = default provider.
        """
        client = get_client(provider)
        data = await client.get_stack(stack_id)
        return str(Stack.from_api(data))

    @mcp.tool()
    async def get_stack_file(stack_id: int, provider: str = "") -> str:
        """Get the compose.yaml content for a stack.

        Requires: Authenticated user with endpoint access

        Args:
            stack_id: The numeric ID of the stack.
            provider: Provider instance name. Empty = default provider.
        """
        client = get_client(provider)
        result = await client.get_stack_file(stack_id)
        return result.get("StackFileContent", "")

    @mcp.tool()
    async def create_stack(
        endpoint_id: int,
        name: str,
        repo_url: str,
        compose_file_path: str = "compose.yaml",
        branch_ref: str = "main",
        env: list[dict] | None = None,
        provider: str = "",
    ) -> str:
        """Create a new stack from a git repository (primary method).

        Requires: Environment administrator or stack management permission on the endpoint

        Security: If the provider has git credentials configured, the git token is sent
        in plaintext in the request body to Portainer. Use a read-only scoped token
        (e.g. read_repository). After creation, prefer redeploy_stack which uses
        Portainer's stored credentials and does not re-send the token.

        Args:
            endpoint_id: Target endpoint ID.
            name: Stack name.
            repo_url: Git repository URL.
            compose_file_path: Path to compose file in the repo.
            branch_ref: Branch name (default "main").
            env: Optional list of env vars, each as {"name": "KEY", "value": "VAL"}.
            provider: Provider instance name. Empty = default provider.
        """
        ref = branch_ref if branch_ref.startswith("refs/") else f"refs/heads/{branch_ref}"
        client = get_client(provider)
        data = await client.create_stack_git(endpoint_id, name, repo_url, ref, compose_file_path, env)
        return str(Stack.from_api(data))

    @mcp.tool()
    async def create_stack_inline(
        endpoint_id: int,
        name: str,
        stack_file_content: str,
        env: list[dict] | None = None,
        provider: str = "",
    ) -> str:
        """Create a new stack from inline docker-compose content (fallback method).

        Requires: Environment administrator or stack management permission on the endpoint

        Args:
            endpoint_id: Target endpoint ID.
            name: Stack name.
            stack_file_content: The full compose.yaml content.
            env: Optional list of env vars.
            provider: Provider instance name. Empty = default provider.
        """
        client = get_client(provider)
        data = await client.create_stack_string(endpoint_id, name, stack_file_content, env)
        return str(Stack.from_api(data))

    @mcp.tool()
    async def update_stack(
        endpoint_id: int,
        stack_id: int,
        repo_url: str,
        compose_file_path: str = "compose.yaml",
        branch_ref: str = "main",
        env: list[dict] | None = None,
        prune: bool = False,
        pull_image: bool = True,
        provider: str = "",
    ) -> str:
        """Update a stack by pulling latest from a git repository and redeploying.

        Requires: Environment administrator or stack management permission on the endpoint

        Security: Git credentials are sent in plaintext to Portainer (same as create_stack).
        Prefer redeploy_stack for routine updates — it uses Portainer's stored credentials.

        Args:
            stack_id: The stack ID to update.
            endpoint_id: The endpoint the stack belongs to.
            repo_url: Git repository URL.
            compose_file_path: Path to compose file in repo.
            branch_ref: Branch name.
            env: Optional new list of env vars.
            prune: Remove services not in the new compose file.
            pull_image: Pull latest images before redeploying.
            provider: Provider instance name. Empty = default provider.
        """
        ref = branch_ref if branch_ref.startswith("refs/") else f"refs/heads/{branch_ref}"
        client = get_client(provider)
        data = await client.update_stack_git(stack_id, endpoint_id, repo_url, ref, compose_file_path, env, prune, pull_image)
        return str(Stack.from_api(data))

    @mcp.tool()
    async def update_stack_inline(
        stack_id: int,
        endpoint_id: int,
        stack_file_content: str,
        env: list[dict] | None = None,
        prune: bool = False,
        pull_image: bool = False,
        provider: str = "",
    ) -> str:
        """Update a stack with inline compose content (fallback method).

        Requires: Environment administrator or stack management permission on the endpoint

        Args:
            stack_id: The stack ID to update.
            endpoint_id: The endpoint the stack belongs to.
            stack_file_content: New compose.yaml content.
            env: Optional new list of env vars.
            prune: Remove services not in the new compose file.
            pull_image: Pull latest images before redeploying.
            provider: Provider instance name. Empty = default provider.
        """
        client = get_client(provider)
        data = await client.update_stack_string(stack_id, endpoint_id, stack_file_content, env, prune, pull_image)
        return str(Stack.from_api(data))

    @mcp.tool()
    async def redeploy_stack(
        stack_id: int,
        endpoint_id: int,
        pull_image: bool = True,
        env: list[dict] | None = None,
        provider: str = "",
    ) -> str:
        """Git-pull and redeploy an existing git-based stack.

        Requires: Environment administrator or stack management permission on the endpoint

        Security: This is the preferred method for routine updates. Portainer uses its
        stored git credentials from the initial stack creation — no git token is sent
        in this request.

        Args:
            stack_id: The stack ID to redeploy.
            endpoint_id: The endpoint the stack belongs to.
            pull_image: Pull latest images.
            env: Optional updated env vars.
            provider: Provider instance name. Empty = default provider.
        """
        client = get_client(provider)
        data = await client.redeploy_stack(stack_id, endpoint_id, pull_image, env)
        return str(Stack.from_api(data))

    @mcp.tool()
    async def start_stack(stack_id: int, endpoint_id: int, provider: str = "") -> str:
        """Start a stopped stack.

        Requires: Environment administrator or stack management permission on the endpoint

        Args:
            stack_id: The stack ID.
            endpoint_id: The endpoint the stack belongs to.
            provider: Provider instance name. Empty = default provider.
        """
        client = get_client(provider)
        data = await client.start_stack(stack_id, endpoint_id)
        return str(Stack.from_api(data))

    @mcp.tool()
    async def stop_stack(stack_id: int, endpoint_id: int, provider: str = "") -> str:
        """Stop a running stack.

        Requires: Environment administrator or stack management permission on the endpoint

        Args:
            stack_id: The stack ID.
            endpoint_id: The endpoint the stack belongs to.
            provider: Provider instance name. Empty = default provider.
        """
        client = get_client(provider)
        data = await client.stop_stack(stack_id, endpoint_id)
        return str(Stack.from_api(data))
