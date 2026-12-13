"""Load and validate study files."""

from __future__ import annotations

import csv
import re
from pathlib import Path

from tree_test_lab.models import Attempt, Config, Node, Study, Task
from tree_test_lab.tree import tree_notes

ID_RE = re.compile(r"^[A-Za-z0-9_.-]+$")


class StudyError(Exception):
    """Raised when a study has validation errors."""

    def __init__(self, errors: list[str], warnings: list[str] | None = None) -> None:
        super().__init__("\n".join(errors))
        self.errors = errors
        self.warnings = warnings or []


def read_rows(path: Path, columns: list[str], errors: list[str]) -> list[tuple[int, dict[str, str]]]:
    """Read a CSV file into (line number, row) pairs; problems are appended to errors."""
    name = path.name
    try:
        text = path.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        errors.append(f"{name}: file not found")
        return []
    except (UnicodeDecodeError, OSError) as exc:
        errors.append(f"{name}: cannot read file ({exc.__class__.__name__})")
        return []
    reader = csv.reader(text.splitlines())
    header = next(reader, None)
    if header is None:
        errors.append(f"{name}:1: file is empty")
        return []
    header = [h.strip() for h in header]
    missing = [c for c in columns if c not in header]
    if missing:
        errors.append(f"{name}:1: missing columns: {', '.join(missing)}")
        return []
    idx = {c: header.index(c) for c in columns}
    rows: list[tuple[int, dict[str, str]]] = []
    for line, rec in enumerate(reader, start=2):
        if not any(cell.strip() for cell in rec):
            continue
        rows.append((line, {c: (rec[i].strip() if i < len(rec) else "") for c, i in idx.items()}))
    if not rows:
        errors.append(f"{name}: no data rows")
    return rows


def load_tree(path: Path, errors: list[str]) -> dict[str, Node]:
    nodes: dict[str, Node] = {}
    lines: dict[str, int] = {}
    for line, row in read_rows(path, ["id", "parent", "label"], errors):
        nid = row["id"]
        if not ID_RE.match(nid):
            errors.append(f"{path.name}:{line}: invalid id {nid!r}")
            continue
        if nid in nodes:
            errors.append(f"{path.name}:{line}: duplicate node id {nid!r} (first on line {lines[nid]})")
            continue
        if not row["label"]:
            errors.append(f"{path.name}:{line}: empty label for {nid!r}")
            continue
        nodes[nid] = Node(nid, row["parent"], row["label"])
        lines[nid] = line
    for nid, node in nodes.items():
        if node.parent and node.parent not in nodes:
            errors.append(f"{path.name}:{lines[nid]}: parent {node.parent!r} not found")
    if errors:
        return nodes
    done: set[str] = set()
    for start in sorted(nodes):
        trail: list[str] = []
        cur = start
        while cur and cur not in done:
            if cur in trail:
                cyc = trail[trail.index(cur) :] + [cur]
                errors.append(f"{path.name}:{lines[cur]}: cycle: {' -> '.join(cyc)}")
                break
            trail.append(cur)
            cur = nodes[cur].parent
        done.update(trail)
    if not nodes and not any(path.name in e for e in errors):
        errors.append(f"{path.name}: tree has no nodes")
    return nodes


def _load_tasks(path: Path, nodes: dict[str, Node], errors: list[str]) -> dict[str, Task]:
    tasks: dict[str, Task] = {}
    for line, row in read_rows(path, ["task", "prompt", "correct"], errors):
        tid = row["task"]
        if not ID_RE.match(tid):
            errors.append(f"{path.name}:{line}: invalid task id {tid!r}")
            continue
        if tid in tasks:
            errors.append(f"{path.name}:{line}: duplicate task id {tid!r}")
            continue
        if not row["prompt"]:
            errors.append(f"{path.name}:{line}: empty prompt for {tid!r}")
            continue
        correct = tuple(c.strip() for c in row["correct"].split(";") if c.strip())
        if not correct:
            errors.append(f"{path.name}:{line}: task {tid!r} has no correct answer")
            continue
        bad = [c for c in correct if c not in nodes]
        if bad:
            errors.append(f"{path.name}:{line}: correct node {bad[0]!r} not in tree")
            continue
        tasks[tid] = Task(tid, row["prompt"], correct)
    return tasks


def _load_results(
    path: Path, nodes: dict[str, Node], tasks: dict[str, Task], errors: list[str]
) -> list[Attempt]:
    out: list[Attempt] = []
    seen: dict[tuple[str, str], int] = {}
    for line, row in read_rows(path, ["participant", "task", "clicks", "answer"], errors):
        who, tid, ans = row["participant"], row["task"], row["answer"]
        if not who:
            errors.append(f"{path.name}:{line}: empty participant")
            continue
        if tid not in tasks:
            errors.append(f"{path.name}:{line}: unknown task {tid!r}")
            continue
        clicks = tuple(c.strip() for c in row["clicks"].split(";") if c.strip())
        unknown = [c for c in clicks if c not in nodes]
        if unknown:
            errors.append(f"{path.name}:{line}: unknown node {unknown[0]!r} in clicks")
            continue
        if ans and ans not in nodes:
            errors.append(f"{path.name}:{line}: unknown node {ans!r} in answer")
            continue
        if ans and ans not in clicks:
            errors.append(f"{path.name}:{line}: answer {ans!r} is not among the clicks")
            continue
        key = (who, tid)
        if key in seen:
            errors.append(f"{path.name}:{line}: duplicate attempt {who}/{tid} (first on line {seen[key]})")
            continue
        seen[key] = line
        out.append(Attempt(who, tid, clicks, ans))
    return out


def study_paths(
    study_dir: Path | None,
    tree: Path | None = None,
    tasks: Path | None = None,
    results: Path | None = None,
) -> tuple[str, Path, Path, Path]:
    """Resolve the study name and the three file paths."""
    base = study_dir if study_dir is not None else Path(".")
    t = tree or base / "tree.csv"
    k = tasks or base / "tasks.csv"
    r = results or base / "results.csv"
    name = base.resolve().name if study_dir is not None else r.stem
    return name, t, k, r


def load_study(
    study_dir: Path | None,
    tree: Path | None = None,
    tasks: Path | None = None,
    results: Path | None = None,
    config: Config | None = None,
) -> Study:
    """Load a study directory (or explicit files).

    Args:
        study_dir: Directory with tree.csv, tasks.csv and results.csv, or None.
        tree: Optional explicit tree file.
        tasks: Optional explicit tasks file.
        results: Optional explicit results file.
        config: Configuration (used for the sample-size warning).

    Returns:
        The validated study, including warnings.

    Raises:
        StudyError: If any validation error is found.
    """
    cfg = config or Config()
    name, tp, kp, rp = study_paths(study_dir, tree, tasks, results)
    errors: list[str] = []
    nodes = load_tree(tp, errors)
    tasks_ = _load_tasks(kp, nodes, errors) if not errors else {}
    attempts = _load_results(rp, nodes, tasks_, errors) if not errors else []
    if errors:
        raise StudyError(errors)
    warnings = tree_notes(nodes)
    people = {a.participant for a in attempts}
    for who in sorted(people):
        have = {a.task for a in attempts if a.participant == who}
        if len(have) < len(tasks_):
            warnings.append(f"Participant {who} has no row for {len(tasks_) - len(have)} task(s).")
    if len(people) < cfg.min_participants:
        warnings.append(
            f"Only {len(people)} participants; fewer than {cfg.min_participants}, "
            "so results are unstable."
        )
    return Study(name, nodes, tasks_, attempts, warnings)
