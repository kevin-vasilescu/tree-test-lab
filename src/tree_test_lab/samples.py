"""Bundled fictional sample studies."""

from __future__ import annotations

from importlib import resources
from pathlib import Path

STUDIES = ("campus", "clinic", "shopmart")
FILES = ("tree.csv", "tasks.csv", "results.csv")


def write_samples(out: Path) -> list[Path]:
    """Write the sample studies to out/<study>/ and return the study directories."""
    root = resources.files("tree_test_lab").joinpath("data", "samples")
    dirs: list[Path] = []
    for study in STUDIES:
        target = out / study
        target.mkdir(parents=True, exist_ok=True)
        for name in FILES:
            data = root.joinpath(study, name).read_text(encoding="utf-8")
            (target / name).write_text(data, encoding="utf-8", newline="\n")
        dirs.append(target)
    return dirs
