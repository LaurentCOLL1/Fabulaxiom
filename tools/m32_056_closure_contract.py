"""Source-only M32-056 fixture explicit precedence; no writer admission."""
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "docs/qualification/M3_2_M32_056_EXPLICIT_PRECEDENCE_FIXTURE_CANDIDATE_20261209.md"
MATRIX = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"

def qualification_056(checklist, matrix=None):
    def need(condition, reason):
        if not condition:
            raise ValueError("STOP M32-056 closure " + reason)
    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(r for r in matrix["rows"] if r["id"] == "M32-056")
    record = row.get("m32_056_precedence_qualification")
    checked = "- [x] **M32-056**" in checklist
    opened = "- [ ] **M32-056**" in checklist
    need(checked != opened, "checkbox")
    if opened:
        need(row["status"] == "OPEN_NOT_ACCEPTED" and row["evidence"] == "NONE_ACCEPTED" and record is None, "premature proof")
        return None
    expected = json.loads("{\"scope\":\"M32-056_EXPLICIT_PRECEDENCE_FIXTURE_SCOPED\",\"date\":\"2026-12-09\",\"report_blob\":\"161c9bbdfd889ffdae9cc5e22dd22fe91795390f\",\"postmain_sha\":\"e3534040b6a2bd6018ef9bd288d2ed20f0e9f0c9\",\"postmain_run\":48335847699,\"postmain_job\":148416555430,\"step\":55,\"named_cases\":7,\"source_fixture_only\":true,\"explicit_oriented_edges\":true,\"same_universe_scope\":true,\"sql_domain_error_classes_only\":true,\"no_invented_total_order\":true,\"ui_integration_proven\":false,\"runtime_request_bounds_proven\":false,\"persistence_restart_proven\":false,\"native_writer_proven\":false,\"journal_comment\":7557454936,\"runtime_admission\":false,\"operator_acceptance\":false,\"candidate_ci_and_postmain_required\":true}")
    need(row["status"] == "CLOSED_SCOPED" and record == expected, "exact observed evidence")
    raw = REPORT.read_text(encoding="utf-8").encode("utf-8")
    need(hashlib.sha1(("blob %d\0" % len(raw)).encode() + raw).hexdigest() == record["report_blob"], "report blob")
    tokens = (record["scope"], record["postmain_sha"], f"#{record['postmain_run']}", record["report_blob"], f"#{record['journal_comment']}", "SQL_DOMAIN_ERROR_CLASSES_ONLY")
    entry = re.search(r"(?ms)^- \[x\] \*\*M32-056\*\*.*?(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    need(entry is not None and all(t in entry.group(0) for t in tokens) and all(t in row["evidence"] for t in tokens), "cross-file proof")
    p, s = row["proof_audit"], row["workflow_step_audit"]
    need(p["workflow_head_sha"] == record["postmain_sha"] and p["workflow_run_id"] == record["postmain_run"] and p["workflow_event"] == "push" and p["workflow_result"] == "COMPLETED_SUCCESS_WORKFLOW_ONLY" and p["individual_test_step_result"] is None and p["operator_runtime_acceptance"] is False and s["job_id"] == record["postmain_job"] and s["step_number"] == record["step"] and s["step_conclusion"] == "SUCCESS_OBSERVED_IN_TERMINAL_JOB" and s["Windows_operator_workflow_admission"] is False, "CI provenance")
    return record
