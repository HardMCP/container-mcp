#!/bin/bash
# Run Prism mock integration tests for mcp-container
set -e
cd "$(dirname "$0")"

# Fetch specs if missing
if [ ! -f specs/portainer.json ]; then
    echo "Fetching Portainer spec..."
    bash fetch_specs.sh
fi

# Start Prism
echo "Starting Prism mock on port 4030..."
docker compose up -d
sleep 3  # Give Prism time to load the spec

# Run tests
echo "Running integration tests..."
cd ..
uv run pytest tests/integration/test_portainer.py -m integration -v "$@"
EXIT=$?

# Cleanup
echo "Stopping Prism..."
docker compose -f tests/docker-compose.yml down

exit $EXIT
