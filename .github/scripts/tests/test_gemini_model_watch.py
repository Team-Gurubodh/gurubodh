"""Issue #400: weekly warning about Gemini model shutdown dates.

Tests for ``.github/scripts/gemini_model_watch.py``, written before the code
from accepted design v1 (issue #400, design comment). Run with:

    python -m unittest discover -s .github/scripts/tests -v

Expectations come from the accepted requirements R1-R6 and the fixture page in
``fixtures/``, not from the implementation.
"""

import ast
import json
import re
import subprocess
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import gemini_model_watch as watch  # noqa: E402

REPO = HERE.parents[2]
PAGE = (HERE / "fixtures" / "deprecations-page-reduced.md").read_text(encoding="utf-8")
HEADER = ("Model", "Release date", "Shutdown date", "Recommended replacement")
SOURCE_URL = "https://aistudio.google.com/docs/deprecations.md"
NO_DATE = "No shutdown date announced"
FLASH = "gemini-3.6-flash"
LITE = "gemini-3.1-flash-lite"
MARKER = re.compile(r"<!-- model-watch: notice [0-9a-f]{16} -->")
FAILURE_MARKER = "<!-- model-watch: failure -->"


def cell(tag: str, text: str) -> str:
    return f"<{tag}>\n\n{text}\n\n</{tag}>"


def make_page(rows, header=HEADER, first_cell_tag="td") -> str:
    """Build a small page shaped like the real one: Markdown around an HTML table."""
    head = "".join(cell("th", h) for h in header)
    body = ""
    for model, release, shutdown, replacement in rows:
        cells = [f"`{model}`", release, shutdown, replacement]
        body += "<tr>" + "".join(cell(first_cell_tag, c) if c else f"<{first_cell_tag}></{first_cell_tag}>" for c in cells) + "</tr>\n"
    return (
        "# Gemini deprecations\n\n## Gemini 3 models\n\n"
        f"<table>\n<thead>\n<tr>{head}</tr>\n</thead>\n<tbody>\n{body}</tbody>\n</table>\n"
    )


def write_profile(directory: Path, profile_id: str, model) -> None:
    document = {"component_schema_version": "1.0.0", "profile_id": profile_id, "proofreading": {"model": model}}
    (directory / f"{profile_id}.json").write_text(json.dumps(document), encoding="utf-8")


class FakeIssues:
    """Stands in for GitHubIssues: remembers what was created, like GitHub would."""

    def __init__(self):
        self.created = []  # (title, body)
        self.label_ensured = 0

    def ensure_label(self):
        self.label_ensured += 1

    def open_markers(self):
        found = set()
        for _, body in self.created:
            found.update(re.findall(r"<!-- model-watch: [^>]*-->", body))
        return found

    def create(self, title, body):
        self.created.append((title, body))

    def titles(self):
        return [title for title, _ in self.created]


class ParseRowsTests(unittest.TestCase):
    def test_fixture_page_yields_the_proofreading_default_row(self):
        rows = watch.parse_rows(PAGE)
        self.assertIn(watch.Row(FLASH, "July 21, 2026", NO_DATE, ""), rows)

    def test_fixture_page_row_with_date_and_replacement(self):
        rows = [r for r in watch.parse_rows(PAGE) if r.model == LITE]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0].shutdown, "May 7, 2027")
        self.assertEqual(rows[0].replacement, "gemini-3.5-flash-lite")

    def test_fixture_page_row_with_na_shutdown_keeps_replacement_sentence(self):
        row = next(r for r in watch.parse_rows(PAGE) if r.model == "gemini-3.5-flash")
        self.assertEqual(row.shutdown, "N/A")
        self.assertTrue(row.replacement.startswith(FLASH))
        self.assertNotIn("`", row.replacement)

    def test_model_in_a_replacement_cell_is_not_a_model_row(self):
        rows = watch.parse_rows(PAGE)
        own_rows = [r for r in rows if r.model == FLASH]
        self.assertEqual(len(own_rows), 1)
        self.assertGreater(sum(FLASH in r.replacement for r in rows), 1)

    def test_rows_written_with_th_cells_are_read_too(self):
        rows = watch.parse_rows(make_page([(FLASH, "July 21, 2026", NO_DATE, "")], first_cell_tag="th"))
        self.assertEqual([r.model for r in rows], [FLASH])

    def test_agent_tables_are_ignored(self):
        page = make_page([("some-agent", "May 1, 2026", "June 1, 2027", "")], header=("Agent",) + HEADER[1:])
        with self.assertRaises(watch.WatchError):
            watch.parse_rows(page)

    def test_renamed_header_is_a_layout_change(self):
        page = make_page([(FLASH, "x", NO_DATE, "")], header=("Name", "Release date", "Shutdown date", "Recommended replacement"))
        with self.assertRaises(watch.WatchError):
            watch.parse_rows(page)

    def test_page_without_tables_is_a_layout_change(self):
        with self.assertRaises(watch.WatchError):
            watch.parse_rows("# Gemini deprecations\n\nNothing here.\n")

    def test_an_error_page_is_a_layout_change(self):
        with self.assertRaises(watch.WatchError):
            watch.parse_rows("<html><body><h1>503 Service Unavailable</h1></body></html>")


