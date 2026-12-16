"""Issue #399: stop when Gemini answers with a model other than the requested one.

These tests drive the real ``GeminiProofreader`` and ``ProofreadingService``
with a scripted fake Gemini client, so the check, the retry policy and the
``prep-subject`` / ``lab proofread`` failure paths are exercised together.
"""

import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import replace
from io import StringIO
from pathlib import Path
from types import SimpleNamespace

from docx import Document

from policy_fixtures import proofreading_settings, synthetic_source_fonts
from synthetic_jobs import write_catalog
from test_prep_subject_checkpoints import config, prepare_unicode, write_docx

from gurubodh.errors import GurubodhError
from gurubodh.lab_proofread import run_lab_proofread
from gurubodh.locales import locale_spec
from gurubodh.prep_subject_checkpoints import (
    JOB_STATE_RELATIVE_PATH,
    run_resumable_prep_job,
)
from gurubodh.project import ProjectContext
from gurubodh.proofreading.errors import ProofreadingError
from gurubodh.proofreading.gemini import GeminiProofreader, GeminiTransport
from gurubodh.proofreading.service import (
    ProofreadingService,
    RawProofreadingResponse,
)


REQUESTED = "gemini-3.6-flash"
SUBSTITUTE = "gemini-3.8-flash"
MATCH = object()  # the scripted answer reports the requested model
NO_NAME = None  # the scripted answer carries no model name

THREE_CHAPTERS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>
    <w:p><w:r><w:rPr><w:rFonts w:ascii="Mangal" /></w:rPr><w:t>विषय परीक्षण</w:t></w:r></w:p>
    <w:p><w:r><w:rPr><w:rFonts w:ascii="Mangal" /></w:rPr><w:t>CHAPTER 1</w:t></w:r></w:p>
    <w:p><w:r><w:rPr><w:rFonts w:ascii="Mangal" /></w:rPr><w:t>पहला पाठ।</w:t></w:r></w:p>
    <w:p><w:r><w:rPr><w:rFonts w:ascii="Mangal" /></w:rPr><w:t>CHAPTER 2</w:t></w:r></w:p>
    <w:p><w:r><w:rPr><w:rFonts w:ascii="Mangal" /></w:rPr><w:t>दूसरा पाठ।</w:t></w:r></w:p>
    <w:p><w:r><w:rPr><w:rFonts w:ascii="Mangal" /></w:rPr><w:t>CHAPTER 3</w:t></w:r></w:p>
    <w:p><w:r><w:rPr><w:rFonts w:ascii="Mangal" /></w:rPr><w:t>तीसरा पाठ।</w:t></w:r></w:p>
    <w:sectPr />
  </w:body>
