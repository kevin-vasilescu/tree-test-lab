"""Data models."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Config:
    """Analysis configuration.

    Attributes:
        threshold: Per-task success rate below which a task is flagged.
        confidence: Confidence level of Wilson intervals.
        min_participants: Conventional minimum sample size (warning only).
        fail_below: Pooled success rate under which the CLI exits with 3.
    """

    threshold: float = 0.6
    confidence: float = 0.95
    min_participants: int = 50
    fail_below: float | None = None


@dataclass(frozen=True)
class Node:
    """A tree node."""

    id: str
    parent: str
    label: str


@dataclass(frozen=True)
class Task:
    """A tree-test task."""

    id: str
    prompt: str
    correct: tuple[str, ...]


@dataclass(frozen=True)
class Attempt:
    """One participant attempt at one task."""

    participant: str
    task: str
    clicks: tuple[str, ...]
    answer: str


@dataclass
class Study:
    """A loaded and validated study."""

    name: str
    nodes: dict[str, Node]
    tasks: dict[str, Task]
    attempts: list[Attempt]
    warnings: list[str] = field(default_factory=list)
