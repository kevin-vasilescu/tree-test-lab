"""Markdown report."""

from __future__ import annotations

from typing import Any

from tree_test_lab.report.text import headline, pct

FOOTER = (
    "Assumptions and limitations: these results describe one tree, one set of task wordings and one "
    "sample. They are inputs to design judgment, not proof that a structure is good or bad. Small "
    "samples are unstable. Wilson intervals assume independent participants and similar task "
    "difficulty across them. Participant ids must be codes, never names."
)


def _table(head: list[str], rows: list[list[str]]) -> list[str]:
    out = ["| " + " | ".join(head) + " |", "|" + "|".join("---" for _ in head) + "|"]
    out.extend("| " + " | ".join(c.replace("|", "\\|") for c in r) + " |" for r in rows)
    return [*out, ""]


def _ci(rate: float | None, ci: list[float] | None) -> str:
    return pct(rate) + (f" ({pct(ci[0])} to {pct(ci[1])})" if ci else "")


def render_markdown(result: dict[str, Any]) -> str:
    """Render the Markdown report."""
    cfg, tr = result["config"], result["tree"]
    out = [f"# Tree test report: {result['study']}", ""]
    out += [
        f"- Participants: {result['overall']['participants']}",
        f"- Tasks: {result['overall']['tasks']}",
        f"- Attempts: {result['overall']['attempts']}",
        f"- Threshold: {cfg['threshold']}, confidence: {cfg['confidence']}, "
        f"minimum participants: {cfg['min_participants']}",
        "",
        "## Headline",
        "",
        headline(result),
        "",
        "## Tree summary",
        "",
        f"{tr['nodes']} nodes, {tr['top_level']} top-level, {tr['leaves']} leaves, max depth {tr['max_depth']}.",
        "",
        "## Tasks",
        "",
    ]
    out += _table(
        ["Task", "n", "Success", "Directness", "Direct success", "First click", "Skipped", "Flagged"],
        [
            [
                t["task"], str(t["n"]), _ci(t["success_rate"], t["success_ci"]), pct(t["directness"]),
                pct(t["direct_success_rate"]), _ci(t["first_click_rate"], t["first_click_ci"]),
                str(t["skipped"]), "yes" if t["flagged"] else "no",
            ]
            for t in result["tasks"]
        ],
    )  # fmt: skip
    for t in result["tasks"]:
        out += [f"### {t['task']}: {t['prompt']}", "", f"Correct: {', '.join(t['correct'])}", ""]
        out += _table(
            ["Destination", "Count", "Share", "Mark"],
            [[d["node"], str(d["count"]), pct(d["share"]), d["mark"]] for d in t["destinations"][:5]],
        )
        out += _table(
            ["First click", "Count", "Share", "Mark"],
            [[d["node"], str(d["count"]), pct(d["share"]), d["mark"]] for d in t["first_clicks"][:5]],
        )
        if t["dead_end_nodes"]:
            out.append("Dead-end nodes: " + ", ".join(f"{d['node']} ({d['visits']})" for d in t["dead_end_nodes"][:5]))
            out.append("")
    out += ["## Nodes", ""]
    out += _table(
        ["Id", "Depth", "Label", "Answers", "Wrong answers", "Dead-end visits"],
        [[n["id"], str(n["depth"]), n["label"], str(n["answers"]), str(n["wrong_answers"]), str(n["dead_end_visits"])] for n in result["nodes"]],
    )
    out += ["## Participants", ""]
    out += _table(
        ["Participant", "Attempts", "Successes", "Direct", "Skipped"],
        [[p["participant"], str(p["attempts"]), str(p["successes"]), str(p["direct"]), str(p["skipped"])] for p in result["participants"]],
    )
    if result["warnings"]:
        out += ["## Warnings", "", *[f"- {w}" for w in result["warnings"]], ""]
    out += ["## Assumptions and limitations", "", FOOTER, ""]
    return "\n".join(out)
