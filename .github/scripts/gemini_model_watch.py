#!/usr/bin/env python3
"""Warn when a Gemini model used for proofreading has a shutdown date or replacement.

Issue #400. Run weekly by ``.github/workflows/gemini-model-watch.yml``.

The script reads the model of every proofreading profile, looks each one up in
Google's deprecations page (the Markdown version), and opens a GitHub issue,
labelled ``model-watch``, for each notice that has no open issue yet. If it
cannot read the profiles or the page, or cannot find a watched model, it opens
one failure issue (if none is open) and exits 1. It never reports "all clear"
when it is unsure. It does not call the Gemini API.

Standard library only: the workflow installs nothing.
"""

from __future__ import annotations

import argparse
import hashlib
import html.parser
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Callable

SOURCE_URL = "https://aistudio.google.com/docs/deprecations.md"
LABEL = "model-watch"
FAILURE_MARKER = "<!-- model-watch: failure -->"
HEADER = ("Model", "Release date", "Shutdown date", "Recommended replacement")
NO_SHUTDOWN = frozenset({"No shutdown date announced", "N/A"})
DATE_FORMAT = "%B %d, %Y"
EXTRA_PROFILE_LABEL = "manual extra_model input"
MAX_PAGE_BYTES = 5 * 1024 * 1024
MAX_ISSUES_LISTED = 200
MAX_TEXT = 300
FAILURE_TITLE = "Gemini model watch cannot read the deprecations page"
_MARKER_PATTERN = re.compile(r"<!-- model-watch: (?:notice [0-9a-f]{16}|failure) -->")
_MODEL_PATTERN = re.compile(r"^[a-z0-9][a-z0-9._-]*$")


class WatchError(Exception):
    """Something prevents a reliable answer; the run must fail rather than report all clear."""


@dataclass(frozen=True)
class Row:
    model: str
    release: str
    shutdown: str
    replacement: str


@dataclass(frozen=True)
class Notice:
    model: str
    shutdown: str | None
    replacement: str | None
    profiles: tuple[str, ...]

    def marker(self) -> str:
        """Identify this notice: the same model, shutdown text and replacement."""
        parts = (self.model, self.shutdown or "", self.replacement or "")
        digest = hashlib.sha256("\x1f".join(_normalise(p) for p in parts).encode("utf-8")).hexdigest()
        return f"<!-- model-watch: notice {digest[:16]} -->"


def _normalise(text: str) -> str:
    return " ".join(text.split())


def _page_text(text: str) -> str:
    """Make page text safe to show: one line, no backticks, capped."""
    text = _normalise(text).replace("`", "'")
    return text if len(text) <= MAX_TEXT else text[: MAX_TEXT - 1] + "…"


# --- profiles ---------------------------------------------------------------


def watched_models(profile_dir: Path, extra: str | None = None) -> dict[str, tuple[str, ...]]:
    """Map each proofreading model to the profiles that use it, read from the profile files."""
    models: dict[str, set[str]] = {}
    for path in sorted(Path(profile_dir).glob("*.json")):
        try:
            document = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            raise WatchError(f"Profile {path.name} cannot be read as JSON: {error}") from None
        proofreading = document.get("proofreading") if isinstance(document, dict) else None
        model = proofreading.get("model") if isinstance(proofreading, dict) else None
        if not isinstance(model, str) or not model.strip():
            raise WatchError(f"Profile {path.name} has no proofreading.model string.")
        profile_id = document.get("profile_id")
        models.setdefault(model.strip(), set()).add(profile_id if isinstance(profile_id, str) else path.stem)
    if not models:
        raise WatchError(f"No proofreading profiles found in {profile_dir}.")
    if extra and extra.strip():
        models.setdefault(extra.strip(), {EXTRA_PROFILE_LABEL})
    return {model: tuple(sorted(ids)) for model, ids in models.items()}


# --- the page ---------------------------------------------------------------


def fetch_page(url: str = SOURCE_URL, *, attempts: int = 3, timeout: float = 30) -> str:
    """Download the page as text, retrying transient failures."""
    last = "no attempt was made"
    for attempt in range(1, attempts + 1):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "gemini-model-watch"})
            with urllib.request.urlopen(request, timeout=timeout) as reply:
                status = getattr(reply, "status", 200)
                content_type = reply.headers.get("Content-Type", "")
                body = reply.read(MAX_PAGE_BYTES + 1)
            if status != 200:
                last = f"HTTP status {status}"
            elif not content_type.startswith("text/"):
                last = f"unexpected content type {content_type!r}"
            elif len(body) > MAX_PAGE_BYTES:
                last = "page is larger than expected"
            else:
                try:
                    return body.decode("utf-8")
                except UnicodeDecodeError:
                    last = "page is not valid UTF-8"
        except (urllib.error.URLError, OSError, TimeoutError) as error:
            last = f"{type(error).__name__}: {error}"
        if attempt < attempts:
            time.sleep(2 * attempt)
    raise WatchError(f"Could not fetch {url} after {attempts} attempts: {last}")