class EvaluateTests(unittest.TestCase):
    def evaluate(self, rows, models=None):
        return watch.evaluate(models or {FLASH: ("gemini-3.6-flash-v1",)}, [watch.Row(*r) for r in rows])

    def test_no_shutdown_and_no_replacement_is_no_notice(self):
        self.assertEqual(self.evaluate([(FLASH, "x", NO_DATE, "")]), ([], []))

    def test_shutdown_date_is_a_notice(self):
        notices, problems = self.evaluate([(FLASH, "x", "May 7, 2027", "")])
        self.assertEqual(problems, [])
        self.assertEqual(notices, [watch.Notice(FLASH, "May 7, 2027", None, ("gemini-3.6-flash-v1",))])

    def test_replacement_alone_is_a_notice_with_na_shutdown(self):
        notices, problems = self.evaluate([(FLASH, "x", "N/A", "gemini-3.8-flash (routes automatically)")])
        self.assertEqual(problems, [])
        self.assertEqual(notices[0].shutdown, None)
        self.assertEqual(notices[0].replacement, "gemini-3.8-flash (routes automatically)")

    def test_replacement_with_no_shutdown_announced_is_a_notice(self):
        notices, _ = self.evaluate([(FLASH, "x", NO_DATE, "gemini-3.8-flash")])
        self.assertEqual(len(notices), 1)

    def test_date_and_replacement_are_both_reported(self):
        notices, _ = self.evaluate([(FLASH, "x", "May 7, 2027", "gemini-3.8-flash")])
        self.assertEqual((notices[0].shutdown, notices[0].replacement), ("May 7, 2027", "gemini-3.8-flash"))

    def test_missing_watched_model_is_a_problem_naming_it(self):
        notices, problems = self.evaluate([("some-other-model", "x", NO_DATE, "")])
        self.assertEqual(notices, [])
        self.assertEqual(len(problems), 1)
        self.assertIn(FLASH, problems[0])

    def test_model_listed_only_as_a_replacement_counts_as_missing(self):
        _, problems = self.evaluate([("older-model", "x", "June 1, 2026", FLASH)])
        self.assertEqual(len(problems), 1)

    def test_unknown_shutdown_wording_on_a_watched_row_is_a_problem(self):
        notices, problems = self.evaluate([(FLASH, "x", "TBD", "")])
        self.assertEqual(notices, [])
        self.assertEqual(len(problems), 1)
        self.assertIn(FLASH, problems[0])
        self.assertIn("TBD", problems[0])

    def test_partial_date_is_not_a_date(self):
        _, problems = self.evaluate([(FLASH, "x", "May 2027", "")])
        self.assertEqual(len(problems), 1)

    def test_unknown_wording_on_an_unwatched_row_is_ignored(self):
        rows = [(FLASH, "x", NO_DATE, ""), ("unwatched", "x", "Planned for Q2", "")]
        self.assertEqual(self.evaluate(rows), ([], []))

    def test_several_rows_for_one_model_any_notice_counts(self):
        rows = [(FLASH, "x", NO_DATE, ""), (FLASH, "x", "May 7, 2027", "")]
        notices, problems = self.evaluate(rows)
        self.assertEqual((len(notices), problems), (1, []))

    def test_one_bad_row_does_not_hide_a_notice_on_another_watched_model(self):
        models = {FLASH: ("a-v1",), LITE: ("b-v1",)}
        rows = [(FLASH, "x", "TBD", ""), (LITE, "x", "May 7, 2027", "gemini-3.5-flash-lite")]
        notices, problems = self.evaluate(rows, models)
        self.assertEqual([n.model for n in notices], [LITE])
        self.assertEqual(len(problems), 1)

    def test_every_model_gets_its_own_verdict_on_the_fixture_page(self):
        models = {FLASH: ("a-v1",), LITE: ("b-v1",), "gemini-3.5-flash": ("c-v1",), "no-such-model": ("d-v1",)}
        notices, problems = watch.evaluate(models, watch.parse_rows(PAGE))
        self.assertEqual(sorted(n.model for n in notices), ["gemini-3.1-flash-lite", "gemini-3.5-flash"])
        self.assertEqual(len(problems), 1)
        self.assertIn("no-such-model", problems[0])

    def test_the_default_model_has_no_notice_on_the_fixture_page(self):
        self.assertEqual(watch.evaluate({FLASH: ("a-v1",)}, watch.parse_rows(PAGE)), ([], []))


