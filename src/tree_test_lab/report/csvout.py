"""CSV tables."""

from __future__ import annotations

import csv
import io
from typing import Any


def _fmt(x: Any) -> str:
    if x is None:
        return ""
    if isinstance(x, float):
        return f"{x:.6f}"
    if isinstance(x, bool):
        return "true" if x else "false"
    return str(x)


def to_csv(header: list[str], rows: list[list[Any]]) -> str:
    """Serialize rows to CSV text with LF endings."""
    buf = io.StringIO()
    wr = csv.writer(buf, lineterminator="\n")
    wr.writerow(header)
    for r in rows:
        wr.writerow([_fmt(c) for c in r])
    return buf.getvalue()


def tasks_csv(result: dict[str, Any]) -> str:
    """Task table."""
    head = [
        "task", "n", "successes", "success_rate", "success_low", "success_high", "directness",
        "direct_success_rate", "first_click_rate", "first_click_low", "first_click_high",
        "skipped", "flagged",
    ]  # fmt: skip
    rows = []
    for t in result["tasks"]:
        s = t["success_ci"] or [None, None]
        f = t["first_click_ci"] or [None, None]
        rows.append([
            t["task"], t["n"], t["successes"], t["success_rate"], s[0], s[1], t["directness"],
            t["direct_success_rate"], t["first_click_rate"], f[0], f[1], t["skipped"], t["flagged"],
        ])  # fmt: skip
    return to_csv(head, rows)


def participants_csv(result: dict[str, Any]) -> str:
    """Participant table."""
    cols = ["participant", "attempts", "successes", "direct", "skipped"]
    return to_csv(cols, [[p[c] for c in cols] for p in result["participants"]])


def destinations_csv(result: dict[str, Any]) -> str:
    """Destination table for all tasks."""
    rows = [[t["task"], d["node"], d["count"], d["share"], d["mark"]] for t in result["tasks"] for d in t["destinations"]]
    return to_csv(["task", "destination", "count", "share", "mark"], rows)


def first_clicks_csv(result: dict[str, Any]) -> str:
    """First-click table for all tasks."""
    rows = [[t["task"], d["node"], d["count"], d["share"], d["mark"]] for t in result["tasks"] for d in t["first_clicks"]]
    return to_csv(["task", "first_click", "count", "share", "mark"], rows)


def nodes_csv(result: dict[str, Any]) -> str:
    """Node table."""
    cols = ["id", "depth", "label", "answers", "wrong_answers", "dead_end_visits"]
    return to_csv(cols, [[n[c] for c in cols] for n in result["nodes"]])
