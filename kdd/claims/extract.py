"""Typed claim extraction.

The Code Drift Agent does not treat documentation as one similarity problem.
Each sentence is scanned for assertions that resolve to a concrete artifact,
and every extracted claim is tagged with a ClaimType that determines which
ground-truth check it is routed to. Sentences yielding no typed claim are
recorded as NARRATIVE and sent to the low-confidence review queue instead of
being scored.

The default extractor is deterministic and rule-based, so results are
reproducible without an API key. `LLMClaimExtractor` is a drop-in replacement
with the same interface for the ablation reported in evaluation.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from ..ingest.doc_parser import mask_code_blocks
from ..models import Claim, ClaimType, DocUnit
from .lexicon import is_english_word, looks_like_package, plausible_identifier
from .lexicon import plausible_identifier

_SENTENCE = re.compile(r"(?<=[.!?])\s+|\n{2,}|\n(?=[-*+]\s)|\n(?=\d+\.\s)")

# --- dependency assertions -------------------------------------------------
# Strong verbs assert a dependency; weak verbs merely mention one. Only strong
# assertions are eligible to be called violations, because "uses X" is ordinary
# English and fires constantly on prose.
_DEP_STRONG = r"(?:requires?|depends?\s+on|needs?|install(?:s|ing)?)"
_DEP_WEAK = r"(?:built\s+on|uses?|powered\s+by|works\s+with|supports?)"
_DEP_VERB = rf"(?:{_DEP_STRONG}|{_DEP_WEAK})"
_DEP = re.compile(
    rf"\b(?P<verb>{_DEP_VERB})\s+"
    r"(?:the\s+)?[`'\"]?(?P<name>[A-Za-z][A-Za-z0-9._-]{1,40})[`'\"]?"
    r"(?:\s*(?P<op>[<>=~!]{1,2})\s*(?P<version>\d[\w.*+-]*)"
    r"|\s+(?:version\s+)?(?:v)?(?P<v2>\d+(?:\.\d+){0,2})\b)?",
    re.IGNORECASE,
)
_PIP = re.compile(
    r"\bpip\s+install\s+(?P<name>[A-Za-z][A-Za-z0-9._-]{1,40})"
    r"(?P<op>[<>=~!]{1,2})?(?P<version>[\w.*+-]+)?"
)

# --- configuration assertions ---------------------------------------------
_ENV = re.compile(
    r"\b(?P<key>[A-Z][A-Z0-9]*(?:_[A-Z0-9]+){1,6})\b"
)
_ENV_CONTEXT = re.compile(
    r"\b(?:set|export|configure|define|provide|environment|env|variable|"
    r"config|setting|requires?)\b",
    re.IGNORECASE,
)

# --- symbol assertions -----------------------------------------------------
_CALL = re.compile(r"[`'\"]?\b(?P<name>[A-Za-z_]\w{2,})\s*\(\s*\)[`'\"]?")
_BACKTICK = re.compile(r"`(?P<tok>[^`\n]{2,80})`")
_DOTTED = re.compile(r"^[a-z_][\w]*(?:\.[a-z_][\w]*)+$")
_PATH = re.compile(r"^[\w.-]+(?:/[\w.-]+)+\.\w{1,5}$")
_IDENT = re.compile(r"^[A-Za-z_]\w*$")

# --- command assertions ----------------------------------------------------
# "make" is also an ordinary English verb ("make arrangements", "make it
# work"), so a target is only accepted inside a backticked code span.
_MAKE = re.compile(r"`\s*make\s+(?P<target>[a-z][\w-]{1,30})[^`]*`")

# "requires flask 3.0 and pyyaml", "uses requests, urllib3 and certifi"
_COORD_TAIL = re.compile(
    r"(?:,|\band\b|\bor\b|\bplus\b)\s+[`'\"]?"
    r"(?P<name>[A-Za-z][A-Za-z0-9._-]{1,40})[`'\"]?"
    r"(?:\s*(?P<op>[<>=~!]{1,2})\s*(?P<version>\d[\w.*+-]*)"
    r"|\s+(?:version\s+)?v?(?P<v2>\d+(?:\.\d+){0,2})\b)?",
    re.IGNORECASE,
)

# English words that follow "and" but are not package names
_COORD_STOP = {
    "then", "also", "not", "the", "a", "an", "it", "we", "you", "they", "this",
    "that", "these", "those", "run", "set", "add", "use", "using", "install",
    "start", "stop", "build", "test", "make", "see", "for", "with", "from",
    "to", "in", "on", "at", "by", "of", "is", "are", "be", "will", "can",
    "should", "must", "may", "other", "more", "less", "any", "all", "some",
    "optional", "optionally", "finally", "after", "before", "when", "if",
}

# Words that look like identifiers but are ordinary English.
_NOT_SYMBOLS = {
    "note", "warning", "example", "true", "false", "none", "null", "yes", "no",
    "todo", "readme", "http", "https", "json", "yaml", "html", "the", "and",
}

# Function words that follow a dependency verb ("needs to", "requires of").
# Without this guard the extractor reports English grammar as dependencies.
_FUNCTION_WORDS = {
    "a", "an", "the", "to", "of", "in", "on", "at", "by", "for", "from",
    "with", "as", "is", "are", "be", "been", "being", "it", "its", "this",
    "that", "these", "those", "some", "any", "all", "no", "not", "only",
    "you", "your", "we", "our", "they", "their", "he", "she", "him", "her",
    "and", "or", "but", "if", "then", "than", "so", "such", "very", "more",
    "most", "less", "least", "least", "up", "out", "off", "over", "under",
    "again", "further", "once", "here", "there", "when", "where", "why",
    "how", "both", "each", "few", "other", "same", "just", "now", "also",
    "one", "two", "three", "new", "old", "first", "last", "next", "least",
    "access", "care", "sure", "care", "least", "attention", "place", "use",
}

# A documented path must look like a repository path, not a URL or a protocol
# token such as HTTP/1.1.
_URLISH = re.compile(r"^(?:[\w-]+\.)+(?:com|org|net|io|dev|edu|gov|co|me|sh|app|svg|png)\b")

# Filesystem locations outside the repository. A documented log or config path
# under /var or /etc describes the deployment host, not this source tree.
_SYSTEM_ROOTS = {"var", "etc", "usr", "tmp", "opt", "home", "root", "proc", "dev", "srv"}
_PROTOCOLISH = re.compile(r"^[A-Z][A-Z0-9]{1,9}/\d")


# Web pages referenced from prose are external links, not repository files.
_WEB_EXT = {"html", "htm", "php", "asp", "aspx", "jsp", "svg", "png", "jpg", "gif"}


def _in_code_span(sentence: str, name: str) -> bool:
    """True when the name appears inside a `single` or ``double`` code span.

    Package and symbol names are nearly always marked up in real documentation.
    Requiring that markup is what separates "requires flask" from "requires
    authentication", which is ordinary English.
    """
    for m in re.finditer(r"``([^`\n]+)``|`([^`\n]+)`", sentence):
        span = (m.group(1) or m.group(2) or "")
        if name in span:
            return True
    return False


def _plausible_path(token: str) -> bool:
    if "://" in token or token.startswith("//"):
        return False
    if _PROTOCOLISH.match(token):
        return False
    head = token.split("/", 1)[0]
    if _URLISH.match(head) or _URLISH.match(token):
        return False
    if head.lower() in _SYSTEM_ROOTS:
        return False
    tail = token.split("/")[-1]
    if "." not in tail:
        return False
    if tail.rsplit(".", 1)[-1].lower() in _WEB_EXT:
        return False
    return True


@dataclass
class ExtractionReport:
    sentences: int = 0
    typed: int = 0
    narrative: int = 0
    by_type: dict[str, int] | None = None

    @property
    def typed_rate(self) -> float:
        return self.typed / self.sentences if self.sentences else 0.0


def _sentences(text: str, rst: bool = False) -> list[str]:
    prose = mask_code_blocks(text)
    if rst:
        from ..ingest.rst_parser import mask_rst_blocks

        prose = mask_rst_blocks(prose)
    parts = [s.strip(" \t-*+>") for s in _SENTENCE.split(prose)]
    return [s for s in parts if len(s) > 12]


class RuleClaimExtractor:
    """Deterministic typed-claim extractor."""

    name = "rule"

    def extract(self, doc: DocUnit) -> tuple[list[Claim], ExtractionReport]:
        claims: list[Claim] = []
        report = ExtractionReport(by_type={})
        seen: set[tuple[str, str]] = set()

        def emit(
            ctype: ClaimType, subject: str, sentence: str, detail: str = "",
            form: str = "",
        ) -> None:
            subject = subject.strip().strip(",;:!?\"'")
            if ctype is ClaimType.FILE_PATH:
                # ".github/x" and "github/x" are the same reference; keep one.
                subject = subject.lstrip("/")
            if ctype is not ClaimType.FILE_PATH:
                subject = subject.rstrip(".")
            if not subject:
                return
            key = (ctype.value, subject.lower())
            if key in seen:
                return
            seen.add(key)
            claims.append(
                Claim(
                    id=f"{doc.id}::{ctype.value}:{subject}",
                    doc_id=doc.id,
                    claim_type=ctype,
                    subject=subject,
                    raw_text=sentence[:300],
                    detail=detail,
                    form=form,
                )
            )
            report.by_type[ctype.value] = report.by_type.get(ctype.value, 0) + 1

        is_rst = doc.path.lower().endswith(".rst")
        for sentence in _sentences(doc.text, rst=is_rst):
            report.sentences += 1
            before = len(claims)

            for m in _PIP.finditer(sentence):
                spec = (m.group("op") or "") + (m.group("version") or "")
                emit(ClaimType.DEPENDENCY, m.group("name").strip(".,;:!?"),
                     sentence, spec, "install")

            for m in _DEP.finditer(sentence):
                # The name pattern admits dots so it can capture "ruamel.yaml";
                # a trailing sentence period must be stripped before any
                # lexicon test, or every word escapes the English check.
                name = m.group("name").strip(".,;:!?")
                if (
                    name.lower() in _NOT_SYMBOLS
                    or name.lower() in _FUNCTION_WORDS
                    or len(name) < 3
                    # An ordinary English word after a dependency verb is
                    # grammar, not a package: "requires patches", "needs them".
                    or (is_english_word(name) and not looks_like_package(name))
                ):
                    continue
                version = m.group("version") or m.group("v2") or ""
                spec = ((m.group("op") or ("==" if version else "")) + version) if version else ""
                # A strong verb is necessary but not sufficient. The name must
                # also look like a package: versioned, marked up as code, or
                # named in an install command. Otherwise it is ordinary English
                # ("requires authentication") and only ever a weak mention.
                assertive = bool(re.match(_DEP_STRONG, m.group("verb"), re.I))
                # Package-shaped evidence: a version, code markup, or a token
                # that is simply not an English word. Requiring markup alone
                # was too strict - real documentation marks up inconsistently,
                # and recall collapsed.
                evidenced = (
                    bool(version)
                    or _in_code_span(sentence, name)
                    or plausible_identifier(name)
                )
                form = "strong" if (assertive and evidenced) else "weak"
                emit(ClaimType.DEPENDENCY, name, sentence, spec, form)

                # A dependency verb governs the whole coordinated list that
                # follows it: "requires flask 3.0 and pyyaml" asserts two
                # dependencies, not one. Scan the rest of the clause.
                tail = sentence[m.end():]
                clause = re.split(r"[.;:]|\bbut\b|\bhowever\b", tail, maxsplit=1)[0]
                for cm in _COORD_TAIL.finditer(clause):
                    cname = cm.group("name").strip(".,;:!?")
                    low = cname.lower()
                    if (
                        low in _COORD_STOP
                        or low in _NOT_SYMBOLS
                        or low in _FUNCTION_WORDS
                        or len(cname) < 3
                        or (is_english_word(cname) and not looks_like_package(cname))
                    ):
                        continue
                    cver = cm.group("version") or cm.group("v2") or ""
                    cspec = ((cm.group("op") or ("==" if cver else "")) + cver) if cver else ""
                    # "requires flask 3.0 and pyyaml" - the coordinated member
                    # inherits the evidence established by the head.
                    cform = form
                    if form != "strong" and assertive and (
                        cver
                        or _in_code_span(sentence, cname)
                        or plausible_identifier(cname)
                    ):
                        cform = "strong"
                    emit(ClaimType.DEPENDENCY, cname, sentence, cspec, cform)

            if _ENV_CONTEXT.search(sentence):
                for m in _ENV.finditer(sentence):
                    emit(ClaimType.CONFIG_KEY, m.group("key"), sentence)

            for m in _MAKE.finditer(sentence):
                target = m.group("target")
                # The pattern already requires "make X" to sit inside a code
                # span, and that markup is the evidence. An allowlist of common
                # target names cannot generalise - projects invent their own -
                # so only function words are rejected.
                if target not in _FUNCTION_WORDS:
                    emit(ClaimType.COMMAND, target, sentence, form="make")

            # `name()` asserts a callable exists; a bare backticked token does
            # not. The form is recorded so the verifier can treat them apart.
            for m in _CALL.finditer(sentence):
                name = m.group("name")
                if name.lower() in _NOT_SYMBOLS:
                    continue
                strong = _in_code_span(sentence, name) or plausible_identifier(name)
                emit(ClaimType.SYMBOL, name, sentence,
                     form="call" if strong else "mention")

            for m in _BACKTICK.finditer(sentence):
                tok = m.group("tok").strip().rstrip("()")
                if " " in tok or tok.lower() in _NOT_SYMBOLS:
                    continue
                if _PATH.match(tok) and _plausible_path(tok):
                    emit(ClaimType.FILE_PATH, tok, sentence)
                elif _DOTTED.match(tok):
                    emit(ClaimType.SYMBOL, tok, sentence, form="dotted")
                elif _IDENT.match(tok) and len(tok) > 2:
                    if tok.isupper() and "_" in tok:
                        emit(ClaimType.CONFIG_KEY, tok, sentence)
                    else:
                        emit(ClaimType.SYMBOL, tok, sentence, form="mention")

            # unbackticked file paths in prose
            for token in re.findall(r"\b[\w.-]+(?:/[\w.-]+)+\.\w{1,5}\b", sentence):
                if _plausible_path(token):
                    emit(ClaimType.FILE_PATH, token, sentence)

            if len(claims) == before:
                report.narrative += 1
            else:
                report.typed += 1

        return claims, report


class LLMClaimExtractor:
    """Optional LLM-backed extractor with the same interface.

    Falls back to the rule extractor when no client is supplied, which keeps
    the pipeline runnable offline while leaving the ablation path in place.
    """

    name = "llm"

    PROMPT = (
        "Extract atomic factual claims from the documentation section below. "
        "Return JSON list of objects with keys type, subject, detail. "
        "type must be one of dependency, config_key, symbol, file_path, command. "
        "Omit anything not verifiable against a codebase.\n\n"
    )

    def __init__(self, client=None, fallback: RuleClaimExtractor | None = None) -> None:
        self.client = client
        self.fallback = fallback or RuleClaimExtractor()

    def extract(self, doc: DocUnit) -> tuple[list[Claim], ExtractionReport]:
        if self.client is None:
            return self.fallback.extract(doc)
        raw = self.client.complete(self.PROMPT + doc.text[:4000])
        return self._parse(doc, raw)

    def _parse(self, doc: DocUnit, raw: str) -> tuple[list[Claim], ExtractionReport]:
        import json

        report = ExtractionReport(by_type={})
        claims: list[Claim] = []
        try:
            payload = json.loads(re.sub(r"^```\w*|```$", "", raw.strip(), flags=re.M))
        except json.JSONDecodeError:
            return self.fallback.extract(doc)
        for item in payload if isinstance(payload, list) else []:
            try:
                ctype = ClaimType(item["type"])
            except (KeyError, ValueError):
                continue
            subject = str(item.get("subject", "")).strip()
            if not subject:
                continue
            claims.append(
                Claim(
                    id=f"{doc.id}::{ctype.value}:{subject}",
                    doc_id=doc.id,
                    claim_type=ctype,
                    subject=subject,
                    raw_text=str(item.get("detail", ""))[:300],
                    detail=str(item.get("detail", "")),
                )
            )
            report.by_type[ctype.value] = report.by_type.get(ctype.value, 0) + 1
        report.typed = len(claims)
        return claims, report


def extract_all(
    docs: list[DocUnit], extractor: RuleClaimExtractor | LLMClaimExtractor | None = None
) -> tuple[list[Claim], ExtractionReport]:
    extractor = extractor or RuleClaimExtractor()
    total = ExtractionReport(by_type={})
    all_claims: list[Claim] = []
    for doc in docs:
        claims, rep = extractor.extract(doc)
        all_claims.extend(claims)
        total.sentences += rep.sentences
        total.typed += rep.typed
        total.narrative += rep.narrative
        for k, v in (rep.by_type or {}).items():
            total.by_type[k] = total.by_type.get(k, 0) + v
    return all_claims, total
