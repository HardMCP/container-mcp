"""Security tests — verify permission system controls tool registration."""

import pytest

from hardmcp.permissions import PermissionCategory, PermissionConfig, is_tool_permitted


class TestPermissionSystem:
    """Verify that the permission system correctly gates tools."""

    def test_delete_denied_by_default(self):
        """Default config denies DELETE tools."""
        config = PermissionConfig()  # defaults: read=True, write=True, delete=False
        assert not is_tool_permitted("delete_stack", PermissionCategory.DELETE, config)
        assert not is_tool_permitted("kill_container", PermissionCategory.DELETE, config)

    def test_read_write_allowed_by_default(self):
        """Default config allows READ and WRITE tools."""
        config = PermissionConfig()
        assert is_tool_permitted("list_stacks", PermissionCategory.READ, config)
        assert is_tool_permitted("create_stack", PermissionCategory.WRITE, config)
        assert is_tool_permitted("exec_container", PermissionCategory.WRITE, config)

    def test_atomic_deny_overrides_meta(self):
        """Atomic deny wins over meta category."""
        config = PermissionConfig(write=True, deny_tools=frozenset({"exec_container"}))
        assert not is_tool_permitted("exec_container", PermissionCategory.WRITE, config)
        # Other write tools still allowed
        assert is_tool_permitted("create_stack", PermissionCategory.WRITE, config)

    def test_atomic_allow_overrides_meta(self):
        """Atomic allow overrides meta category denial."""
        config = PermissionConfig(delete=False, allow_tools=frozenset({"delete_stack"}))
        assert is_tool_permitted("delete_stack", PermissionCategory.DELETE, config)
        # Other delete tools still denied
        assert not is_tool_permitted("kill_container", PermissionCategory.DELETE, config)

    def test_deny_beats_allow(self):
        """Atomic deny beats atomic allow."""
        config = PermissionConfig(
            allow_tools=frozenset({"exec_container"}),
            deny_tools=frozenset({"exec_container"}),
        )
        assert not is_tool_permitted("exec_container", PermissionCategory.WRITE, config)
