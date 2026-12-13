"""Tree hierarchy helpers."""

from __future__ import annotations

from tree_test_lab.models import Node
from tree_test_lab.normalize import normalize_label


def children_map(nodes: dict[str, Node]) -> dict[str, list[str]]:
    """Map parent id ("" for the root) to children ordered by (casefold label, id)."""
    out: dict[str, list[str]] = {}
    for node in nodes.values():
        out.setdefault(node.parent, []).append(node.id)
    for kids in out.values():
        kids.sort(key=lambda i: (nodes[i].label.casefold(), i))
    return out


def depth(nodes: dict[str, Node], node_id: str) -> int:
    """Depth of a node; top-level nodes have depth 1."""
    d = 1
    while nodes[node_id].parent:
        node_id = nodes[node_id].parent
        d += 1
    return d


def ancestors_or_self(nodes: dict[str, Node], node_id: str) -> list[str]:
    """Path from the top-level ancestor down to the node itself."""
    path = [node_id]
    while nodes[path[-1]].parent:
        path.append(nodes[path[-1]].parent)
    return path[::-1]


def on_path_set(nodes: dict[str, Node], correct: tuple[str, ...]) -> set[str]:
    """All nodes that are ancestor-or-self of at least one correct node."""
    out: set[str] = set()
    for c in correct:
        out.update(ancestors_or_self(nodes, c))
    return out


def render_tree(nodes: dict[str, Node]) -> list[str]:
    """Indented tree lines with ids."""
    kids = children_map(nodes)
    lines: list[str] = []

    def walk(pid: str, level: int) -> None:
        for cid in kids.get(pid, []):
            lines.append(f"{'  ' * level}{nodes[cid].label} [{cid}]")
            walk(cid, level + 1)

    walk("", 0)
    return lines


def summary(nodes: dict[str, Node]) -> dict[str, int]:
    """Node count, top-level count, leaf count and maximum depth."""
    kids = children_map(nodes)
    return {
        "nodes": len(nodes),
        "top_level": len(kids.get("", [])),
        "leaves": sum(1 for i in nodes if i not in kids),
        "max_depth": max((depth(nodes, i) for i in nodes), default=0),
    }


def tree_notes(nodes: dict[str, Node]) -> list[str]:
    """Informational notes: equal-normalized sibling labels, wide levels."""
    notes: list[str] = []
    for pid, kids in sorted(children_map(nodes).items()):
        where = f"under {pid}" if pid else "at top level"
        seen: dict[str, str] = {}
        for k in kids:
            key = normalize_label(nodes[k].label)
            if key in seen:
                notes.append(f"Sibling labels {where} look equal: {seen[key]} and {k}.")
            else:
                seen[key] = k
        if len(kids) > 7:
            notes.append(f"{len(kids)} children {where}: wide level, check for overload.")
    return notes
