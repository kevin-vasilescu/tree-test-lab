"""Per-attempt classification."""

from __future__ import annotations

from tree_test_lab.models import Attempt, Node, Task
from tree_test_lab.tree import on_path_set

DIRECT_SUCCESS = "DIRECT_SUCCESS"
INDIRECT_SUCCESS = "INDIRECT_SUCCESS"
DIRECT_FAIL = "DIRECT_FAIL"
INDIRECT_FAIL = "INDIRECT_FAIL"
SKIPPED = "SKIPPED"
OUTCOMES = (DIRECT_SUCCESS, INDIRECT_SUCCESS, DIRECT_FAIL, INDIRECT_FAIL, SKIPPED)


def is_direct(nodes: dict[str, Node], attempt: Attempt) -> bool:
    """True when the attempt descended straight down and ended on its last click."""
    c = attempt.clicks
    if not attempt.answer or not c:
        return False
    if nodes[c[0]].parent:
        return False
    if any(nodes[c[i]].parent != c[i - 1] for i in range(1, len(c))):
        return False
    return attempt.answer == c[-1]


def is_success(task: Task, attempt: Attempt) -> bool:
    """True when the answer is one of the task's correct nodes."""
    return bool(attempt.answer) and attempt.answer in task.correct


def outcome(nodes: dict[str, Node], task: Task, attempt: Attempt) -> str:
    """Classify an attempt into exactly one outcome."""
    if not attempt.answer:
        return SKIPPED
    direct = is_direct(nodes, attempt)
    if is_success(task, attempt):
        return DIRECT_SUCCESS if direct else INDIRECT_SUCCESS
    return DIRECT_FAIL if direct else INDIRECT_FAIL


def first_click_correct(nodes: dict[str, Node], task: Task, attempt: Attempt) -> bool:
    """True when the first click is on a path to a correct node."""
    return bool(attempt.clicks) and attempt.clicks[0] in on_path_set(nodes, task.correct)


def dead_ends(nodes: dict[str, Node], task: Task, attempt: Attempt) -> set[str]:
    """Distinct clicked nodes that are not on a path to a correct node."""
    ok = on_path_set(nodes, task.correct)
    return {c for c in attempt.clicks if c not in ok}