class NoticeMarkerTests(unittest.TestCase):
    def notice(self, **changes):
        base = dict(model=LITE, shutdown="May 7, 2027", replacement="gemini-3.5-flash-lite", profiles=("p-v1",))
        return watch.Notice(**{**base, **changes})

    def test_marker_has_the_documented_shape(self):
        self.assertRegex(self.notice().marker(), r"^<!-- model-watch: notice [0-9a-f]{16} -->$")

    def test_same_notice_gives_the_same_marker_whatever_the_profiles(self):
        self.assertEqual(self.notice().marker(), self.notice(profiles=("other-v1",)).marker())

    def test_marker_ignores_whitespace_differences(self):
        self.assertEqual(self.notice().marker(), self.notice(shutdown="May  7, 2027 ").marker())

    def test_changed_date_replacement_or_model_changes_the_marker(self):
        original = self.notice().marker()
        for change in ({"shutdown": "May 8, 2027"}, {"replacement": "other"}, {"model": FLASH}, {"shutdown": None}):
            self.assertNotEqual(original, self.notice(**change).marker(), change)


class WatchedModelsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def test_every_profile_is_read_and_profiles_sharing_a_model_are_grouped(self):
        write_profile(self.dir, "b-v1", FLASH)
        write_profile(self.dir, "a-v1", FLASH)
        write_profile(self.dir, "c-v1", LITE)
        self.assertEqual(watch.watched_models(self.dir), {FLASH: ("a-v1", "b-v1"), LITE: ("c-v1",)})

    def test_a_new_profile_needs_no_code_change(self):
        write_profile(self.dir, "a-v1", FLASH)
        before = watch.watched_models(self.dir)
        write_profile(self.dir, "new-v1", "gemini-9-brand-new")
        after = watch.watched_models(self.dir)
        self.assertEqual(set(after) - set(before), {"gemini-9-brand-new"})

    def test_extra_model_is_added_for_that_call_only(self):
        write_profile(self.dir, "a-v1", FLASH)
        models = watch.watched_models(self.dir, extra=LITE)
        self.assertEqual(set(models), {FLASH, LITE})
        self.assertNotIn(LITE, watch.watched_models(self.dir))

    def test_extra_model_that_is_already_watched_is_not_duplicated(self):
        write_profile(self.dir, "a-v1", FLASH)
        self.assertEqual(set(watch.watched_models(self.dir, extra=FLASH)), {FLASH})

    def test_no_profiles_is_an_error(self):
        with self.assertRaises(watch.WatchError):
            watch.watched_models(self.dir)

    def test_invalid_json_is_an_error(self):
        (self.dir / "bad-v1.json").write_text("{not json", encoding="utf-8")
        with self.assertRaises(watch.WatchError):
            watch.watched_models(self.dir)

    def test_missing_or_non_string_model_is_an_error(self):
        for model in (None, 7, ""):
            with self.subTest(model=model):
                for path in self.dir.glob("*.json"):
                    path.unlink()
                write_profile(self.dir, "a-v1", model)
                with self.assertRaises(watch.WatchError):
                    watch.watched_models(self.dir)
        (self.dir / "a-v1.json").write_text(json.dumps({"profile_id": "a-v1"}), encoding="utf-8")
        with self.assertRaises(watch.WatchError):
            watch.watched_models(self.dir)

    def test_the_real_repository_profiles_are_watched(self):
        """Guard against drift: the script must see what the CLI's commands really use."""
        cli = REPO / "tools" / "gurubodh-cli" / "config" / "job-components"
        models = watch.watched_models(cli / "profiles" / "proofreading")
        self.assertTrue(models)
        defaults = set()
        for command in (cli / "commands").glob("*.json"):
            profile_id = json.loads(command.read_text(encoding="utf-8")).get("default_profiles", {}).get("proofreading")
            if profile_id:
                profile = json.loads((cli / "profiles" / "proofreading" / f"{profile_id}.json").read_text(encoding="utf-8"))
                defaults.add(profile["proofreading"]["model"])
        self.assertTrue(defaults)
        self.assertLessEqual(defaults, set(models))


