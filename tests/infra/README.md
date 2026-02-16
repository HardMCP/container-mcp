# Integration Test Infrastructure

Self-contained environment for running live integration tests.

## Quick Start

```bash
# 1. Start Portainer CE
docker compose -f tests/infra/docker-compose.yml up -d

# 2. Bootstrap (creates admin user + API key, writes .env.test)
./tests/infra/setup.sh

# 3. Run integration tests
env $(cat .env.test | xargs) uv run pytest tests/test_integration.py -v

# 4. Tear down
docker compose -f tests/infra/docker-compose.yml down -v
```

## What setup.sh does

1. Waits for Portainer to be healthy
2. Creates an admin user (`admin` / `IntegrationTest123!`)
3. Authenticates and generates an API key
4. Writes `.env.test` with `PORTAINER_API_KEY` and `PORTAINER_BASE_URL`

If admin already exists (re-running setup), it skips creation and just generates a new API key.

## Remote Docker Host

To run against a remote Docker host:

```bash
# Start on remote
docker --context my-remote compose -f tests/infra/docker-compose.yml up -d

# Setup with remote URL
./tests/infra/setup.sh http://remote-host:19000
```
