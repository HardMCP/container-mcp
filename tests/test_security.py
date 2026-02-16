"""Security tests — verify blocked operations don't exist and secrets aren't leaked."""

import inspect

import pytest

from mcp_container.clients.portainer import PortainerClient
from mcp_container.config import Settings


class TestBlockedOperations:
    """Verify that dangerous operations are NOT implemented."""

    def test_no_exec_method(self):
        """No exec/attach methods on the client."""
        members = [name for name, _ in inspect.getmembers(PortainerClient)]
        for name in members:
            assert "exec" not in name.lower(), f"Blocked: {name} looks like exec"
            assert "attach" not in name.lower(), f"Blocked: {name} looks like attach"

    def test_no_delete_methods(self):
        """No delete methods on the client."""
        members = [name for name, _ in inspect.getmembers(PortainerClient)]
        for name in members:
            assert not name.startswith("delete_"), f"Blocked: {name} is a delete operation"
            assert not name.startswith("remove_"), f"Blocked: {name} is a remove operation"

    def test_no_http_delete(self):
        """Client source code should not contain any DELETE requests."""
        source = inspect.getsource(PortainerClient)
        assert ".delete(" not in source, "No HTTP DELETE calls allowed"


class TestSecretProtection:
    def test_secret_not_in_repr(self):
        settings = Settings(api_key="super-secret-key", base_url="http://localhost:9000")  # type: ignore
        repr_str = repr(settings)
        assert "super-secret-key" not in repr_str

    def test_secret_not_in_str(self):
        settings = Settings(api_key="super-secret-key", base_url="http://localhost:9000")  # type: ignore
        str_str = str(settings)
        assert "super-secret-key" not in str_str

    def test_secret_accessible_via_get_secret_value(self):
        settings = Settings(api_key="super-secret-key", base_url="http://localhost:9000")  # type: ignore
        assert settings.api_key.get_secret_value() == "super-secret-key"