class FetchPageTests(unittest.TestCase):
    @staticmethod
    def response(body: bytes, content_type="text/markdown; charset=utf-8", status=200):
        reply = mock.MagicMock()
        reply.__enter__.return_value = reply
        reply.read.return_value = body
        reply.status = status
        reply.headers = {"Content-Type": content_type}
        reply.getcode.return_value = status
        return reply

    def fetch(self, side_effect, **kwargs):
        with mock.patch("urllib.request.urlopen", side_effect=side_effect) as opened, mock.patch("time.sleep"):
            try:
                return watch.fetch_page(SOURCE_URL, **kwargs), opened
            except watch.WatchError as error:
                return error, opened

    def test_returns_the_page_text(self):
        text, opened = self.fetch([self.response("# Gemini deprecations é".encode("utf-8"))])
        self.assertEqual(text, "# Gemini deprecations é")
        self.assertEqual(opened.call_count, 1)

    def test_transient_failures_are_retried(self):
        failures = [urllib.error.URLError("down"), urllib.error.HTTPError(SOURCE_URL, 503, "unavailable", {}, None)]
        text, opened = self.fetch(failures + [self.response(b"ok")])
        self.assertEqual(text, "ok")
        self.assertEqual(opened.call_count, 3)

    def test_gives_up_after_the_last_attempt_with_a_watch_error(self):
        error, opened = self.fetch(urllib.error.URLError("down"), attempts=3)
        self.assertIsInstance(error, watch.WatchError)
        self.assertEqual(opened.call_count, 3)

    def test_non_200_status_is_an_error(self):
        error, _ = self.fetch([self.response(b"nope", status=404)] * 3)
        self.assertIsInstance(error, watch.WatchError)

    def test_binary_content_is_an_error(self):
        error, _ = self.fetch([self.response(b"\x00\x01", content_type="application/octet-stream")] * 3)
        self.assertIsInstance(error, watch.WatchError)

    def test_each_request_has_a_timeout(self):
        _, opened = self.fetch([self.response(b"ok")], timeout=12)
        self.assertEqual(opened.call_args.kwargs.get("timeout"), 12)


