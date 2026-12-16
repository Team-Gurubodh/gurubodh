"""Small application orchestrator for resumable ``prep-subject`` jobs.

The public imports in this module are retained for pipeline compatibility.  The
checkpoint domain, stores, coordination, publication, and canonical release
gate live in independently testable modules.
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any, Callable

from gurubodh.audit import bounded_failure, warn_audit_failure
from gurubodh.canonical_release import (
    CHECKPOINT_CONTRACT_VERSION,
    CHECKPOINT_SCHEMA_VERSION,
    JOB_STATE_RELATIVE_PATH,
    RUN_STATE_RELATIVE_DIR,
    validate_canonical_release_gate,
)
from gurubodh.contracts import ChapterStatus, PrepSubjectJob, Proofreader
from gurubodh.constants import PIPELINE_UNICODE_DOCX_INGEST
from gurubodh.errors import ProcessingError
from gurubodh.legacy.font_detection import (
    validate_supported_source_fonts,
    validate_unicode_source_fonts,
)
from gurubodh.paths import ensure_job_dirs
from gurubodh.pipelines.common import validate_and_split
from gurubodh.presentation import CommandPresentation, present_prep_summary
from gurubodh.prep_checkpoint import (
    PrepCheckpointManager,
    compatibility_record_from_inputs as _compatibility_record_from_inputs,
    safe_config_inputs as _base_safe_config_inputs,
    sha256_file,
)
from gurubodh.prep_checkpoint_store import WORK_RELATIVE_DIR
from gurubodh.prep_subject_audit import (
    PREP_REPORT_RELATIVE_DIR,
    PrepSubjectAuditWriter,
    write_preflight_failure,
)
from gurubodh.proofreading.artifacts import write_canonical_chapter_artifacts
from gurubodh.proofreading.errors import ProofreadingError
from gurubodh.proofreading.gemini import GeminiProofreader
from gurubodh.storage import destination_object_key, subject_artifact_prefix


INFRASTRUCTURE_FAILURE_CIRCUIT_BREAKER = 2


def _safe_config_inputs(config: PrepSubjectJob) -> dict[str, Any]:
    """Compatibility wrapper around the checkpoint-domain fingerprint input."""
    inputs = _base_safe_config_inputs(config)
    # Keep this public compatibility seam patchable by older focused tests.
    inputs["checkpoint_contract_version"] = CHECKPOINT_CONTRACT_VERSION
    return inputs


def compatibility_record(
    config: PrepSubjectJob, source_sha256: str
) -> dict[str, Any]:
    return _compatibility_record_from_inputs(
        _safe_config_inputs(config), source_sha256
    )


def _is_global_proofreading_failure(exc: ProofreadingError) -> bool:
    return exc.code in {
        "missing_credentials",
        "missing_dependency",
        "model_mismatch",
    }


def _write_prep_audit(
    manager: PrepCheckpointManager,
    project_root: Path,
    entry_point: str,
    status: str,
    reused: list[str],
    attempted: list[str],
    *,
    failure_error: BaseException | None = None,
    failure_stage: str | None = None,
):
    """Write and optionally upload one prep audit at the application boundary."""
    try:
        manager.release_lease_for_audit()
        writer = PrepSubjectAuditWriter(
            project_root,
            manager.config,
            entry_point,
            manager.overwrite,
            manager.state.to_payload(),
            manager.subject_dir,
        )
        failure = (
            bounded_failure(failure_error, failure_stage or "unknown")
            if failure_error is not None
            else None
        )
        result = writer.write(
            status,
            failure,
            reused,
            attempted,
            manager.report_metrics(),
            CHECKPOINT_CONTRACT_VERSION,
        )
        manager.state["run_reports"].append(result.references)
        if manager.is_r2:
            for kind in ("json", "markdown"):
                path = result.paths[kind]
                manager.upload_audit_file(
                    path,
                    destination_object_key(
                        manager.config, PREP_REPORT_RELATIVE_DIR / path.name
                    ),
                )
        else:
            manager.persist()
        return result
    except BaseException as audit_error:
        if failure_error is None:
            raise
        warn_audit_failure("prep-subject", audit_error, failure_error)
        return None


def run_resumable_prep_job(
    config: PrepSubjectJob,
    entry_point: str,
    overwrite: bool,
    resume: bool,
    prepare_source_docx: Callable[
        [Path, Path, Callable[..., None]], dict[str, Any]
    ],
    r2_client=None,
    context=None,
    *,
    proofreader: Proofreader | None = None,
    progress: Callable[[str], None] = print,
    clock: Callable[[], float] | None = None,
    sleeper: Callable[[float], None] | None = None,
    presentation: CommandPresentation | None = None,
) -> dict[str, Any]:
    """Orchestrate preparation over narrow checkpoint and provider interfaces."""
    presenter = presentation or CommandPresentation("prep-subject", progress)
    manager = PrepCheckpointManager(
        config,
        resume,
        overwrite,
        r2_client=r2_client,
        clock=clock or time.time,
        sleeper=sleeper or time.sleep,
        progress=lambda message: presenter.stage("operation", message),
    )
    project_root = Path(getattr(context, "root", Path.cwd()))
    reused: list[str] = []
    attempted: list[str] = []
    failure_audited = False
    summary_reported = False
    current_stage = "preflight"

    def report_summary(
        outcome: str,
        audit_result=None,
        *,
        failure_stage: str | None = None,
    ) -> None:
        nonlocal summary_reported
        artifact_root = None
        if manager.state is not None:
            publication = manager.state.get("publication") or {}
            if publication.get("state") == "succeeded":
                artifact_root = (
                    (
                        f"r2://{manager.destination['bucket']}/"
                        f"{subject_artifact_prefix(manager.destination)}"
                    )
                    if manager.is_r2
                    else str(manager.subject_dir)
                )
        present_prep_summary(
            presenter,
            outcome=outcome,
            state=manager.state,
            metrics=manager.report_metrics(),
            reused_count=len(reused),
            report_references=(
                (
                    audit_result.references
                    if manager.is_r2
                    else {
                        kind: {
                            "backend": "local",
                            "path": str(audit_result.paths[kind]),
                        }
                        for kind in ("json", "markdown")
                    }
                )
                if audit_result is not None
                else None
            ),
            artifact_root=artifact_root,
            failure_stage=failure_stage,
        )
        summary_reported = True

    try:
        progress(
            "\n".join(
                (
                    "=" * 72,
                    "IMPORTANT: prep-subject is single-writer per destination.",
                    "Run only one local or R2 writer for this subject at a time.",
                    "Concurrent runs can duplicate Gemini calls and overwrite",
                    "checkpoint/workspace artifacts.",
                    "The local advisory lock and R2 advisory lease are guardrails,",
                    "not reliable mutual exclusion.",
                    "=" * 72,
                )
            )
        )
        try:
            presenter.stage("preflight", "opening the job and validating the source")
            manager.open()
            source_path = manager.materialize_source()
            if config["pipeline"] == PIPELINE_UNICODE_DOCX_INGEST:
                validate_unicode_source_fonts(source_path)
            else:
                validate_supported_source_fonts(source_path)
            outcome = manager.begin(sha256_file(source_path))
        except BaseException as exc:
            failure_audited = True
            presenter.failure("preflight", exc)
            # The prepared job already owns a validated destination. Record this
            # invocation without editing any historical checkpoint on failure.
            try:
                result = write_preflight_failure(
                    project_root, config, entry_point, overwrite,
                    manager.subject_dir, exc,
                )
                if manager.is_r2:
                    for kind in ("json", "markdown"):
                        path = result.paths[kind]
                        manager.upload_audit_file(path, destination_object_key(
                            config, PREP_REPORT_RELATIVE_DIR / path.name,
                        ))
            except BaseException as audit_error:
                warn_audit_failure("prep-subject", audit_error, exc)
                result = None
            report_summary("failed", result, failure_stage="preflight")
            raise
        if outcome == "already_complete":
            reused = [
                chapter["chapter_number"]
                for chapter in manager.state["chapters"]
                if chapter["state"] == ChapterStatus.SUCCEEDED.value
            ]
            audit_result = _write_prep_audit(
                manager,
                project_root,
                entry_point,
                "succeeded",
                reused,
                attempted,
            )
            report_summary("succeeded", audit_result)
            return {
                "status": "succeeded",
                "already_complete": True,
                "counts": manager.state["counts"],
                "metrics": manager.report_metrics(),
            }

        paths = manager.paths
        ensure_job_dirs(paths)
        if not manager.state.get("chapters"):
            try:
                current_stage = "preparation"
                presenter.stage(
                    "preparation",
                    "building chapter source snapshots from the configured DOCX",
                )
                transient_dir = manager.workspace_dir / ".transient"
                transient_dir.mkdir(parents=True, exist_ok=True)

                def preparation_progress(message: str) -> None:
                    presenter.stage("preparation", message)
                    manager.heartbeat()

                preparation = prepare_source_docx(
                    source_path,
                    transient_dir / "prepared-source.docx",
                    lambda *_: manager.heartbeat(),
                )
                split_outputs = validate_and_split(
                    config,
                    preparation,
                    paths,
                    progress=preparation_progress,
                )
                manager.set_chapter_plan(
                    sorted(
                        paths["unmodified_source_text"].glob(
                            "*_unmodified_source.txt"
                        )
                    ),
                    {
                        "total_nodes": preparation.get("total_nodes", 0),
                        "total_chars": preparation.get("total_chars", 0),
                        "converter_counts": preparation.get(
                            "converter_counts", {}
                        ),
                        "chapters_detected": len(split_outputs),
                    },
                )
                manager.discard_transient_preparation()
            except BaseException as exc:
                manager.mark_global_failure(exc)
                failure_audited = True
                presenter.failure("preparation", exc)
                audit_result = _write_prep_audit(
                    manager,
                    project_root,
                    entry_point,
                    "failed",
                    reused,
                    attempted,
                    failure_error=exc,
                    failure_stage="preparation",
                )
                report_summary(
                    "failed", audit_result, failure_stage="preparation"
                )
                raise

        manager.discard_transient_preparation()
        reused = manager.reconcile_successes()
        consecutive_infrastructure_failures = 0
        current_stage = "proofreading"
        chapter_proofreader = proofreader or GeminiProofreader(
            config.proofreading_settings, locale=config.locale
        )
        chapters = manager.state["chapters"]
        for position, chapter in enumerate(chapters, start=1):
            if chapter["state"] == ChapterStatus.SUCCEEDED.value:
                continue
            manager.wait_for_proofreading_cooldown()
            manager.heartbeat()
            source_snapshot = manager.chapter_source_path(chapter)
            number = int(chapter["chapter_number"])
            attempted.append(chapter["chapter_number"])
            try:
                chapter_result = write_canonical_chapter_artifacts(
                    config,
                    paths,
                    number,
                    source_snapshot,
                    proofreader=chapter_proofreader,
                    converter_counts=manager.state.get("preparation", {}).get(
                        "converter_counts", {}
                    ),
                    entry_point=entry_point,
                    progress=lambda message, n=chapter["chapter_number"], p=position: presenter.chapter(
                        n, message, position=p, total=len(chapters)
                    ),
                )
                manager.mark_chapter_success(chapter, chapter_result)
                consecutive_infrastructure_failures = 0
            except ProofreadingError as exc:
                manager.mark_chapter_failure(chapter, exc)
                presenter.failure(
                    "proofreading",
                    exc,
                    chapter=chapter["chapter_number"],
                    position=position,
                    total=len(chapters),
                )
                if _is_global_proofreading_failure(exc):
                    manager.mark_global_failure(exc)
                    failure_audited = True
                    audit_result = _write_prep_audit(
                        manager,
                        project_root,
                        entry_point,
                        "failed",
                        reused,
                        attempted,
                        failure_error=exc,
                        failure_stage="proofreading",
                    )
                    report_summary(
                        "failed", audit_result, failure_stage="proofreading"
                    )
                    raise
                if exc.code == "service_unavailable":
                    manager.impose_service_unavailable_cooldown(
                        config.proofreading_settings.unavailable_cooldown_seconds
                    )
                if exc.code in {
                    "api_error",
                    "rate_limited",
                    "request_timeout",
                    "service_unavailable",
                }:
                    consecutive_infrastructure_failures += 1
                    if (
                        consecutive_infrastructure_failures
                        >= INFRASTRUCTURE_FAILURE_CIRCUIT_BREAKER
                    ):
                        presenter.stage(
                            "proofreading",
                            "infrastructure failure circuit breaker opened; "
                            "remaining chapters remain pending",
                        )
                        break

        if any(
            chapter["state"] != ChapterStatus.SUCCEEDED.value
            for chapter in manager.state["chapters"]
        ):
            manager.mark_incomplete()
            incomplete_error = ProcessingError(
                "prep-subject is incomplete; successful chapter checkpoints "
                "were retained. Re-run with --resume to retry failed or pending "
                "chapters."
            )
            failure_audited = True
            audit_result = _write_prep_audit(
                manager,
                project_root,
                entry_point,
                "incomplete",
                reused,
                attempted,
                failure_error=incomplete_error,
                failure_stage="proofreading",
            )
            report_summary(
                "incomplete", audit_result, failure_stage="proofreading"
            )
            raise incomplete_error

        current_stage = "publication"
        presenter.stage("publication", "publishing validated canonical artifacts")
        manager.prepare_for_publication()
        try:
            manager.publish()
        except BaseException as exc:
            manager.mark_publication_failure(exc)
            failure_audited = True
            presenter.failure("publication", exc)
            audit_result = _write_prep_audit(
                manager,
                project_root,
                entry_point,
                "failed",
                reused,
                attempted,
                failure_error=exc,
                failure_stage="publication",
            )
            report_summary(
                "failed", audit_result, failure_stage="publication"
            )
            raise
        current_stage = "reporting"
        presenter.stage("reporting", "writing final audit reports")
        audit_result = _write_prep_audit(
            manager,
            project_root,
            entry_point,
            "succeeded",
            reused,
            attempted,
        )
        report_summary("succeeded", audit_result)
        return {
            "status": "succeeded",
            "already_complete": False,
            "counts": manager.state["counts"],
            "metrics": manager.report_metrics(),
        }
    except BaseException as exc:
        if not failure_audited and manager.state is not None:
            audit_result = _write_prep_audit(
                manager, project_root, entry_point, "failed", reused, attempted,
                failure_error=exc, failure_stage="execution",
            )
        else:
            audit_result = None
        if not summary_reported:
            presenter.failure(current_stage, exc)
            report_summary("failed", audit_result, failure_stage=current_stage)
        raise
    finally:
        manager.close()
