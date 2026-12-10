"""Source-only M32-081 fixture history/correction; no writer admission."""
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "docs/qualification/M3_2_M32_081_HISTORY_CORRECTION_FIXTURE_CANDIDATE_20261210.md"
MATRIX = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"

def qualification_081(checklist, matrix=None):
    def need(condition, reason):
        if not condition:
            raise ValueError("STOP M32-081 closure " + reason)
    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(r for r in matrix["rows"] if r["id"] == "M32-081")
    record = row.get("m32_081_history_qualification")
    checked = "- [x] **M32-081**" in checklist
    opened = "- [ ] **M32-081**" in checklist
    need(checked != opened, "checkbox")
    if opened:
        need(row["status"] == "OPEN_NOT_ACCEPTED" and row["evidence"] == "NONE_ACCEPTED" and record is None, "premature proof")
        return None
    expected = json.loads("{\"scope\":\"M32-081_HISTORY_CORRECTION_FIXTURE_SCOPED\",\"date\":\"2026-12-10\",\"report_blob\":\"c3b42c4ed9af2d55d4b947bc447e3b008b1c1246\",\"postmain_sha\":\"1046a77907dfc38895dbb83b8aa5cb6ddafe192c\",\"postmain_run\":48630703795,\"postmain_job\":149453546853,\"step\":55,\"named_cases\":7,\"source_fixture_only\":true,\"revocation_history_retained\":true,\"atomic_correction_preserves_scene_head\":true,\"rollback_preserved\":true,\"separate_facts_fixture_only\":true,\"integrated_chronology_history_proven\":false,\"native_writer_proven\":false,\"journal_comment\":7601075706,\"runtime_admission\":false,\"operator_acceptance\":false,\"candidate_ci_and_postmain_required\":true}")
    need(row["status"] == "CLOSED_SCOPED" and record == expected, "exact observed evidence")
    raw = REPORT.read_text(encoding="utf-8").encode("utf-8")
    need(hashlib.sha1(("blob %d\0" % len(raw)).encode() + raw).hexdigest() == record["report_blob"], "report blob")
    tokens = (record["scope"], record["postmain_sha"], f"#{record['postmain_run']}", record["report_blob"], f"#{record['journal_comment']}", "SEPARATE_FACTS_FIXTURE_ONLY", "STEP=55 SUCCESS", "7 named Rust cases ok")
    entry = re.search(r"(?ms)^- \[x\] \*\*M32-081\*\*.*?(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    need(entry is not None and all(t in entry.group(0) for t in tokens) and all(t in row["evidence"] for t in tokens), "cross-file proof")
    p, s = row["proof_audit"], row["workflow_step_audit"]
    need(p["workflow_head_sha"] == record["postmain_sha"] and p["workflow_run_id"] == record["postmain_run"] and p["workflow_event"] == "push" and p["workflow_result"] == "COMPLETED_SUCCESS_WORKFLOW_ONLY" and p["individual_test_step_result"] is None and p["operator_runtime_acceptance"] is False and s["job_id"] == record["postmain_job"] and s["step_number"] == record["step"] and s["step_conclusion"] == "SUCCESS_OBSERVED_IN_TERMINAL_JOB" and s["Windows_operator_workflow_admission"] is False, "CI provenance")
    return record
