"""Source-only M32-080 fixture deterministic graph refusal; no writer admission."""
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "docs/qualification/M3_2_M32_080_DETERMINISTIC_GRAPH_REFUSAL_FIXTURE_CANDIDATE_20261210.md"
MATRIX = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"

def qualification_080(checklist, matrix=None):
    def need(condition, reason):
        if not condition:
            raise ValueError("STOP M32-080 closure " + reason)
    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(r for r in matrix["rows"] if r["id"] == "M32-080")
    record = row.get("m32_080_graph_qualification")
    checked = "- [x] **M32-080**" in checklist
    opened = "- [ ] **M32-080**" in checklist
    need(checked != opened, "checkbox")
    if opened:
        need(row["status"] == "OPEN_NOT_ACCEPTED" and row["evidence"] == "NONE_ACCEPTED" and record is None, "premature proof")
        return None
    expected = json.loads("{\"scope\":\"M32-080_DETERMINISTIC_GRAPH_REFUSAL_FIXTURE_SCOPED\",\"date\":\"2026-12-10\",\"report_blob\":\"cd21910fb478df7984f6ba8d88ff11a43436bfb8\",\"postmain_sha\":\"aac28e38cfef709e5b3b74c7d0b145df53597904\",\"postmain_run\":48471695702,\"postmain_job\":148897245790,\"step\":55,\"named_cases\":5,\"vitest_step\":36,\"vitest_named_cases\":5,\"source_fixture_only\":true,\"cycle_duplicate_self_refusal\":true,\"rollback_preserved\":true,\"bounded_synthetic_witness_only\":true,\"impossible_time_bounds_proven\":false,\"full_conflict_display_proven\":false,\"native_writer_proven\":false,\"journal_comment\":7588523843,\"runtime_admission\":false,\"operator_acceptance\":false,\"candidate_ci_and_postmain_required\":true}")
    need(row["status"] == "CLOSED_SCOPED" and record == expected, "exact observed evidence")
    raw = REPORT.read_text(encoding="utf-8").encode("utf-8")
    need(hashlib.sha1(("blob %d\0" % len(raw)).encode() + raw).hexdigest() == record["report_blob"], "report blob")
    tokens = (record["scope"], record["postmain_sha"], f"#{record['postmain_run']}", record["report_blob"], f"#{record['journal_comment']}", "BOUNDED_SYNTHETIC_WITNESS_ONLY", "STEP=36 SUCCESS", "5 named Vitest cases PASS")
    entry = re.search(r"(?ms)^- \[x\] \*\*M32-080\*\*.*?(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    need(entry is not None and all(t in entry.group(0) for t in tokens) and all(t in row["evidence"] for t in tokens), "cross-file proof")
    p, s = row["proof_audit"], row["workflow_step_audit"]
    need(p["workflow_head_sha"] == record["postmain_sha"] and p["workflow_run_id"] == record["postmain_run"] and p["workflow_event"] == "push" and p["workflow_result"] == "COMPLETED_SUCCESS_WORKFLOW_ONLY" and p["individual_test_step_result"] is None and p["operator_runtime_acceptance"] is False and s["job_id"] == record["postmain_job"] and s["step_number"] == record["step"] and s["step_conclusion"] == "SUCCESS_OBSERVED_IN_TERMINAL_JOB" and s["Windows_operator_workflow_admission"] is False, "CI provenance")
    return record
