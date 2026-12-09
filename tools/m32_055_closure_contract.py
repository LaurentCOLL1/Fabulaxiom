"""Source-only M32-055 fixture anchor supersession; no writer admission."""
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "docs/qualification/M3_2_M32_055_ANCHOR_SUPERSESSION_FIXTURE_CANDIDATE_20261208.md"
MATRIX = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"

def qualification_055(checklist, matrix=None):
    def need(condition, reason):
        if not condition:
            raise ValueError("STOP M32-055 closure " + reason)
    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(r for r in matrix["rows"] if r["id"] == "M32-055")
    record = row.get("m32_055_anchor_qualification")
    checked = "- [x] **M32-055**" in checklist
    opened = "- [ ] **M32-055**" in checklist
    need(checked != opened, "checkbox")
    if opened:
        need(row["status"] == "OPEN_NOT_ACCEPTED" and row["evidence"] == "NONE_ACCEPTED" and record is None, "premature proof")
        return None
    expected = json.loads("{\"scope\":\"M32-055_ATOMIC_ANCHOR_SUPERSESSION_FIXTURE_SCOPED\",\"date\":\"2026-12-08\",\"report_blob\":\"12e9e0e7d32b28cc9d2c9730c0b9fde70b28c0d3\",\"postmain_sha\":\"a833e2743d94cbce9e00b68b83dc1fc4440c7745\",\"postmain_run\":48119051499,\"postmain_job\":147664336829,\"step\":55,\"named_cases\":6,\"source_fixture_only\":true,\"human_reason_source_constraint\":true,\"anchor_history_preserved\":true,\"ui_integration_proven\":false,\"persistence_restart_proven\":false,\"native_writer_proven\":false,\"journal_comment\":7528909711,\"runtime_admission\":false,\"operator_acceptance\":false,\"candidate_ci_and_postmain_required\":true}")
    need(row["status"] == "CLOSED_SCOPED" and record == expected, "exact observed evidence")
    raw = REPORT.read_text(encoding="utf-8").encode("utf-8")
    need(hashlib.sha1(("blob %d\0" % len(raw)).encode() + raw).hexdigest() == record["report_blob"], "report blob")
    tokens = (record["scope"], record["postmain_sha"], f"#{record['postmain_run']}", record["report_blob"], f"#{record['journal_comment']}", "HUMAN_REASON_SOURCE_CONSTRAINT")
    entry = re.search(r"(?ms)^- \[x\] \*\*M32-055\*\*.*?(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    need(entry is not None and all(t in entry.group(0) for t in tokens) and all(t in row["evidence"] for t in tokens), "cross-file proof")
    p, s = row["proof_audit"], row["workflow_step_audit"]
    need(p["workflow_head_sha"] == record["postmain_sha"] and p["workflow_run_id"] == record["postmain_run"] and p["workflow_event"] == "push" and p["workflow_result"] == "COMPLETED_SUCCESS_WORKFLOW_ONLY" and p["individual_test_step_result"] is None and p["operator_runtime_acceptance"] is False and s["job_id"] == record["postmain_job"] and s["step_number"] == record["step"] and s["step_conclusion"] == "SUCCESS_OBSERVED_IN_TERMINAL_JOB" and s["Windows_operator_workflow_admission"] is False, "CI provenance")
    return record