class GitHubIssuesTests(unittest.TestCase):
    def run_with(self, stdout="", returncode=0):
        completed = subprocess.CompletedProcess(args=[], returncode=returncode, stdout=stdout, stderr="boom")
        return mock.patch("subprocess.run", return_value=completed)

    def test_ensure_label_creates_the_model_watch_label_idempotently(self):
        with self.run_with() as runner:
            watch.GitHubIssues().ensure_label()
        command = runner.call_args.args[0]
        self.assertEqual(command[:3], ["gh", "label", "create"])
        self.assertIn("model-watch", command)
        self.assertIn("--force", command)

    def test_open_markers_lists_open_labelled_issues_and_parses_markers(self):
        listing = json.dumps([
            {"body": "text\n<!-- model-watch: notice 0123456789abcdef -->\nmore"},
            {"body": FAILURE_MARKER},
            {"body": "unrelated issue with no marker"},
        ])
        with self.run_with(stdout=listing) as runner:
            markers = watch.GitHubIssues().open_markers()
        self.assertEqual(markers, {"<!-- model-watch: notice 0123456789abcdef -->", FAILURE_MARKER})
        command = runner.call_args.args[0]
        self.assertEqual(command[:3], ["gh", "issue", "list"])
        for expected in ("model-watch", "open", "200"):
            self.assertIn(expected, command)

    def test_create_labels_the_issue_and_passes_the_body_as_a_file_not_a_shell_string(self):
        with self.run_with() as runner:
            watch.GitHubIssues().create("A title", "A body")
        command = runner.call_args.args[0]
        self.assertEqual(command[:3], ["gh", "issue", "create"])
        self.assertEqual(command[command.index("--label") + 1], "model-watch")
        self.assertEqual(command[command.index("--title") + 1], "A title")
        self.assertIn("--body-file", command)
        self.assertNotIn("A body", command)
        self.assertNotEqual(runner.call_args.kwargs.get("shell"), True)

    def test_a_failing_gh_command_raises_watch_error(self):
        with self.run_with(returncode=1):
            with self.assertRaises(watch.WatchError):
                watch.GitHubIssues().open_markers()


