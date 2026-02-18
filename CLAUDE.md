# mcp-container — MCP Server for Portainer API

An MCP server providing tools to manage Docker infrastructure through Portainer's API v2.

**Primary workflow:** Agent pushes code to GitLab → opens MR → user reviews → agent merges → agent creates/updates Portainer stack from the GitLab repo.

## Configuration

| Env Var Pattern | Description | Required |
|---------|-------------|----------|
| `CONTAINER_PROVIDER__{NAME}__TYPE` | Provider type (e.g. `portainer`) | Yes |
| `CONTAINER_PROVIDER__{NAME}__URL` | Portainer URL (e.g. `https://portainer.example.com`) | Yes |
| `CONTAINER_PROVIDER__{NAME}__TOKEN` | Portainer API key | Yes |
| `CONTAINER_PROVIDER__{NAME}__GIT_USERNAME` | Git username for private repo auth | For private repos |
| `CONTAINER_PROVIDER__{NAME}__GIT_TOKEN_REPO_READ` | Git PAT (read-only) for private repo auth | For private repos |

Git credentials are loaded from config automatically — **never passed as tool arguments**.

### ⚠️ Git Token Security

The git token is sent in **plaintext** in the request body to Portainer when creating or
updating git-based stacks. This is a Portainer API requirement. The token **must** be
scoped to **read-only** (`read_repository` on GitLab, or equivalent). After initial stack
creation, use `redeploy_stack` which uses Portainer's stored credentials and does not
re-send the token. See `PROVIDERS.md` for full details.

## Available Tools

### Endpoints (read-only)
- `list_endpoints` — List all Docker environments/endpoints
- `get_endpoint(endpoint_id)` — Get endpoint details

### Stacks (full lifecycle, NO delete)

**Git-based (primary):**
- `create_stack(endpoint_id, name, repo_url, compose_file_path?, branch_ref?, env?)` — Create stack from git repo
- `update_stack(endpoint_id, stack_id, repo_url, compose_file_path?, branch_ref?, env?, prune?, pull_image?)` — Update stack from git repo
- `redeploy_stack(stack_id, endpoint_id, pull_image?, env?)` — Git-pull + redeploy existing git-based stack (use after merging MR)

**Inline (fallback):**
- `create_stack_inline(endpoint_id, name, stack_file_content, env?)` — Create from compose string
- `update_stack_inline(stack_id, endpoint_id, stack_file_content, env?, prune?, pull_image?)` — Update with compose string

**Common:**
- `list_stacks(endpoint_id?)` — List stacks, optionally filtered by endpoint
- `get_stack(stack_id)` — Stack details
- `get_stack_file(stack_id)` — Get compose.yaml content
- `start_stack(stack_id, endpoint_id)` — Start a stopped stack
- `stop_stack(stack_id, endpoint_id)` — Stop a running stack

### Containers (inspect + start/stop/restart, NO delete, NO exec)
- `list_containers(endpoint_id, all?, status?, label?)` — List containers
- `get_container(endpoint_id, container_id)` — Inspect container
- `get_container_logs(endpoint_id, container_id, tail?, since?, timestamps?)` — Read logs
- `start_container(endpoint_id, container_id)` — Start container
- `stop_container(endpoint_id, container_id)` — Stop container
- `restart_container(endpoint_id, container_id)` — Restart container
- `get_container_stats(endpoint_id, container_id)` — CPU/memory/network stats

### Images (read-only)
- `list_images(endpoint_id)` — List images
- `get_image(endpoint_id, image_id)` — Image details

### Volumes (read-only)
- `list_volumes(endpoint_id)` — List volumes
- `get_volume(endpoint_id, volume_name)` — Volume details

### Networks (read-only)
- `list_networks(endpoint_id)` — List networks
- `get_network(endpoint_id, network_id)` — Network details

## 🔐 Portainer API Permissions

Portainer uses role-based access control. Minimum permissions required per operation:

| Operation | Required Permission |
|-----------|-------------------|
| List/get endpoints | Authenticated user |
| List/get/inspect stacks | Authenticated user with endpoint access |
| Create/update/redeploy stacks | Environment administrator or stack management permission on the endpoint |
| Start/stop stacks | Environment administrator or stack management permission on the endpoint |
| List/inspect/logs/stats containers | Authenticated user with endpoint access |
| Start/stop/restart containers | Environment administrator or appropriate access policy on the endpoint |
| List/get images, volumes, networks | Authenticated user with endpoint access |

**Note:** "Endpoint access" means the user has been granted access to the environment in Portainer's access control settings. "Environment administrator" is a per-endpoint role granting full control over that environment's resources.

## ⛔ Permission Model — BLOCKED Operations

The following are **explicitly NOT implemented** and will never be added:

- **NO `exec` into containers** — This is critical. No exec, no attach, no shell access.
- **NO delete operations** — Cannot delete stacks, containers, images, volumes, or networks.
- **NO user/team/registry management** — No access to Portainer admin functions.
- **NO settings changes** — Cannot modify Portainer configuration.

### Summary

| Resource | List | Get | Create | Update | Start/Stop | Redeploy | Delete | Exec |
|----------|------|-----|--------|--------|------------|----------|--------|------|
| Endpoints | ✅ | ✅ | ❌ | ❌ | ❌ | — | ❌ | — |
| Stacks | ✅ | ✅ | ✅ (git+inline) | ✅ (git+inline) | ✅ | ✅ | ❌ | — |
| Containers | ✅ | ✅ | ❌ | ❌ | ✅ | — | ❌ | ❌ |
| Images | ✅ | ✅ | ❌ | ❌ | — | — | ❌ | — |
| Volumes | ✅ | ✅ | ❌ | ❌ | — | — | ❌ | — |
| Networks | ✅ | ✅ | ❌ | ❌ | — | — | ❌ | — |

## Typical Deployment Flow

```
1. Agent pushes code to GitLab feature branch
2. Agent opens MR for review
3. User approves and agent merges
4. Agent calls create_stack() or redeploy_stack() pointing to the repo
5. Portainer pulls from GitLab and deploys
```

## Development

```bash
uv sync
uv run pytest
uv run mcp-container  # Run the MCP server
```
