"""Plain-text report and headline."""

from __future__ import annotations

from typing import Any


def pct(x: float | None) -> str:
    """Format a proportion as a whole percentage, rounding half up."""
    return "n/a" if x is None else f"{int(x * 100 + 0.5 + 1e-9)}%"


def headline(result: dict[str, Any]) -> str:
    """One-paragraph plain-English headline."""
    o = result["overall"]
    thr = result["config"]["threshold"]
    conf = f"{result['config']['confidence'] * 100:.4g}"
    ci = o["success_ci"]
    ci_txt = f" ({conf}% CI {pct(ci[0])} to {pct(ci[1])})" if ci else ""
    flagged = result["flagged_tasks"]
    thr_txt = f"{thr * 100:.4g}%"
    if flagged:
        word = "task" if len(flagged) == 1 else "tasks"
        tail = f"{len(flagged)} {word} below the {thr_txt} threshold: {', '.join(flagged)}."
    else:
        tail = f"No task below the {thr_txt} threshold."
    return (
        f"{o['participants']} participants, {o['tasks']} tasks. Overall success {pct(o['success_rate'])}"
        f"{ci_txt}, directness {pct(o['directness'])}, first click correct "
        f"{pct(o['first_click_rate'])}. {tail}"
    )


def _row(cells: list[str], widths: list[int]) -> str:
    return "  ".join(c.ljust(w) for c, w in zip(cells, widths, strict=True)).rstrip()


def task_rows(result: dict[str, Any]) -> list[list[str]]:
    """Task table rows (header first)."""
    rows = [["task", "n", "success", "directness", "direct_success", "first_click", "skipped", "flagged"]]
    for t in result["tasks"]:
        ci = t["success_ci"]
        s = pct(t["success_rate"]) + (f" [{pct(ci[0])}-{pct(ci[1])}]" if ci else "")
        rows.append(
            [
                t["task"],
                str(t["n"]),
                s,
                pct(t["directness"]),
                pct(t["direct_success_rate"]),
                pct(t["first_click_rate"]),
                str(t["skipped"]),
                "yes" if t["flagged"] else "no",
            ]
        )
    return rows


def top_wrong(result: dict[str, Any], limit: int = 5) -> list[tuple[str, str, int, float | None]]:
    """Most common wrong destinations across tasks: (task, node, count, share)."""
    rows = [
        (t["task"], d["node"], d["count"], d["share"])
        for t in result["tasks"]
        for d in t["destinations"]
        if d["mark"] == "wrong"
    ]
    rows.sort(key=lambda r: (-r[2], r[0], r[1]))
    return rows[:limit]


def render_text(result: dict[str, Any]) -> str:
    """Render the text report."""
    rows = task_rows(result)
    widths = [max(len(r[i]) for r in rows) for i in range(len(rows[0]))]
    out = [f"Study: {result['study']}", "", headline(result), "", *[_row(r, widths) for r in rows], ""]
    if result["flagged_tasks"]:
        out.append("Flagged tasks:")
        for t in result["tasks"]:
            if t["flagged"]:
                out.append(f"  {t['task']}: {t['prompt']} (success {pct(t['success_rate'])})")
        out.append("")
    wrong = top_wrong(result)
    if wrong:
        out.append("Top wrong destinations:")
        for task, node, count, share in wrong:
            out.append(f"  {task}: {node} chosen {count} times ({pct(share)})")
        out.append("")
    if result["warnings"]:
        out.append("Warnings:")
        out.extend(f"  {w}" for w in result["warnings"])
        out.append("")
    return "\n".join(out).rstrip("\n") + "\n"