class RunTests(unittest.TestCase):
    """The requirement-level behaviour R1-R6 with real parsing and a fake GitHub."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.profiles = Path(self.tmp.name)
        write_profile(self.profiles, "gemini-3.6-flash-v1", FLASH)
        self.issues = FakeIssues()

    def go(self, page, extra=None, profiles=None):
        def fetch():
            if isinstance(page, Exception):
                raise page
            return page
        return watch.run(profiles or self.profiles, fetch, self.issues, extra=extra)

    def watch_lite_too(self):
        write_profile(self.profiles, "lite-v1", LITE)

    def test_fixture_page_with_the_current_default_is_all_clear_and_files_nothing(self):
        self.assertEqual(self.go(PAGE), 0)
        self.assertEqual(self.issues.created, [])

    def test_a_notice_files_one_issue_naming_model_date_replacement_profile_and_source(self):
        self.watch_lite_too()
        self.assertEqual(self.go(PAGE), 0)
        self.assertEqual(self.issues.titles(), ["Gemini model gemini-3.1-flash-lite has a shutdown notice"])
        body = self.issues.created[0][1]
        for expected in (LITE, "May 7, 2027", "gemini-3.5-flash-lite", "lite-v1", SOURCE_URL):
            self.assertIn(expected, body)
        self.assertEqual(len(MARKER.findall(body)), 1)
        self.assertGreaterEqual(self.issues.label_ensured, 1)

    def test_a_second_run_files_no_duplicate(self):
        self.watch_lite_too()
        self.go(PAGE)
        self.assertEqual(self.go(PAGE), 0)
        self.assertEqual(len(self.issues.created), 1)

    def test_a_changed_notice_files_a_new_issue_while_the_old_one_is_open(self):
        self.watch_lite_too()
        self.go(PAGE)
        self.go(PAGE.replace("May 7, 2027", "March 3, 2027"))
        self.assertEqual(len(self.issues.created), 2)
        self.assertIn("March 3, 2027", self.issues.created[1][1])

    def test_two_notices_in_one_run_file_two_issues(self):
        self.watch_lite_too()
        write_profile(self.profiles, "old-v1", "gemini-3.5-flash")
        self.assertEqual(self.go(PAGE), 0)
        self.assertEqual(len(self.issues.created), 2)

    def test_a_missing_watched_model_fails_and_files_one_failure_issue(self):
        write_profile(self.profiles, "ghost-v1", "no-such-model")
        self.assertEqual(self.go(PAGE), 1)
        self.assertEqual(self.issues.titles(), ["Gemini model watch cannot read the deprecations page"])
        body = self.issues.created[0][1]
        self.assertIn(FAILURE_MARKER, body)
        self.assertIn("no-such-model", body)

    def test_a_second_failed_run_files_no_duplicate_but_still_fails(self):
        write_profile(self.profiles, "ghost-v1", "no-such-model")
        self.go(PAGE)
        self.assertEqual(self.go(PAGE), 1)
        self.assertEqual(len(self.issues.created), 1)

    def test_a_different_cause_while_a_failure_issue_is_open_files_nothing_new(self):
        write_profile(self.profiles, "ghost-v1", "no-such-model")
        self.go(PAGE)
        self.assertEqual(self.go(watch.WatchError("unreachable")), 1)
        self.assertEqual(len(self.issues.created), 1)

    def test_changed_layout_fails_and_never_reports_all_clear(self):
        page = make_page([(FLASH, "x", NO_DATE, "")], header=("Name", "Release", "Shutdown", "Replacement"))
        self.assertEqual(self.go(page), 1)
        self.assertEqual(self.issues.titles(), ["Gemini model watch cannot read the deprecations page"])

    def test_an_unreachable_page_fails_with_one_failure_issue(self):
        self.assertEqual(self.go(watch.WatchError("could not fetch after 3 attempts")), 1)
        self.assertEqual(len(self.issues.created), 1)
        self.assertIn("could not fetch after 3 attempts", self.issues.created[0][1])

    def test_a_broken_profile_fails_with_a_failure_issue_and_does_not_read_the_page(self):
        (self.profiles / "bad-v1.json").write_text("{", encoding="utf-8")
        fetched = []
        code = watch.run(self.profiles, lambda: fetched.append(1) or PAGE, self.issues)
        self.assertEqual(code, 1)
        self.assertEqual(len(self.issues.created), 1)
        self.assertEqual(fetched, [])

    def test_unrecognised_wording_on_a_watched_row_fails(self):
        self.assertEqual(self.go(make_page([(FLASH, "x", "Coming soon", "")])), 1)
        self.assertIn("Coming soon", self.issues.created[0][1])

    def test_understood_notices_are_filed_before_the_failure_issue_and_the_run_still_fails(self):
        self.watch_lite_too()
        write_profile(self.profiles, "ghost-v1", "no-such-model")
        self.assertEqual(self.go(PAGE), 1)
        self.assertEqual(self.issues.titles(), [
            "Gemini model gemini-3.1-flash-lite has a shutdown notice",
            "Gemini model watch cannot read the deprecations page",
        ])

    def test_extra_model_is_watched_for_that_run(self):
        self.assertEqual(self.go(PAGE, extra=LITE), 0)
        self.assertEqual(len(self.issues.created), 1)
        self.assertIn(LITE, self.issues.created[0][1])

    def test_page_text_cannot_break_the_marker_or_flood_the_issue(self):
        hostile = "ok --> <script>alert(1)</script> @everyone " + "x" * 5000
        page = make_page([(FLASH, "x", "May 7, 2027", hostile)])
        self.assertEqual(self.go(page), 0)
        body = self.issues.created[0][1]
        self.assertEqual(len(MARKER.findall(body)), 1)
        self.assertEqual(len(re.findall(r"<!-- model-watch:", body)), 1)
        self.assertLess(len(body), 3000)
        self.assertNotIn("x" * 600, body)
        outside_code = re.sub(r"```.*?```", "", body, flags=re.S)
        self.assertNotIn("<script>", outside_code)
        self.assertNotIn("@everyone", outside_code)


class IsolationTests(unittest.TestCase):
    """R6 and design D1: the watcher is standard-library only and never touches the proofreading path."""

    def test_the_script_imports_only_the_standard_library(self):
        tree = ast.parse((HERE.parent / "gemini_model_watch.py").read_text(encoding="utf-8"))
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                imported.add(node.module.split(".")[0])
        self.assertLessEqual(imported, set(sys.stdlib_module_names) | {"__future__"})

    def test_the_script_never_mentions_the_gemini_api_client(self):
        source = (HERE.parent / "gemini_model_watch.py").read_text(encoding="utf-8")
        for forbidden in ("google.genai", "generate_content", "GEMINI_API_KEY", "GOOGLE_API_KEY"):
            self.assertNotIn(forbidden, source)


if __name__ == "__main__":
    unittest.main()
