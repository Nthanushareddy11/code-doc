"""The shared knowledge graph.

A single directed multigraph holds all three node types. This is the
representation that makes cross-signal fusion possible: a stale document, a
drifted claim and a departing owner all attach to the same code entity.

Node kinds:  code | doc | person | file
Edge kinds:  describes (doc -> code), contains (file -> code), authored
             (person -> file), imports (code -> code), sibling (doc -> doc)
"""

from __future__ import annotations

import math
from collections import defaultdict
from dataclasses import dataclass

import networkx as nx

from ..models import CodeEntity, Contributor, DocUnit, EntityKind
from .code_parser import GroundTruth
from .repo import RepoSnapshot


@dataclass
class LinkStats:
    """Diagnostics for the doc -> code linking step."""

    doc_units: int = 0
    linked_units: int = 0
    edges: int = 0
    by_path: int = 0
    by_symbol: int = 0
    by_module: int = 0
    by_lexical: int = 0

    @property
    def coverage(self) -> float:
        return self.linked_units / self.doc_units if self.doc_units else 0.0


class KnowledgeGraph:
    """Wrapper over a networkx DiGraph with typed accessors."""

    def __init__(self) -> None:
        self.g = nx.DiGraph()
        self.entities: dict[str, CodeEntity] = {}
        self.docs: dict[str, DocUnit] = {}
        self.people: dict[str, Contributor] = {}
        self.link_stats = LinkStats()

    # -- construction ------------------------------------------------------

    def add_entity(self, e: CodeEntity) -> None:
        self.entities[e.id] = e
        self.g.add_node(e.id, kind="code", entity_kind=e.kind.value, path=e.path)
        if e.kind is not EntityKind.MODULE:
            self.g.add_node(e.path, kind="file", path=e.path)
            self.g.add_edge(e.path, e.id, rel="contains")

    def add_doc(self, d: DocUnit) -> None:
        self.docs[d.id] = d
        self.g.add_node(d.id, kind="doc", path=d.path, heading=d.heading)

    def add_person(self, c: Contributor) -> None:
        self.people[c.id] = c
        self.g.add_node(c.id, kind="person", active=c.is_active)
        for f in c.files_touched:
            self.g.add_node(f, kind="file", path=f)
            self.g.add_edge(c.id, f, rel="authored")

    def link(self, src: str, dst: str, rel: str, weight: float = 1.0) -> None:
        if self.g.has_edge(src, dst):
            self.g[src][dst]["weight"] = max(self.g[src][dst].get("weight", 0.0), weight)
        else:
            self.g.add_edge(src, dst, rel=rel, weight=weight)

    # -- queries -----------------------------------------------------------

    def described_entities(self, doc_id: str) -> list[str]:
        return [
            v for _, v, d in self.g.out_edges(doc_id, data=True)
            if d.get("rel") == "describes"
        ]

    def describing_docs(self, entity_id: str) -> list[str]:
        return [
            u for u, _, d in self.g.in_edges(entity_id, data=True)
            if d.get("rel") == "describes"
        ]

    def authors_of(self, path: str) -> list[Contributor]:
        return [
            self.people[u] for u, _, d in self.g.in_edges(path, data=True)
            if d.get("rel") == "authored" and u in self.people
        ]

    def nodes_of_kind(self, kind: str) -> list[str]:
        return [n for n, d in self.g.nodes(data=True) if d.get("kind") == kind]

    def summary(self) -> dict[str, int | float]:
        rels: dict[str, int] = defaultdict(int)
        for _, _, d in self.g.edges(data=True):
            rels[d.get("rel", "?")] += 1
        return {
            "nodes": self.g.number_of_nodes(),
            "edges": self.g.number_of_edges(),
            "code_entities": len(self.entities),
            "doc_units": len(self.docs),
            "contributors": len(self.people),
            "files": len(self.nodes_of_kind("file")),
            "doc_link_coverage": round(self.link_stats.coverage, 4),
            **{f"edges_{k}": v for k, v in sorted(rels.items())},
        }


# --------------------------------------------------------------------------
# doc -> code linking
# --------------------------------------------------------------------------

