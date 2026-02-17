.PHONY: up-wiremock up-portainer test-wiremock test-portainer test down clean

# WireMock (Portainer API mocks)
up-wiremock:
	cd tests/wiremock && docker compose up -d --wait

test-wiremock: up-wiremock
	uv run pytest tests/test_wiremock_portainer.py tests/test_containers.py tests/test_stacks.py tests/test_endpoints.py tests/test_images.py tests/test_volumes.py tests/test_networks.py tests/test_models.py tests/test_batch.py tests/test_security.py -v --tb=short

# Portainer CE (real instance with docker:dind)
up-portainer:
	cd tests/portainer && docker compose up -d --wait

test-portainer: up-portainer
	uv run pytest tests/portainer/ -v --tb=short

# All tests
test: test-wiremock test-portainer

# Teardown
down:
	-cd tests/wiremock && docker compose down
	-cd tests/portainer && docker compose down

clean: down
	-cd tests/wiremock && docker compose rm -f
	-cd tests/portainer && docker compose rm -f -v
