"""A small, curated concept graph. Source links are fixed, never model-generated."""
import json
from pathlib import Path

GRAPH = json.loads(Path(__file__).with_suffix(".json").read_text(encoding="utf8"))
SOURCES, NODES = GRAPH["sources"], GRAPH["nodes"]


def retrieve(pid, edition):
    """Visit the prerequisite graph once, in learning order, then connect to an analogy."""
    visited, path = set(), []

    def visit(key):
        if key in visited:
            return
        visited.add(key)
        for prior in NODES[key]["requires"]:
            visit(prior)
        path.append(key)

    visit(pid)
    source = SOURCES[edition]
    return {
        "path": path,
        "concepts": [NODES[key]["name"] for key in path],
        "definition": NODES[pid]["definition"],
        "term": source["term"],
        "example": source["intro"],
        "connection": NODES[pid]["links"][edition],
    }


def client_graph():
    return {**GRAPH, "paths": {pid: retrieve(pid, "base")["path"] for pid in NODES}}
