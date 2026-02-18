# Container Providers

## Env Pattern

```
CONTAINER_PROVIDER__{INSTANCE}__{FIELD}=value
```

## Client Types

### `portainer`
| Field | Required | Description |
|-------|----------|-------------|
| `TYPE` | Yes | `portainer` |
| `URL` | Yes | Portainer base URL |
| `TOKEN` | Yes | Portainer API key |
| `GIT_USERNAME` | No | Git username for git-based stack deployments |
| `GIT_TOKEN` | No | Git PAT for git-based stack deployments |

### ⚠️ Git Credential Security

When deploying stacks from a git repository (`create_stack`, `update_stack`), the git
username and token are sent **in plaintext** in the HTTP request body to the Portainer API.
This is a Portainer API requirement — there is no alternative authentication mechanism
(no hashed tokens, no credential references by ID in CE).

**Portainer persists git credentials** on the stack object after creation. Subsequent
redeploys (`redeploy_stack`) do **not** require re-sending the token — Portainer uses
its stored credentials. Only initial stack creation and credential changes require the
token to be sent.

**To minimize risk:**

1. **Use a read-only token.** The git token should have **only `read_repository` scope**
   (GitLab) or equivalent read-only repo access. It only needs to clone — never push.

2. **Use a dedicated bot account.** Don't use a personal access token from a human account.

3. **Keep Portainer on an internal network.** The token travels from mcp-container to
   Portainer over HTTP. Ensure this traffic stays on a private Docker network or use HTTPS.

4. **Prefer `redeploy_stack` over `create_stack`.** After initial setup, redeploys use
   Portainer's stored credentials and never re-send the token.

## Example

```yaml
environment:
  CONTAINER_PROVIDER__PROD__TYPE: portainer
  CONTAINER_PROVIDER__PROD__URL: https://portainer.example.com
  CONTAINER_PROVIDER__PROD__TOKEN: ${PORTAINER_API_KEY}
  # Optional: only needed for git-based stack deployments.
  # Must be a read-only (read_repository) scoped token. See security note above.
  CONTAINER_PROVIDER__PROD__GIT_USERNAME: deploy-bot
  CONTAINER_PROVIDER__PROD__GIT_TOKEN: ${GIT_DEPLOY_TOKEN}
```

## Backward Compatibility

Legacy `PORTAINER_*` env vars (`PORTAINER_API_KEY`, `PORTAINER_BASE_URL`, `PORTAINER_GIT_USERNAME`, `PORTAINER_GIT_TOKEN`) are auto-detected as a `default` instance.
