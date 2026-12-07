"""Source-only M32-066 documentary definition; no operator or runtime admission."""
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "docs/qualification/M3_2_M32_066_NEW_ONLY_JOURNEY_CANDIDATE_20261207.md"
MATRIX = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"

def qualification_066(checklist, matrix=None):
    def need(condition, reason):
        if not condition:
            raise ValueError("STOP M32-066 closure " + reason)
    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(r for r in matrix["rows"] if r["id"] == "M32-066")
    record = row.get("m32_066_definition_qualification")
    checked = "- [x] **M32-066**" in checklist
    opened = "- [ ] **M32-066**" in checklist
    need(checked != opened, "checkbox")
    if opened:
        need(row["status"] == "OPEN_NOT_ACCEPTED" and row["evidence"] == "NONE_ACCEPTED" and record is None, "premature proof")
        return None
    expected = json.loads("{\"scope\":\"M32-066_NEW_ONLY_JOURNEY_DEFINITION_SCOPED\",\"date\":\"2026-12-07\",\"report_blob\":\"f829633eb1a995511dd7d55c740b24ba73d885e1\",\"ci_head\":\"5031292e9ea9c3db13af99dd71d21272e6581b40\",\"ci_run\":47871398312,\"ci_job\":146811532480,\"ci_step\":31,\"journal_comment\":7490537053,\"definition_only\":true,\"runtime_admission\":false,\"operator_acceptance\":false,\"candidate_ci_and_postmain_required\":true}")
    need(row["status"] == "CLOSED_SCOPED" and record == expected, "exact observed evidence")
    raw = REPORT.read_text(encoding="utf-8").encode("utf-8")
    need(hashlib.sha1(("blob %d\0" % len(raw)).encode() + raw).hexdigest() == record["report_blob"], "report blob")
    tokens = (record["scope"], record["ci_head"], f"#{record['ci_run']}", record["report_blob"], f"#{record['journal_comment']}")
    entry = re.search(r"(?ms)^- \[x\] \*\*M32-066\*\*.*?(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    need(entry is not None and all(t in entry.group(0) for t in tokens) and all(t in row["evidence"] for t in tokens), "cross-file proof")
    p, s = row["proof_audit"], row["workflow_step_audit"]
    need(p["workflow_head_sha"] == record["ci_head"] and p["workflow_run_id"] == record["ci_run"] and p["workflow_result"] == "COMPLETED_SUCCESS_WORKFLOW_ONLY" and p["individual_test_step_result"] is None and p["operator_runtime_acceptance"] is False and s["job_id"] == record["ci_job"] and s["step_number"] == record["ci_step"] and s["step_conclusion"] == "SUCCESS_OBSERVED_IN_TERMINAL_JOB" and s["Windows_operator_workflow_admission"] is False, "CI provenance")
    return record