class _TableParser(html.parser.HTMLParser):
    """Collect every ``<table>`` of the page as a list of rows of cell texts."""

    def __init__(self) -> None:
        super().__init__()
        self.tables: list[list[list[str]]] = []
        self._row: list[str] | None = None
        self._cell: list[str] | None = None

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag == "table":
            self.tables.append([])
        elif tag == "tr" and self.tables:
            self._finish_row()
            self._row = []
        elif tag in ("td", "th") and self._row is not None:
            self._finish_cell()
            self._cell = []

    def handle_endtag(self, tag: str) -> None:
        if tag in ("td", "th"):
            self._finish_cell()
        elif tag == "tr":
            self._finish_row()
        elif tag == "table":
            self._finish_row()

    def handle_data(self, data: str) -> None:
        if self._cell is not None:
            self._cell.append(data)

    def _finish_cell(self) -> None:
        if self._cell is not None and self._row is not None:
            self._row.append(_normalise("".join(self._cell)).replace("`", ""))
        self._cell = None

    def _finish_row(self) -> None:
        self._finish_cell()
        if self._row is not None and self.tables:
            self.tables[-1].append(self._row)
        self._row = None


def parse_rows(page: str) -> list[Row]:
    """Rows of every table headed ``Model | Release date | Shutdown date | Recommended replacement``."""
    parser = _TableParser()
    parser.feed(page)
    parser.close()
    rows: list[Row] = []
    matching = 0
    for table in parser.tables:
        if not table or tuple(table[0]) != HEADER:
            continue
        matching += 1
        rows.extend(Row(*cells) for cells in table[1:] if len(cells) == len(HEADER))
    if not matching:
        raise WatchError(
            "The page has no table headed " + " | ".join(HEADER) + "; its layout may have changed."
        )
    return rows


def _is_date(text: str) -> bool:
    try:
        datetime.strptime(text, DATE_FORMAT)
    except ValueError:
        return False
    return True


def evaluate(
    models: dict[str, tuple[str, ...]], rows: list[Row]
) -> tuple[list[Notice], list[str]]:
    """Notices for watched models, and problems that stop us trusting the answer.

    Strict on the watched models' own rows only: every such row must be
    understood. Rows of other models are ignored.
    """
    notices: list[Notice] = []
    problems: list[str] = []
    for model in sorted(models):
        own = [row for row in rows if row.model == model]
        if not own:
            problems.append(f"{model}: no row for this model was found in the deprecations tables.")
            continue
        seen: set[tuple[str | None, str | None]] = set()
        for row in own:
            shutdown = row.shutdown
            if shutdown in NO_SHUTDOWN:
                shutdown_text = None
            elif _is_date(shutdown):
                shutdown_text = shutdown
            else:
                problems.append(f"{model}: cannot understand the shutdown cell {_page_text(shutdown)!r}.")
                continue
            replacement = row.replacement or None
            if (shutdown_text or replacement) and (shutdown_text, replacement) not in seen:
                seen.add((shutdown_text, replacement))
                notices.append(Notice(model, shutdown_text, replacement, models[model]))
    return notices, problems


# --- GitHub -----------------------------------------------------------------


class GitHubIssues:
    """The only code that talks to GitHub, through the ``gh`` command line tool."""

    def _gh(self, *args: str) -> str:
        result = subprocess.run(["gh", *args], capture_output=True, text=True, check=False)
        if result.returncode != 0:
            raise WatchError(f"gh {' '.join(args[:2])} failed: {_page_text(result.stderr or '')}")
        return result.stdout

    def ensure_label(self) -> None:
        self._gh(
            "label", "create", LABEL, "--force",
            "--description", "Weekly Gemini model shutdown watch",
            "--color", "fbca04",
        )

    def open_markers(self) -> set[str]:
        listing = self._gh(
            "issue", "list", "--label", LABEL, "--state", "open",
            "--limit", str(MAX_ISSUES_LISTED), "--json", "body",
        )
        try:
            issues = json.loads(listing)
        except ValueError:
            raise WatchError("gh issue list did not return JSON.") from None
        return {
            marker
            for issue in issues
            for marker in _MARKER_PATTERN.findall(issue.get("body") or "")
        }

    def create(self, title: str, body: str) -> None:
        with tempfile.TemporaryDirectory() as directory:
            body_file = Path(directory) / "body.md"
            body_file.write_text(body, encoding="utf-8")
            self._gh("issue", "create", "--title", title, "--label", LABEL, "--body-file", str(body_file))


