"""Command-line interface."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from tree_test_lab import __version__
from tree_test_lab.analysis import analyze, common_paths
from tree_test_lab.loader import StudyError, load_study, load_tree
from tree_test_lab.models import Config, Study
from tree_test_lab.report.csvout import (
    destinations_csv,
    first_clicks_csv,
    nodes_csv,
    participants_csv,
    tasks_csv,
)
from tree_test_lab.report.jsonout import render_json
from tree_test_lab.report.markdown import render_markdown
from tree_test_lab.report.text import pct, render_text
from tree_test_lab.samples import write_samples
from tree_test_lab.tree import ancestors_or_self, render_tree, summary

EXIT_OK, EXIT_DATA, EXIT_USAGE, EXIT_BELOW = 0, 1, 2, 3
FORMATS = ("text", "md", "json", "csv")
EXT = {"md": "md", "json": "json", "csv": "csv", "text": "txt"}


class _Parser(argparse.ArgumentParser):
    def error(self, message: str) -> Any:
        self.print_usage(sys.stderr)
        sys.stderr.write(f"treetest: error: {message}\n")
        raise SystemExit(EXIT_USAGE)


def _rate(text: str) -> float:
    value = float(text)
    if not 0.0 <= value <= 1.0:
        raise argparse.ArgumentTypeError("must be between 0 and 1")
    return value


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser."""
    p = _Parser(prog="treetest", description="Analyze tree tests.")
    p.add_argument("--version", action="version", version=f"treetest {__version__}")
    sub = p.add_subparsers(dest="command", required=True, parser_class=_Parser)

    a = sub.add_parser("analyze", help="analyze a study")
    a.add_argument("study", type=Path)
    for opt in ("tree", "tasks", "results"):
        a.add_argument(f"--{opt}", type=Path)
    a.add_argument("--threshold", type=_rate, default=0.6)
    a.add_argument("--confidence", type=_rate, default=0.95)
    a.add_argument("--min-participants", type=int, default=50)
    a.add_argument("--fail-below", type=_rate, default=None)
    a.add_argument("--format", choices=FORMATS, default="text")
    a.add_argument("--out", type=Path)
    a.add_argument("--out-dir", type=Path)
    a.add_argument("--formats", default="md,json,csv")

    t = sub.add_parser("task", help="drill down into one task")
    t.add_argument("study", type=Path)
    t.add_argument("task")
    t.add_argument("--format", choices=("text", "md", "json"), default="text")
    t.add_argument("--out", type=Path)

    tr = sub.add_parser("tree", help="print the tree and its summary")
    tr.add_argument("source", type=Path)

    v = sub.add_parser("validate", help="validate a study")
    v.add_argument("study", type=Path)

    s = sub.add_parser("sample", help="write the sample studies")
    s.add_argument("--out", type=Path, required=True)
    return p


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def _render(result: dict[str, Any], fmt: str) -> str:
    if fmt == "json":
        return render_json(result)
    if fmt == "md":
        return render_markdown(result)
    if fmt == "csv":
        return tasks_csv(result)
    return render_text(result)


def _load(args: argparse.Namespace, config: Config) -> Study | None:
    try:
        return load_study(args.study, getattr(args, "tree", None), getattr(args, "tasks", None),
                          getattr(args, "results", None), config)  # fmt: skip
    except StudyError as exc:
        for e in exc.errors:
            sys.stderr.write(f"error: {e}\n")
        return None


def _analyze(args: argparse.Namespace) -> int:
    if args.out and args.out_dir:
        sys.stderr.write("treetest: error: use either --out or --out-dir, not both\n")
        return EXIT_USAGE
    formats = [f.strip() for f in args.formats.split(",") if f.strip()]
    if bad := [f for f in formats if f not in ("md", "json", "csv")]:
        sys.stderr.write(f"treetest: error: unsupported format {bad[0]!r} in --formats\n")
        return EXIT_USAGE
    cfg = Config(args.threshold, args.confidence, args.min_participants, args.fail_below)
    study = _load(args, cfg)
    if study is None:
        return EXIT_DATA
    result = analyze(study, cfg)
    if args.out_dir:
        base = args.out_dir / study.name
        renderers = {"md": render_markdown, "json": render_json, "csv": tasks_csv}
        for f in formats:
            _write(base / f"report.{f}", renderers[f](result))
        tables = {
            "tasks": tasks_csv, "participants": participants_csv, "destinations": destinations_csv,
            "first_clicks": first_clicks_csv, "nodes": nodes_csv,
        }  # fmt: skip
        for name, fn in tables.items():
            _write(base / "tables" / f"{name}.csv", fn(result))
        _write(base / "tree.txt", "\n".join(render_tree(study.nodes)) + "\n")
        for t in result["tasks"]:
            _write(base / "tasks" / f"{t['task']}.md", _task_md(study, result, t["task"]))
        sys.stdout.write(render_text(result))
    elif args.out:
        _write(args.out, _render(result, args.format))
    else:
        sys.stdout.write(_render(result, args.format))
    rate = result["overall"]["success_rate"]
    if args.fail_below is not None and rate is not None and rate < args.fail_below - 1e-9:
        sys.stderr.write(f"Pooled success {pct(rate)} is below the --fail-below limit.\n")
        return EXIT_BELOW
    return EXIT_OK


