"""Source-only M32-059 fixture four time kinds; no writer admission."""
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "docs/qualification/M3_2_M32_059_FOUR_TIME_KINDS_FIXTURE_CANDIDATE_20261211.md"
MATRIX = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"

def qualification_059(checklist, matrix=None):
    def need(condition, reason):
        if not condition:
            raise ValueError("STOP M32-059 closure " + reason)
    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(r for r in matrix["rows"] if r["id"] == "M32-059")
    record = row.get("m32_059_time_qualification")
    checked = "- [x] **M32-059**" in checklist
    opened = "- [ ] **M32-059**" in checklist
    need(checked != opened, "checkbox")
    if opened:
        need(row["status"] == "OPEN_NOT_ACCEPTED" and row["evidence"] == "NONE_ACCEPTED" and record is None, "premature proof")
        return None
    expected = json.loads("{\"scope\":\"M32-059_FOUR_TIME_KINDS_FIXTURE_SCOPED\",\"date\":\"2026-12-10\",\"report_blob\":\"51fa120829c77b5ba2f0ad7cc731f148ed47b0b4\",\"postmain_sha\":\"1364531c793fcf9d0061308f37119405018e878a\",\"postmain_run\":48670685670,\"postmain_job\":149595594602,\"step\":55,\"named_cases\":3,\"vitest_step\":36,\"vitest_named_cases\":1,\"source_fixture_only\":true,\"four_time_kinds\":true,\"raw_text_fields\":true,\"open_approximate_window_only\":true,\"no_automatic_conversion_or_order\":true,\"two_bound_ui_roundtrip_proven\":false,\"native_writer_proven\":false,\"journal_comment\":7609792360,\"runtime_admission\":false,\"operator_acceptance\":false,\"candidate_ci_and_postmain_required\":true}")
    need(row["status"] == "CLOSED_SCOPED" and record == expected, "exact observed evidence")
    raw = REPORT.read_text(encoding="utf-8").encode("utf-8")
    need(hashlib.sha1(("blob %d\0" % len(raw)).encode() + raw).hexdigest() == record["report_blob"], "report blob")
    tokens = (record["scope"], record["postmain_sha"], f"#{record['postmain_run']}", record["report_blob"], f"#{record['journal_comment']}", "OPEN_APPROXIMATE_WINDOW_ONLY", "STEP=55 SUCCESS", "3 named Rust cases ok", "STEP=36 SUCCESS", "1 named Vitest case PASS")
    entry = re.search(r"(?ms)^- \[x\] \*\*M32-059\*\*.*?(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    need(entry is not None and all(t in entry.group(0) for t in tokens) and all(t in row["evidence"] for t in tokens), "cross-file proof")
    p, s = row["proof_audit"], row["workflow_step_audit"]
    need(p["workflow_head_sha"] == record["postmain_sha"] and p["workflow_run_id"] == record["postmain_run"] and p["workflow_event"] == "push" and p["workflow_result"] == "COMPLETED_SUCCESS_WORKFLOW_ONLY" and p["individual_test_step_result"] is None and p["operator_runtime_acceptance"] is False and s["job_id"] == record["postmain_job"] and s["step_number"] == record["step"] and s["step_conclusion"] == "SUCCESS_OBSERVED_IN_TERMINAL_JOB" and s["Windows_operator_workflow_admission"] is False, "CI provenance")
    return record