def _run_url() -> str | None:
    server, repository, run_id = (os.environ.get(k) for k in ("GITHUB_SERVER_URL", "GITHUB_REPOSITORY", "GITHUB_RUN_ID"))
    return f"{server}/{repository}/actions/runs/{run_id}" if server and repository and run_id else None


def notice_issue(notice: Notice) -> tuple[str, str]:
    title = f"Gemini model {notice.model} has a shutdown notice"
    body = f"""Google's deprecations page lists a notice for a model used for proofreading.

- Model: `{notice.model}`
- Used by: {", ".join(f"`{p}`" for p in notice.profiles)}
- Source: {SOURCE_URL}

What the page says:

```text
Shutdown date: {_page_text(notice.shutdown) if notice.shutdown else "none listed"}
Recommended replacement: {_page_text(notice.replacement) if notice.replacement else "none listed"}
```

Choose and test another model before the date, then change the profile. This
check opens a new issue each week while the notice is listed and no issue for
it is open, so closing this one without changing the profile only silences it
until the next run.

{notice.marker()}
"""
    return title, body


def failure_issue(problems: list[str]) -> tuple[str, str]:
    listed = "\n".join(f"- {_page_text(problem)}" for problem in problems)
    run = _run_url()
    body = f"""The weekly Gemini model check could not reach a reliable answer, so it is **not** reporting "all clear".

```text
{listed}
```

- Source: {SOURCE_URL}
{f"- Run: {run}" if run else ""}

Check the deprecations page by hand before large `prep-subject` runs until this is fixed.
No further failure issue is opened while this one is open.

{FAILURE_MARKER}
"""
    return FAILURE_TITLE, body


# --- orchestration ----------------------------------------------------------


def run(
    profile_dir: Path,
    fetch: Callable[[], str],
    issues: GitHubIssues,
    extra: str | None = None,
    log: Callable[[str], None] = lambda message: None,
) -> int:
    """Check every watched model; return 0, or 1 if anything could not be trusted."""
    notices: list[Notice] = []
    problems: list[str] = []
    try:
        models = watched_models(profile_dir, extra)
        log(f"Watching {len(models)} model(s): {', '.join(sorted(models))}")
        notices, problems = evaluate(models, parse_rows(fetch()))
    except WatchError as error:
        problems = [str(error)]
    log(f"{len(notices)} notice(s), {len(problems)} problem(s).")
    for problem in problems:
        log(f"PROBLEM: {problem}")
    if not notices and not problems:
        log("No watched model has a shutdown date or replacement listed.")
        return 0
    try:
        issues.ensure_label()
        existing = issues.open_markers()
        for notice in notices:
            if notice.marker() in existing:
                log(f"Issue already open for {notice.model}; not opening another.")
                continue
            issues.create(*notice_issue(notice))
            existing.add(notice.marker())
            log(f"Opened an issue for {notice.model}.")
        if problems:
            if FAILURE_MARKER in existing:
                log("A failure issue is already open; not opening another.")
            else:
                issues.create(*failure_issue(problems))
                log("Opened a failure issue.")
    except WatchError as error:
        log(f"PROBLEM: could not update GitHub issues: {error}")
        return 1
    return 1 if problems else 0


def main(argv: list[str] | None = None) -> int:
    default_profiles = Path(__file__).resolve().parents[2] / "tools/gurubodh-cli/config/job-components/profiles/proofreading"
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--profiles", type=Path, default=default_profiles, help="folder of proofreading profile JSON files")
    parser.add_argument("--extra-model", default="", help="also watch this model for this run only")
    args = parser.parse_args(argv)
    extra = args.extra_model.strip()
    if extra and not _MODEL_PATTERN.match(extra):
        parser.error(f"--extra-model {extra!r} is not a plausible model name")
    return run(args.profiles, fetch_page, GitHubIssues(), extra or None, log=lambda message: print(message, flush=True))


if __name__ == "__main__":
    sys.exit(main())