</w:document>
"""


class FakeTypes:
    class GenerateContentConfig:
        def __init__(self, **kwargs):
            self.kwargs = kwargs


class ScriptedModels:
    """Answer each request with the next scripted model name, echoing the source."""

    def __init__(self, answers, requested):
        self.answers = list(answers)
        self.requested = requested
        self.calls = []

    def generate_content(self, *, model, contents, config):
        self.calls.append(model)
        source = contents.removeprefix("<source-text>\n").removesuffix(
            "\n</source-text>"
        )
        answer = self.answers[len(self.calls) - 1]
        reported = self.requested if answer is MATCH else answer
        return SimpleNamespace(
            text=json.dumps({"corrected_text": source, "edits": []}),
            usage_metadata=None,
            model_version=reported,
        )


class ScriptedClient:
    def __init__(self, answers, requested=REQUESTED):
        self.models = ScriptedModels(answers, requested)


def proofreader(answers, **settings_changes):
    settings = proofreading_settings(min_request_interval_seconds=0, **settings_changes)
    return GeminiProofreader(
        settings,
        locale_spec("hi-IN"),
        client=ScriptedClient(answers, settings.model),
        types_module=FakeTypes,
        sleep=lambda seconds: None,
    )


def requests_made(reader):
    return len(reader.client.models.calls)


class FakeTransport:
    def __init__(self, answering_model):
        self.answering_model = answering_model
        self.calls = []
        self.last_request_elapsed_seconds = 0.0

    def send(self, text, progress=None):
        self.calls.append(text)
        return RawProofreadingResponse(
            text=json.dumps({"corrected_text": text, "edits": []}),
            elapsed_seconds=0.1,
            usage=None,
            answering_model=self.answering_model,
        )


def service(answering_model, **settings_changes):
    settings = proofreading_settings(min_request_interval_seconds=0, **settings_changes)
    transport = FakeTransport(answering_model)
    return (
        ProofreadingService(
            settings,
            transport,
            provider_name="Gemini",
            locale=locale_spec("hi-IN"),
            sleep=lambda seconds: None,
        ),
        transport,
    )


class ServiceModelCheckTests(unittest.TestCase):
    def test_matching_model_passes_and_is_not_retried_or_altered(self):
        svc, transport = service(REQUESTED)
        result = svc.proofread("पाठ")
        self.assertEqual(result["corrected_text"], "पाठ")
        self.assertEqual(len(transport.calls), 1)

    def test_other_model_is_one_request_and_a_non_retryable_global_error(self):
        svc, transport = service(SUBSTITUTE, max_retries=5)
        with self.assertRaises(ProofreadingError) as caught:
            svc.proofread("पाठ")
        error = caught.exception
        self.assertEqual(error.code, "model_mismatch")
        self.assertFalse(error.retryable)
        self.assertEqual(len(transport.calls), 1)
        # The API did answer: count it the way validation failures are counted.
        self.assertEqual(error.request_attempts, 1)
        self.assertEqual(error.successful_request_attempts, 1)
        self.assertIsNotNone(error.request_diagnostics)
        self.assertIn(REQUESTED, str(error))
        self.assertIn(SUBSTITUTE, str(error))

    def test_missing_model_name_is_a_mismatch(self):
        for missing in (None,):
            with self.subTest(answering_model=missing):
                svc, transport = service(missing)
                with self.assertRaises(ProofreadingError) as caught:
                    svc.proofread("पाठ")
                self.assertEqual(caught.exception.code, "model_mismatch")
                self.assertIn("no model name", str(caught.exception))
                self.assertIn(REQUESTED, str(caught.exception))
                self.assertEqual(len(transport.calls), 1)

    def test_comparison_is_exact(self):
        for answered in (
            f"models/{REQUESTED}",
            REQUESTED.upper(),
            f" {REQUESTED}",
            f"{REQUESTED}-preview",
        ):
            with self.subTest(answered=answered):
                svc, _ = service(answered)
                with self.assertRaises(ProofreadingError) as caught:
                    svc.proofread("पाठ")
                self.assertEqual(caught.exception.code, "model_mismatch")

    def test_message_keeps_recovery_steps_within_the_audit_limit(self):
        svc, _ = service("y" * 200, model="x" * 200)
        with self.assertRaises(ProofreadingError) as caught:
            svc.proofread("पाठ")
        message = " ".join(str(caught.exception).split())
        self.assertLessEqual(len(message), 500)
        for essential in (
            "https://aistudio.google.com/docs/deprecations",
            "--resume",
            "--overwrite",
            "--proofreading-profile",
            "Nothing was published",
        ):
            self.assertIn(essential, message)
        # Long names are clipped, not dropped.
        self.assertIn("x" * 60, message)
        self.assertNotIn("x" * 61, message)


class TransportReportsAnsweringModelTests(unittest.TestCase):
    def send(self, model_version):
        settings = proofreading_settings(min_request_interval_seconds=0)
        client = SimpleNamespace(
            models=SimpleNamespace(
                generate_content=lambda **kwargs: SimpleNamespace(
                    text="{}", usage_metadata=None, model_version=model_version
                )
            )
        )
        transport = GeminiTransport(
            settings, locale_spec("hi-IN"), client=client, types_module=FakeTypes
        )
        return transport.send("पाठ")

    def test_reports_the_model_version_of_the_response(self):
        self.assertEqual(self.send(REQUESTED).answering_model, REQUESTED)

    def test_anything_that_is_not_a_non_empty_string_is_no_model_name(self):
        for value in (None, "", 7, ["gemini"]):
            with self.subTest(model_version=value):
                self.assertIsNone(self.send(value).answering_model)

    def test_a_response_without_the_attribute_is_no_model_name(self):
        settings = proofreading_settings(min_request_interval_seconds=0)
        client = SimpleNamespace(
            models=SimpleNamespace(
                generate_content=lambda **kwargs: SimpleNamespace(
                    text="{}", usage_metadata=None
                )
            )
        )
        transport = GeminiTransport(
            settings, locale_spec("hi-IN"), client=client, types_module=FakeTypes
        )
        self.assertIsNone(transport.send("पाठ").answering_model)


class PrepSubjectModelMismatchTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(synthetic_source_fonts())
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        write_docx(self.root / "source.docx", THREE_CHAPTERS)
        self.job = config(self.root)
        self.subject = self.root / "subject" / "hi-IN"
        self.published = {
            self.subject / "chapters" / "text_and_metadata" / "previous.txt": "canonical",
            self.subject / "chapters" / "msword" / "previous.docx": "derived docx",
            self.subject / "chapters" / "semantic_chunks" / "previous.json": "chunks",
            self.subject / "full_subject" / "previous.docx": "legacy full subject",
        }

    def seed_published_content(self):
        for path, value in self.published.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(value, encoding="utf-8")

    def assert_published_content_untouched(self):
        for path, value in self.published.items():
            self.assertEqual(path.read_text(encoding="utf-8"), value)

    def run_job(self, reader, *, overwrite=False, resume=False):
        return self.run_job_for(self.job, reader, overwrite=overwrite, resume=resume)

    def run_job_for(self, job, reader, *, overwrite=False, resume=False):
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            return run_resumable_prep_job(
                job,
                "python3 -m gurubodh prep-subject",
                overwrite,
                resume,
                prepare_unicode,
                proofreader=reader,
            )

    def run_expecting_mismatch(self, reader, **kwargs):
        with self.assertRaises(ProofreadingError) as caught:
            self.run_job(reader, **kwargs)
        self.assertEqual(caught.exception.code, "model_mismatch")
        return caught.exception

    def state(self):
        return json.loads(
            (self.subject / JOB_STATE_RELATIVE_PATH).read_text(encoding="utf-8")
        )

    def chapter_states(self):
        return [chapter["state"] for chapter in self.state()["chapters"]]

    def latest_report(self):
        reports = sorted((self.subject / "run_reports" / "prep-subject").glob("*.json"))
        self.assertTrue(reports, "an audit report must be written")
        return json.loads(reports[-1].read_text(encoding="utf-8"))

    def assert_stopped_run(self, error, *, chapters, requests, reader):
        self.assertEqual(self.chapter_states(), chapters)
        self.assertEqual(self.state()["state"], "failed")
        self.assertEqual(requests_made(reader), requests)
        self.assertFalse(
            (self.subject / "chapters" / "chapter_content_manifest.json").exists()
        )
        report = self.latest_report()
        self.assertEqual(report["run_identity"]["status"], "failed")
        self.assertEqual(report["failure"]["code"], "model_mismatch")
        self.assertEqual(report["failure"]["stage"], "proofreading")
        # R3: the essential text survives the 500-character audit limit intact.
        self.assertEqual(report["failure"]["message"], " ".join(str(error).split()))
        self.assertLessEqual(len(report["failure"]["message"]), 500)

    def test_fresh_run_stops_at_the_first_mismatch(self):
        reader = proofreader([MATCH, SUBSTITUTE, MATCH])
        error = self.run_expecting_mismatch(reader)
        self.assert_stopped_run(
            error,
            chapters=["succeeded", "failed", "pending"],
            requests=2,
            reader=reader,
        )
        self.assertIn(REQUESTED, str(error))
        self.assertIn(SUBSTITUTE, str(error))

    def test_first_chapter_mismatch_leaves_every_other_chapter_pending(self):
        reader = proofreader([SUBSTITUTE, MATCH, MATCH])
        error = self.run_expecting_mismatch(reader)
        self.assert_stopped_run(
            error,
            chapters=["failed", "pending", "pending"],
            requests=1,
            reader=reader,
        )

    def test_response_without_a_model_name_stops_the_run(self):
        reader = proofreader([MATCH, NO_NAME, MATCH])
        error = self.run_expecting_mismatch(reader)
        self.assert_stopped_run(
            error,
            chapters=["succeeded", "failed", "pending"],
            requests=2,
            reader=reader,
        )
        self.assertIn("no model name", str(error))

    def test_resume_after_a_temporary_substitution_completes_without_repeats(self):
        self.run_expecting_mismatch(proofreader([MATCH, SUBSTITUTE, MATCH]))
        self.assertEqual(self.chapter_states(), ["succeeded", "failed", "pending"])

        second = proofreader([MATCH, MATCH])
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            result = run_resumable_prep_job(
                self.job,
                "python3 -m gurubodh prep-subject",
                False,
                True,
                prepare_unicode,
                proofreader=second,
            )
        self.assertEqual(result["status"], "succeeded")
        self.assertEqual(requests_made(second), 2)  # chapters 2 and 3 only
        self.assertEqual(
            self.chapter_states(), ["succeeded", "succeeded", "succeeded"]
        )
        self.assertTrue(
            (self.subject / "chapters" / "chapter_content_manifest.json").is_file()
        )

    def test_resume_stops_again_at_the_first_mismatched_response(self):
        # Published content can sit next to an incomplete checkpoint only after
        # an --overwrite run stopped; resume then continues that checkpoint.
        self.seed_published_content()
        self.run_expecting_mismatch(
            proofreader([MATCH, SUBSTITUTE, MATCH]), overwrite=True
        )

        # Chapter 2 now succeeds (new success), chapter 3 is mismatched.
        second = proofreader([MATCH, SUBSTITUTE])
        error = self.run_expecting_mismatch(second, resume=True)
        self.assert_stopped_run(
            error,
            chapters=["succeeded", "succeeded", "failed"],
            requests=2,
            reader=second,
        )
        self.assert_published_content_untouched()

    def test_resume_that_meets_the_same_mismatch_makes_one_request(self):
        self.run_expecting_mismatch(proofreader([MATCH, SUBSTITUTE, MATCH]))
        second = proofreader([SUBSTITUTE, MATCH])
        error = self.run_expecting_mismatch(second, resume=True)
        self.assert_stopped_run(
            error,
            chapters=["succeeded", "failed", "pending"],
            requests=1,
            reader=second,
        )

    def test_permanent_substitution_recovers_with_a_new_profile_and_overwrite(self):
        self.run_expecting_mismatch(proofreader([MATCH, SUBSTITUTE, MATCH]))
        new_settings = proofreading_settings(
            model=SUBSTITUTE, min_request_interval_seconds=0
        )
        new_job = replace(self.job, proofreading_settings=new_settings)

        # --resume refuses a checkpoint created with a different model.
        refused = proofreader([MATCH], model=SUBSTITUTE)
        with self.assertRaises(GurubodhError):
            self.run_job_for(new_job, refused, resume=True)
        self.assertEqual(requests_made(refused), 0)

        # --overwrite with the new profile redoes every chapter and publishes.
        recovered = proofreader([MATCH, MATCH, MATCH], model=SUBSTITUTE)
        result = self.run_job_for(new_job, recovered, overwrite=True)
        self.assertEqual(result["status"], "succeeded")
        self.assertEqual(requests_made(recovered), 3)
        self.assertEqual(recovered.client.models.calls, [SUBSTITUTE] * 3)
        self.assertEqual(
            self.chapter_states(), ["succeeded", "succeeded", "succeeded"]
        )
        self.assertTrue(
            (self.subject / "chapters" / "chapter_content_manifest.json").is_file()
        )

    def test_overwrite_keeps_new_successes_and_previous_published_content(self):
        self.seed_published_content()
        reader = proofreader([MATCH, MATCH, SUBSTITUTE])
        error = self.run_expecting_mismatch(reader, overwrite=True)
        self.assert_stopped_run(
            error,
            chapters=["succeeded", "succeeded", "failed"],
            requests=3,
            reader=reader,
        )
        self.assert_published_content_untouched()

    def test_overwrite_after_a_completed_run_archives_it_and_keeps_its_content(self):
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            first = run_resumable_prep_job(
                self.job,
                "python3 -m gurubodh prep-subject",
                False,
                False,
                prepare_unicode,
                proofreader=proofreader([MATCH, MATCH, MATCH]),
            )
        self.assertEqual(first["status"], "succeeded")
        published = {
            path: path.read_bytes()
            for path in (self.subject / "chapters").rglob("*")
            if path.is_file()
        }
        self.assertTrue(published)

        reader = proofreader([MATCH, SUBSTITUTE, MATCH])
        error = self.run_expecting_mismatch(reader, overwrite=True)
        self.assertEqual(error.code, "model_mismatch")
        # A previous completed run's published files are neither replaced nor
        # invalidated by a stopped overwrite run.
        self.assertEqual(requests_made(reader), 2)
        self.assertEqual(self.chapter_states(), ["succeeded", "failed", "pending"])
        for path, content in published.items():
            self.assertEqual(path.read_bytes(), content)
        self.assertEqual(self.latest_report()["failure"]["code"], "model_mismatch")


class LabProofreadModelMismatchTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        write_catalog(self.root)
        self.enterContext(synthetic_source_fonts())
        self.context = ProjectContext(
            root=self.root,
            legacy_converter=Path(__file__).parents[1]
            / "scripts"
            / "legacy_font_convert.js",
        )
        source = self.root / "source.docx"
        document = Document()
        document.styles["Normal"].font.name = "Mangal"
        document.add_paragraph("यह वाक्य है।")
        document.save(source)
        self.source = source

    def run_lab(self, reader):
        output, errors = StringIO(), StringIO()
        with redirect_stdout(output), redirect_stderr(errors):
            try:
                run_lab_proofread(
                    self.context,
                    self.source,
                    "hi-IN",
                    self.root / "lab",
                    proofreader=reader,
                )
            except ProofreadingError as exc:
                return exc
        self.fail("lab proofread must not succeed on a model mismatch")

    def test_mismatch_stops_after_one_request_and_is_not_reported_as_success(self):
        reader = proofreader([SUBSTITUTE, MATCH])
        error = self.run_lab(reader)
        self.assertEqual(error.code, "model_mismatch")
        self.assertEqual(requests_made(reader), 1)
        self.assertIn(REQUESTED, str(error))
        self.assertIn(SUBSTITUTE, str(error))
        reports = [
            json.loads(path.read_text(encoding="utf-8"))
            for path in (self.root / "lab").rglob("*.json")
            if '"model_mismatch"' in path.read_text(encoding="utf-8")
        ]
        self.assertTrue(reports, "the failed run must record the model_mismatch failure")

    def test_response_without_a_model_name_is_a_mismatch_in_lab_too(self):
        reader = proofreader([NO_NAME])
        error = self.run_lab(reader)
        self.assertEqual(error.code, "model_mismatch")
        self.assertIn("no model name", str(error))


if __name__ == "__main__":
    unittest.main()
