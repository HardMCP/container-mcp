"""Base model with auto-generated text representation."""

from __future__ import annotations

from pydantic import BaseModel


# Fields whose values go after the --- separator
_BODY_FIELDS = {"description", "body", "content", "details", "notes"}


class MCPBaseModel(BaseModel):
    """Base model with structured text output."""
    """Base for all Portainer models — provides __str__ in === delimited format."""

    def __str__(self) -> str:
        header_lines: list[str] = []
        body_lines: list[str] = []

        for name, value in self:
            if name in _BODY_FIELDS:
                body_lines.append(str(value))
            else:
                header_lines.append(f"{name}: {value}")

        parts = ["==="]
        parts.extend(header_lines)
        if body_lines:
            parts.append("---")
            parts.extend(body_lines)
        parts.append("===")
        return "\n".join(parts)
