"""Core data model for the Cross-Team Knowledge Decay Detector.

Three node types populate the knowledge graph (code, documentation, people)
and one finding type is emitted by the detection agents.
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from enum import Enum
from typing import Any


def _iso(dt: datetime | None) -> str | None:
    return dt.isoformat() if dt else None


# --------------------------------------------------------------------------
# Node types
# --------------------------------------------------------------------------

class EntityKind(str, Enum):
    MODULE = "module"
    CLASS = "class"
    FUNCTION = "function"
    METHOD = "method"
    CONFIG = "config"


@dataclass
class CodeEntity:
    """A named, addressable unit of source code."""

    id: str                     # e.g. "src/auth/session.py::login"
    kind: EntityKind
    name: str                   # "login"
    qualname: str               # "auth.session.login"
    path: str                   # "src/auth/session.py"
    line_start: int
    line_end: int
    signature: str = ""
    docstring: str | None = None
    imports: list[str] = field(default_factory=list)
    calls: list[str] = field(default_factory=list)
    last_modified: datetime | None = None
    commit_count: int = 0

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["kind"] = self.kind.value
        d["last_modified"] = _iso(self.last_modified)
        return d


@dataclass
class DocUnit:
    """A chunk of prose documentation, normally one heading section."""

    id: str                     # "README.md#installation"
    path: str
    heading: str
    level: int                  # heading depth, 0 for preamble
    text: str
    line_start: int
    line_end: int
    last_modified: datetime | None = None
    commit_count: int = 0
    code_refs: list[str] = field(default_factory=list)   # symbols named in prose
    links: list[str] = field(default_factory=list)       # markdown link targets

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["last_modified"] = _iso(self.last_modified)
        return d


@dataclass
class Contributor:
    """A person, identified by the email recorded in commit metadata."""

    id: str                     # email
    name: str
    commits: int = 0
    first_seen: datetime | None = None
    last_seen: datetime | None = None
    files_touched: set[str] = field(default_factory=set)

    @property
    def is_active(self) -> bool:
        """Active if seen within the inactivity window (set by the caller)."""
        return bool(getattr(self, "_active", True))

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "commits": self.commits,
            "first_seen": _iso(self.first_seen),
            "last_seen": _iso(self.last_seen),
            "files_touched": sorted(self.files_touched),
            "active": self.is_active,
        }


# --------------------------------------------------------------------------
# Claims (Code Drift Agent)
# --------------------------------------------------------------------------

class ClaimType(str, Enum):
    """Verifiability classes. Only the first four resolve to ground truth."""

    DEPENDENCY = "dependency"        # "requires Flask 2.x"
    CONFIG_KEY = "config_key"        # "set DATABASE_URL"
    SYMBOL = "symbol"                # "call `login()` in auth.session"
    FILE_PATH = "file_path"          # "see src/auth/session.py"
    COMMAND = "command"              # "run `make build`"
    NARRATIVE = "narrative"          # unverifiable prose


VERIFIABLE = {
    ClaimType.DEPENDENCY,
    ClaimType.CONFIG_KEY,
    ClaimType.SYMBOL,
    ClaimType.FILE_PATH,
}


@dataclass
class Claim:
    """An atomic factual assertion extracted from documentation prose."""

    id: str
    doc_id: str
    claim_type: ClaimType
    subject: str                # the thing asserted, e.g. "flask" or "login"
    raw_text: str               # sentence it came from
    detail: str = ""            # version constraint, module hint, etc.
    # How the claim was phrased. Determines how strong the assertion is and
    # therefore whether a missing referent counts as a violation.
    #   dependency: install | strong | weak
    #   symbol:     call | dotted | mention
    form: str = ""

    @property
    def verifiable(self) -> bool:
        return self.claim_type in VERIFIABLE

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["claim_type"] = self.claim_type.value
        d["verifiable"] = self.verifiable
        return d


class Verdict(str, Enum):
    SUPPORTED = "supported"      # claim matches ground truth
    VIOLATED = "violated"        # claim contradicts ground truth
    UNRESOLVED = "unresolved"    # no ground truth available


@dataclass
class ClaimResult:
    claim: Claim
    verdict: Verdict
    evidence: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "claim": self.claim.to_dict(),
            "verdict": self.verdict.value,
            "evidence": self.evidence,
        }


# --------------------------------------------------------------------------
# Findings
# --------------------------------------------------------------------------

class Signal(str, Enum):
    """Which decay channel produced the finding."""

    FRESHNESS = "freshness"              # docs older than the code they describe
    REFERENCE_ROT = "reference_rot"      # named file/symbol no longer exists
    CONTRADICTION = "contradiction"      # two docs assert incompatible facts
    CLAIM_VIOLATION = "claim_violation"  # verified claim contradicts the code
    EXPERTISE_RISK = "expertise_risk"    # low knowledge redundancy


@dataclass
class Finding:
    """One decay observation, before ranking."""

    id: str
    signal: Signal
    subject_id: str             # doc unit id, code entity id, or file path
    description: str
    severity: float             # raw signal strength, 0..1
    confidence: float = 1.0     # detector confidence, 0..1
    evidence: str = ""
    related: list[str] = field(default_factory=list)

    # populated by scoring.py
    criticality: float = 0.0
    score: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["signal"] = self.signal.value
        return d


@dataclass
class RemediationAction:
    """A ranked, actionable instruction emitted by the Remediation Agent."""

    rank: int
    finding_id: str
    target: str
    action: str
    rationale: str
    suggested_owner: str | None
    effort: str                 # "low" | "medium" | "high"
    score: float
    ticket_id: str | None = None   # id of the Ticket this action was written into
    has_fix: bool = False          # a concrete drafted patch is attached

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


# --------------------------------------------------------------------------
# Remediation outputs (Phase 5 — drafted fixes and tickets)
# --------------------------------------------------------------------------

class FixKind(str, Enum):
    """How a drafted fix should be treated by a reviewer."""

    PATCH = "patch"              # a mechanical edit whose correct value is known
    SUGGESTION = "suggestion"    # a recommended edit that still needs judgement


@dataclass
class DraftedFix:
    """A concrete, reviewable edit to one documentation location.

    A PATCH carries a real before/after and a unified diff that `git apply`
    accepts. A SUGGESTION carries the recommended edit in prose because the
    correct replacement cannot be derived from ground truth alone.
    """

    finding_id: str
    path: str
    kind: FixKind
    line: int
    before: str
    after: str
    diff: str                   # unified-diff hunk for this single edit
    confidence: float
    explanation: str

    @property
    def is_patch(self) -> bool:
        return self.kind is FixKind.PATCH

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["kind"] = self.kind.value
        return d


@dataclass
class Ticket:
    """A tracker-ready work item, one per surfaced finding.

    `body` is Markdown suitable for pasting into GitHub or Jira; the same fields
    are exposed structurally so a connector could file it via API instead.
    """

    id: str                     # "KDD-001"
    finding_id: str
    title: str
    body: str
    labels: list[str] = field(default_factory=list)
    target: str = ""
    suggested_owner: str | None = None
    effort: str = "medium"
    priority: int = 0           # 1 = act first (mirrors the action rank)
    score: float = 0.0
    has_patch: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def utcnow() -> datetime:
    return datetime.now(timezone.utc)
