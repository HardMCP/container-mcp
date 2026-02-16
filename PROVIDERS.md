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
| `TOKEN` | Yes | API key |
| `GIT_USERNAME` | No | Git username for stack deployments |
| `GIT_TOKEN` | No | Git token for stack deployments |

## Example

```yaml
environment:
  CONTAINER_PROVIDER__PROD__TYPE: portainer
  CONTAINER_PROVIDER__PROD__URL: https://portainer.example.com
  CONTAINER_PROVIDER__PROD__TOKEN: ${PORTAINER_API_KEY}
  CONTAINER_PROVIDER__PROD__GIT_USERNAME: deploy-bot
  CONTAINER_PROVIDER__PROD__GIT_TOKEN: ${GIT_TOKEN}
```

## Backward Compatibility

Legacy `PORTAINER_*` env vars (`PORTAINER_API_KEY`, `PORTAINER_BASE_URL`) are auto-detected as a `default` instance.
