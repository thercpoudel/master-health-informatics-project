"""Shared helpers for terminology tools.

Keeps the individual tool modules focused on OCL semantics rather than
boilerplate: JSON serialisation, uniform error-to-string handling, and a
couple of small parsing helpers reused across concepts, mappings and search.
"""

from __future__ import annotations

import difflib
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


def backend_error(server: str, exc: OCLError) -> str:
    """Like :func:`error_text`, naming whichever terminology server failed."""
    return f"Terminology error ({server}): {exc}"


# Lexical similarity shared by terminology_suggest and terminology_compare.
# A transparent 0-1 *retrieval* signal (difflib ratio plus a token-overlap
# bonus), not a clinical judgement: the calling model makes the final call.
def _normalise(text: str) -> str:
    return " ".join((text or "").lower().split())


def similarity(a: str, b: str) -> float:
    """Lexical similarity in [0, 1] between two names."""
    na, nb = _normalise(a), _normalise(b)
    if not na or not nb:
        return 0.0
    if na == nb:
        return 1.0
    base = difflib.SequenceMatcher(None, na, nb).ratio()
    # Token-overlap bonus so "high blood pressure" ~ "blood pressure high".
    ta, tb = set(na.split()), set(nb.split())
    overlap = len(ta & tb) / len(ta | tb) if (ta | tb) else 0.0
    return round(max(base, 0.5 * base + 0.5 * overlap), 3)


def confidence_band(score: float) -> str:
    if score >= 0.9:
        return "high"
    if score >= 0.7:
        return "moderate"
    if score >= 0.5:
        return "low"
    return "very low"
