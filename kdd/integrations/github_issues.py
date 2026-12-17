"""File generated tickets as GitHub Issues.

Opt-in and safe by default: the filer runs in ``dry_run`` mode unless it is
given a token and dry_run is switched off, so it can be exercised — and unit
tested — without a network call or credentials. When live, it POSTs one issue
per ticket to the GitHub REST API, reusing the ticket's title, Markdown body and
labels verbatim.

    filer = GitHubIssueFiler("owner/repo", token=os.environ.get("GITHUB_TOKEN"))
    report = filer.file(tickets)         # dry-run: returns the payloads it would send
    report = filer.file(tickets, live=True)   # requires a token

No credentials are read implicitly; a token must be passed in.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass, field

from ..models import Ticket

_API = "https://api.github.com"


@dataclass
class FileOutcome:
    ticket_id: str
    title: str
    labels: list[str]
    url: str | None = None          # set when actually created
    dry_run: bool = True
    error: str | None = None


@dataclass
class FileReport:
    repo: str
    outcomes: list[FileOutcome] = field(default_factory=list)

    @property
    def created(self) -> int:
        return sum(1 for o in self.outcomes if o.url)

    @property
    def failed(self) -> int:
        return sum(1 for o in self.outcomes if o.error)

    def to_dict(self) -> dict:
        return {
            "repo": self.repo,
            "created": self.created,
            "failed": self.failed,
            "outcomes": [o.__dict__ for o in self.outcomes],
        }


class GitHubIssueFiler:
    def __init__(self, repo: str, token: str | None = None) -> None:
        if "/" not in repo:
            raise ValueError("repo must be 'owner/name'")
        self.repo = repo
        self.token = token

    def _payload(self, t: Ticket) -> dict:
        return {"title": t.title, "body": t.body, "labels": list(t.labels)}

    def file(self, tickets: list[Ticket], live: bool = False,
             limit: int | None = None) -> FileReport:
        report = FileReport(repo=self.repo)
        chosen = tickets[: limit] if limit else tickets
        do_live = live and bool(self.token)

        for t in chosen:
            if not do_live:
                report.outcomes.append(FileOutcome(
                    ticket_id=t.id, title=t.title, labels=list(t.labels),
                    dry_run=True,
                ))
                continue
            try:
                url = self._post(self._payload(t))
                report.outcomes.append(FileOutcome(
                    ticket_id=t.id, title=t.title, labels=list(t.labels),
                    url=url, dry_run=False,
                ))
            except Exception as exc:  # noqa: BLE001
                report.outcomes.append(FileOutcome(
                    ticket_id=t.id, title=t.title, labels=list(t.labels),
                    dry_run=False, error=str(exc),
                ))
        return report

    def _post(self, payload: dict) -> str:  # pragma: no cover - needs network+token
        req = urllib.request.Request(
            f"{_API}/repos/{self.repo}/issues",
            data=json.dumps(payload).encode(),
            method="POST",
            headers={
                "Authorization": f"Bearer {self.token}",
                "Accept": "application/vnd.github+json",
                "Content-Type": "application/json",
                "User-Agent": "kdd-detector",
            },
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = json.loads(resp.read().decode())
        return body.get("html_url", "")
