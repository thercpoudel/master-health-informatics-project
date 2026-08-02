"""Shared helpers for terminology tools.

Keeps the individual tool modules focused on OCL semantics rather than
boilerplate: JSON serialisation, uniform error-to-string handling, and a
couple of small parsing helpers reused across concepts, mappings and search.
"""

from __future__ import annotations

import json
from typing import Any
from urllib.parse import urlparse

from ..exceptions import OCLError


def as_json(payload: Any) -> str:
    """Serialise a tool result as pretty JSON (UTF-8, non-ASCII preserved).

    ``ensure_ascii=False`` keeps Nepali (Devanagari) text readable rather than
    escaping it to ``\\uXXXX``.
    """
    return json.dumps(payload, indent=2, ensure_ascii=False)


def error_text(exc: OCLError) -> str:
    """Render an OCL error as a short, model-actionable string."""
    return f"OCL error: {exc}"


def owner_kind(owner_type: str | None) -> str:
    """Map an OCL owner_type to its URL segment (Organization->orgs)."""
    return "users" if (owner_type or "").lower() == "user" else "orgs"


def parse_concept_url(url: str) -> dict[str, str] | None:
    """Split an OCL concept URL into its owner / source / code parts.

    ``/orgs/IHIMS/sources/OPTION/concepts/840720007/`` ->
    ``{"owner_kind": "orgs", "owner": "IHIMS", "source": "OPTION",
    "code": "840720007"}``. Returns ``None`` if the URL does not match the
    expected shape.
    """
    if not url:
        return None
    parts = [p for p in urlparse(url).path.split("/") if p]
    try:
        c_index = parts.index("concepts")
        s_index = parts.index("sources")
    except ValueError:
        return None
    if c_index + 1 >= len(parts):
        return None
    return {
        "owner_kind": parts[0],
        "owner": parts[1],
        "source": parts[s_index + 1],
        "code": parts[c_index + 1],
    }