_STOP = {
    "the", "and", "for", "with", "this", "that", "from", "use", "using", "you",
    "are", "can", "will", "how", "all", "not", "but", "its", "into", "run",
    "see", "set", "get", "add", "new", "one", "two", "installation", "usage",
    "overview", "example", "examples", "readme", "docs", "documentation",
}


def _tokens(text: str) -> set[str]:
    out = set()
    for raw in text.lower().replace("_", " ").replace("-", " ").split():
        t = "".join(ch for ch in raw if ch.isalnum())
        if len(t) > 3 and t not in _STOP:
            out.add(t)
    return out


def link_docs_to_code(
    kg: KnowledgeGraph, gt: GroundTruth, lexical_threshold: float = 0.18
) -> LinkStats:
    """Attach each DocUnit to the code entities it describes.

    Four strategies in descending precedence, all recorded so the contribution
    of each can be reported:

      1. path      - the prose names a file that exists
      2. symbol    - the prose names a function or class that exists
      3. module    - the prose names a dotted module path that exists
      4. lexical   - Jaccard overlap between heading/prose tokens and qualnames
    """
    stats = LinkStats(doc_units=len(kg.docs))

    entity_tokens: dict[str, set[str]] = {
        eid: _tokens(e.qualname + " " + e.name)
        for eid, e in kg.entities.items()
    }

    for doc_id, doc in kg.docs.items():
        linked: set[str] = set()

        for ref in doc.code_refs:
            if ref in gt.files and ref in kg.g:
                kg.link(doc_id, ref, "describes", 1.0)
                linked.add(ref)
                stats.by_path += 1
                continue
            if gt.has_symbol(ref):
                for eid in gt.symbols[ref]:
                    kg.link(doc_id, eid, "describes", 0.9)
                    linked.add(eid)
                stats.by_symbol += 1
                continue
            if gt.has_module(ref):
                for eid, e in kg.entities.items():
                    if e.qualname == ref:
                        kg.link(doc_id, eid, "describes", 0.85)
                        linked.add(eid)
                stats.by_module += 1

        if not linked:
            probe = _tokens(doc.heading) | _tokens(doc.text[:1500])
            if probe:
                best, best_score = None, 0.0
                for eid, toks in entity_tokens.items():
                    if not toks:
                        continue
                    inter = len(probe & toks)
                    if not inter:
                        continue
                    score = inter / math.sqrt(len(probe) * len(toks))
                    if score > best_score:
                        best, best_score = eid, score
                if best and best_score >= lexical_threshold:
                    kg.link(doc_id, best, "describes", round(best_score, 3))
                    linked.add(best)
                    stats.by_lexical += 1

        if linked:
            stats.linked_units += 1

    stats.edges = sum(
        1 for _, _, d in kg.g.edges(data=True) if d.get("rel") == "describes"
    )
    kg.link_stats = stats
    return stats


def build_graph(
    snap: RepoSnapshot,
    entities: list[CodeEntity],
    docs: list[DocUnit],
    gt: GroundTruth,
) -> KnowledgeGraph:
    kg = KnowledgeGraph()
    for e in entities:
        kg.add_entity(e)
    for d in docs:
        kg.add_doc(d)
    for c in snap.contributors.values():
        kg.add_person(c)

    # import edges between modules in this repository
    by_module = {e.qualname: e.id for e in entities if e.kind is EntityKind.MODULE}
    for e in entities:
        if e.kind is not EntityKind.MODULE:
            continue
        for imp in e.imports:
            for qual, eid in by_module.items():
                if qual == imp or qual.startswith(imp + "."):
                    if eid != e.id:
                        kg.link(e.id, eid, "imports", 1.0)

    # sibling edges between doc units of the same file (contradiction scanning)
    by_file: dict[str, list[str]] = defaultdict(list)
    for d in docs:
        by_file[d.path].append(d.id)
    for ids in by_file.values():
        for i, a in enumerate(ids):
            for b in ids[i + 1:]:
                kg.link(a, b, "sibling", 1.0)

    link_docs_to_code(kg, gt)
    return kg
