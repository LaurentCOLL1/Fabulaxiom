"""M32-060 direct author-declared pairs on an immutable fictional snapshot."""
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "docs/qualification/M3_2_M32_060_DIRECT_CALENDAR_MAP_FIXTURE_CANDIDATE_20261212.md"
MATRIX = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"

def qualification_060(checklist, matrix=None):
    def need(condition, reason):
        if not condition:
            raise ValueError("STOP M32-060 closure " + reason)
    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(r for r in matrix["rows"] if r["id"] == "M32-060")
    record = row.get("m32_060_mapping_qualification")
    checked = "- [x] **M32-060**" in checklist
    opened = "- [ ] **M32-060**" in checklist
    need(checked != opened, "checkbox")
    if opened:
        need(row["status"] == "OPEN_NOT_ACCEPTED" and row["evidence"] == "NONE_ACCEPTED" and record is None, "premature proof")
        return None
    if not checked:
        need(False, "checkbox")
    expected = {
        "scope": "M32-060_DIRECT_CALENDAR_MAP_FIXTURE_SCOPED",
        "date": "2026-12-12",
        "workflow_date": "2026-12-12",
        "report_blob": "839aa525573a99194103c077c60c7d87ac2b8dda",
        "source_blob": "64225c7ac227c10b4ab00c4ab4488bad3a570979",
        "postmain_sha": "1fa67afcf77d520a43541e901b83f316974786bd",
        "postmain_run": 48966665451,
        "postmain_job": 150607879633,
        "step": 55,
        "named_rust_case": "m32_p2_fixture_chronology_service::tests::p2_preopened_fixture_service_preserves_historical_source_and_partial_order",
        "source_fixture_only": True,
        "direct_exact_date_pairs_only": True,
        "explicit_author_declaration": True,
        "unmapped_indeterminate": True,
        "implicit_conversion": False,
        "persistence_proven": False,
        "native_writer_proven": False,
        "journal_comment": 7650754425,
        "runtime_admission": False,
        "operator_acceptance": False,
        "candidate_ci_and_postmain_required": True
    }
    need(row["status"] == "CLOSED_SCOPED" and record == expected, "exact observed evidence")
    raw = REPORT.read_text(encoding="utf-8").encode("utf-8")
    need(hashlib.sha1(("blob %d\0" % len(raw)).encode() + raw).hexdigest() == record["report_blob"], "report blob")
    tokens = (
        record["scope"], record["postmain_sha"], f"#{record['postmain_run']}",
        f"#{record['postmain_job']}", record["report_blob"], f"#{record['journal_comment']}",
        record["source_blob"], record["named_rust_case"] + " ... ok", "STEP=55 SUCCESS",
        "UNMAPPED_INDETERMINATE", "NO_IMPLICIT_CONVERSION", "NO_RUNTIME_ADMISSION",
        "SOURCE_AND_FIXTURE_ONLY", "NEW_HEAD_CI_AND_POSTMAIN_REQUIRED",
    )
    entry = re.search(r"(?ms)^- \[x\] \*\*M32-060\*\*.*?(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    need(entry is not None and all(t in entry.group(0) for t in tokens) and all(t in row["evidence"] for t in tokens), "cross-file proof")
    p, s = row["proof_audit"], row["workflow_step_audit"]
    need(p["workflow_head_sha"] == record["postmain_sha"]
         and p["workflow_run_id"] == record["postmain_run"]
         and p["workflow_event"] == "push" and p["workflow_attempt"] == 1
         and p["execution_scope"] == "SOURCE_AND_DISPOSABLE_FIXTURE_DIRECT_EXACT_DATE_PAIRS_ONLY"
         and p["workflow_result"] == "COMPLETED_SUCCESS_WORKFLOW_ONLY"
         and p["individual_test_step_result"] is None
         and p["operator_runtime_acceptance"] is False
         and s["job_id"] == record["postmain_job"]
         and s["step_number"] == record["step"] and s["step_name"] == "Rust tests from lockfile"
         and s["step_conclusion"] == "SUCCESS_OBSERVED_IN_TERMINAL_JOB"
         and s["Windows_operator_workflow_admission"] is False, "CI provenance")
    need(p["workflow_run_date"] == record["workflow_date"]
         and p["record_review_date"] == s["step_review_date"] == record["date"]
         and row["gate"] == "RUNTIME_NOT_ADMITTED", "scope and dates")
    return record

def candidate_060(checklist, entry, matrix=None):
    """Validate retained candidate evidence without accepting the open requirement."""
    def need(condition, reason):
        if not condition:
            raise ValueError("STOP M32-060 candidate " + reason)
    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(r for r in matrix["rows"] if r["id"] == "M32-060")
    need("- [ ] **M32-060**" in checklist and "- [x] **M32-060**" not in checklist, "open checklist")
    need(row["status"] == "OPEN_NOT_ACCEPTED" and row["evidence"] == "NONE_ACCEPTED", "open matrix")
    expected = json.loads("{\"scope\":\"M32-060_DIRECT_CALENDAR_MAP_FIXTURE_SCOPED\",\"date\":\"2026-12-12\",\"workflow_date\":\"2026-12-12\",\"report_blob\":\"839aa525573a99194103c077c60c7d87ac2b8dda\",\"source_blob\":\"64225c7ac227c10b4ab00c4ab4488bad3a570979\",\"postmain_sha\":\"1fa67afcf77d520a43541e901b83f316974786bd\",\"postmain_run\":48966665451,\"postmain_job\":150607879633,\"step\":55,\"named_rust_case\":\"m32_p2_fixture_chronology_service::tests::p2_preopened_fixture_service_preserves_historical_source_and_partial_order\",\"source_fixture_only\":true,\"direct_exact_date_pairs_only\":true,\"explicit_author_declaration\":true,\"unmapped_indeterminate\":true,\"implicit_conversion\":false,\"persistence_proven\":false,\"native_writer_proven\":false,\"journal_comment\":7650754425,\"runtime_admission\":false,\"operator_acceptance\":false,\"candidate_ci_and_postmain_required\":true}")
    need(entry.get("m32_060_candidate") == expected
         and entry.get("m32_060_status") == "MERGED_PENDING_POSTMAIN"
         and entry.get("m32_060_native_writer_proven") is False
         and entry.get("requirement_acceptance") is False
         and entry.get("parent_postmain_status") == "PENDING_UNQUALIFIED"
         and entry.get("attested_postmain_sha") is None
         and entry.get("closed") == entry.get("main_closed") == entry.get("qualified_closed") == 38
         and entry.get("open") == entry.get("main_open") == entry.get("qualified_open") == 66,
         "candidate handoff or counters")
    raw = REPORT.read_text(encoding="utf-8").encode("utf-8")
    need(hashlib.sha1(("blob %d\\0" % len(raw)).encode() + raw).hexdigest() == expected["report_blob"], "report blob")
    text = raw.decode("utf-8")
    for token in (expected["scope"], expected["postmain_sha"], str(expected["postmain_run"]),
                  expected["source_blob"], expected["named_rust_case"] + " ... ok",
                  "UNMAPPED_INDETERMINATE", "NO_IMPLICIT_CONVERSION",
                  "SOURCE_AND_FIXTURE_ONLY"):
        need(token in text, "report evidence")
    return expected
