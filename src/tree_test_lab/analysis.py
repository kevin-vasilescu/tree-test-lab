"""Compute task, node, participant and overall metrics."""

from __future__ import annotations

from collections import Counter
from typing import Any

from tree_test_lab.attempts import (
    DIRECT_FAIL,
    DIRECT_SUCCESS,
    OUTCOMES,
    SKIPPED,
    dead_ends,
    first_click_correct,
    is_success,
    outcome,
)
from tree_test_lab.models import Config, Study
from tree_test_lab.stats import TOLERANCE, ratio, wilson
from tree_test_lab.tree import depth, on_path_set, summary

NO_ANSWER = "(no answer)"
NO_CLICK = "(no click)"


def _interval(k: int, n: int, conf: float) -> list[float] | None:
    w = wilson(k, n, conf)
    return None if w is None else [w[0], w[1]]


def _table(counts: Counter[str], n: int, mark: dict[str, str]) -> list[dict[str, Any]]:
    rows = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    return [{"node": k, "count": v, "share": ratio(v, n), "mark": mark.get(k, "")} for k, v in rows]


def common_paths(study: Study, task_id: str, limit: int = 5) -> list[dict[str, Any]]:
    """Most common click paths for a task, ordered by count then path."""
    c: Counter[str] = Counter(";".join(a.clicks) for a in study.attempts if a.task == task_id)
    rows = sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[:limit]
    return [{"path": p or NO_CLICK, "count": n} for p, n in rows]


def analyze(study: Study, config: Config | None = None) -> dict[str, Any]:
    """Analyze a study.

    Args:
        study: A validated study.
        config: Analysis configuration.

    Returns:
        A JSON-serializable dictionary with tasks, nodes, participants and overall figures.
    """
    cfg = config or Config()
    nodes = study.nodes
    conf = cfg.confidence
    tasks_out: list[dict[str, Any]] = []
    node_stats = {i: {"answers": 0, "wrong_answers": 0, "dead_end_visits": 0} for i in nodes}
    parts: dict[str, dict[str, int]] = {}
    tot = {"n": 0, "succ": 0, "direct": 0, "fc": 0}
    for tid in sorted(study.tasks):
        task = study.tasks[tid]
        att = [a for a in study.attempts if a.task == tid]
        n = len(att)
        oc: Counter[str] = Counter()
        dest: Counter[str] = Counter()
        first: Counter[str] = Counter()
        dead: Counter[str] = Counter()
        succ = fc = 0
        for a in att:
            o = outcome(nodes, task, a)
            oc[o] += 1
            succ += is_success(task, a)
            fc += first_click_correct(nodes, task, a)
            dest[a.answer or NO_ANSWER] += 1
            first[a.clicks[0] if a.clicks else NO_CLICK] += 1
            for d in dead_ends(nodes, task, a):
                dead[d] += 1
                node_stats[d]["dead_end_visits"] += 1
            if a.answer:
                node_stats[a.answer]["answers"] += 1
                if not is_success(task, a):
                    node_stats[a.answer]["wrong_answers"] += 1
            p = parts.setdefault(a.participant, {"attempts": 0, "successes": 0, "direct": 0, "skipped": 0})
            p["attempts"] += 1
            p["successes"] += is_success(task, a)
            p["direct"] += o in (DIRECT_SUCCESS, DIRECT_FAIL)
            p["skipped"] += o == SKIPPED
        path = on_path_set(nodes, task.correct)
        direct = oc[DIRECT_SUCCESS] + oc[DIRECT_FAIL]
        rate = ratio(succ, n)
        tot["n"] += n
        tot["succ"] += succ
        tot["direct"] += direct
        tot["fc"] += fc
        tasks_out.append(
            {
                "task": tid,
                "prompt": task.prompt,
                "correct": list(task.correct),
                "correct_depth": min(depth(nodes, c) for c in task.correct),
                "n": n,
                "successes": succ,
                "success_rate": rate,
                "success_ci": _interval(succ, n, conf),
                "directness": ratio(direct, n),
                "direct_success_rate": ratio(oc[DIRECT_SUCCESS], n),
                "first_click_rate": ratio(fc, n),
                "first_click_ci": _interval(fc, n, conf),
                "outcomes": {o: oc[o] for o in OUTCOMES},
                "skipped": oc[SKIPPED],
                "flagged": rate is not None and rate < cfg.threshold - TOLERANCE,
                "destinations": _table(
                    dest, n, {k: ("correct" if k in task.correct else "wrong") for k in dest if k != NO_ANSWER}
                ),
                "first_clicks": _table(
                    first, n, {k: ("on-path" if k in path else "off-path") for k in first if k != NO_CLICK}
                ),
                "dead_end_nodes": [
                    {"node": k, "visits": v} for k, v in sorted(dead.items(), key=lambda kv: (-kv[1], kv[0]))
                ],
            }
        )
    people = sorted(parts)
    tasks_rates = [t["success_rate"] for t in tasks_out if t["success_rate"] is not None]
    overall = {
        "participants": len(people),
        "tasks": len(study.tasks),
        "attempts": tot["n"],
        "success_rate": ratio(tot["succ"], tot["n"]),
        "success_ci": _interval(tot["succ"], tot["n"], conf),
        "mean_task_success": sum(tasks_rates) / len(tasks_rates) if tasks_rates else None,
        "directness": ratio(tot["direct"], tot["n"]),
        "first_click_rate": ratio(tot["fc"], tot["n"]),
    }
    return {
        "study": study.name,
        "config": {
            "threshold": cfg.threshold,
            "confidence": cfg.confidence,
            "min_participants": cfg.min_participants,
        },
        "tree": summary(nodes),
        "overall": overall,
        "flagged_tasks": [t["task"] for t in tasks_out if t["flagged"]],
        "tasks": tasks_out,
        "nodes": [
            {"id": i, "depth": depth(nodes, i), "label": nodes[i].label, **node_stats[i]}
            for i in sorted(nodes)
        ],
        "participants": [{"participant": p, **parts[p]} for p in people],
        "warnings": list(study.warnings),
    }
