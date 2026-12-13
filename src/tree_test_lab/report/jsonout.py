"""JSON report."""

from __future__ import annotations

import json
from typing import Any


def _round(x: Any) -> Any:
    if isinstance(x, float):
        return round(x, 6)
    if isinstance(x, list):
        return [_round(i) for i in x]
    if isinstance(x, dict):
        return {k: _round(v) for k, v in x.items()}
    return x


def render_json(result: dict[str, Any]) -> str:
    """Render deterministic JSON (sorted keys, 6 decimals, LF ending)."""
    return json.dumps(_round(result), indent=2, sort_keys=True, ensure_ascii=False) + "\n"