def _task_md(study: Study, result: dict[str, Any], task_id: str) -> str:
    t = next(x for x in result["tasks"] if x["task"] == task_id)
    nodes = study.nodes
    out = [f"# {t['task']}: {t['prompt']}", ""]
    out.append("Correct: " + "; ".join(" > ".join(nodes[i].label for i in ancestors_or_self(nodes, c)) + f" [{c}]" for c in t["correct"]))
    out += ["", f"Attempts: {t['n']}. Success {pct(t['success_rate'])}, directness {pct(t['directness'])}, "
            f"first click {pct(t['first_click_rate'])}.", "", "Outcomes: " + ", ".join(f"{k} {v}" for k, v in t["outcomes"].items()), ""]  # fmt: skip
    for title, key in (("Destinations", "destinations"), ("First clicks", "first_clicks")):
        out += [f"## {title}", ""]
        out += [f"- {d['node']}: {d['count']} ({pct(d['share'])}) {d['mark']}".rstrip() for d in t[key]]
        out.append("")
    out += ["## Dead-end nodes", ""]
    out += [f"- {d['node']}: {d['visits']}" for d in t["dead_end_nodes"]] or ["- none"]
    out += ["", "## Most common click paths", ""]
    out += [f"- {p['path']}: {p['count']}" for p in common_paths(study, task_id)]
    return "\n".join(out) + "\n"


def _task(args: argparse.Namespace) -> int:
    study = _load(args, Config())
    if study is None:
        return EXIT_DATA
    if args.task not in study.tasks:
        sys.stderr.write(f"error: unknown task {args.task!r}; known: {', '.join(sorted(study.tasks))}\n")
        return EXIT_DATA
    result = analyze(study)
    if args.format == "json":
        t = next(x for x in result["tasks"] if x["task"] == args.task)
        text = render_json({**t, "common_paths": common_paths(study, args.task)})
    else:
        text = _task_md(study, result, args.task)
    if args.out:
        _write(args.out, text)
    else:
        sys.stdout.write(text)
    return EXIT_OK


def _tree(args: argparse.Namespace) -> int:
    src: Path = args.source
    tree_path = src if src.is_file() else src / "tree.csv"
    errors: list[str] = []
    nodes = load_tree(tree_path, errors)
    if errors:
        for e in errors:
            sys.stderr.write(f"error: {e}\n")
        return EXIT_DATA
    s = summary(nodes)
    sys.stdout.write("\n".join(render_tree(nodes)) + "\n\n")
    sys.stdout.write(
        f"{s['nodes']} nodes, {s['top_level']} top-level, {s['leaves']} leaves, max depth {s['max_depth']}\n"
    )
    return EXIT_OK


def _validate(args: argparse.Namespace) -> int:
    study = _load(args, Config())
    if study is None:
        return EXIT_DATA
    sys.stdout.write(f"OK: {len(study.nodes)} nodes, {len(study.tasks)} tasks, {len(study.attempts)} attempts\n")
    for w in study.warnings:
        sys.stdout.write(f"warning: {w}\n")
    return EXIT_OK


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return the exit code."""
    try:
        args = build_parser().parse_args(argv)
        if args.command == "sample":
            for d in write_samples(args.out):
                sys.stdout.write(f"wrote {d.name}\n")
            return EXIT_OK
        handler = {"analyze": _analyze, "task": _task, "tree": _tree, "validate": _validate}[args.command]
        return handler(args)
    except SystemExit as exc:
        return int(exc.code) if isinstance(exc.code, int) else EXIT_USAGE
    except OSError as exc:
        sys.stderr.write(f"error: {exc}\n")
        return EXIT_DATA
