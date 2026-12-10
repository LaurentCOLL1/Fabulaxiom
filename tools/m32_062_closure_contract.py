"""Source-only M32-062 fixture multi-novel Universe isolation; no writer admission."""
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "docs/qualification/M3_2_M32_062_MULTI_NOVEL_UNIVERSE_FIXTURE_CANDIDATE_20261210.md"
MATRIX = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"

def qualification_062(checklist, matrix=None):
    def need(condition, reason):
        if not condition:
            raise ValueError("STOP M32-062 closure " + reason)
    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(r for r in matrix["rows"] if r["id"] == "M32-062")
    record = row.get("m32_062_universe_qualification")
    checked = "- [x] **M32-062**" in checklist
    opened = "- [ ] **M32-062**" in checklist
    need(checked != opened, "checkbox")
    if opened:
        need(row["status"] == "OPEN_NOT_ACCEPTED" and row["evidence"] == "NONE_ACCEPTED" and record is None, "premature proof")
        return None
    expected = json.loads("{\"scope\":\"M32-062_MULTI_NOVEL_UNIVERSE_FIXTURE_SCOPED\",\"date\":\"2026-12-10\",\"report_blob\":\"e1ab77c185ddbe84aed91a43bab93892e9bd08c5\",\"postmain_sha\":\"2b1d8ca6336350a19850d4823597683b69c3e5da\",\"postmain_run\":48400769299,\"postmain_job\":148649535687,\"step\":55,\"named_cases\":5,\"vitest_step\":36,\"vitest_named_cases\":3,\"source_fixture_only\":true,\"cross_novel_same_universe\":true,\"cross_universe_refusal_rollback\":true,\"homonymous_names_distinct\":true,\"synthetic_repeated_ids_only\":true,\"sqlite_repeated_ids_proven\":false,\"ui_integration_proven\":false,\"persistence_restart_proven\":false,\"native_writer_proven\":false,\"journal_comment\":7571602271,\"runtime_admission\":false,\"operator_acceptance\":false,\"candidate_ci_and_postmain_required\":true}")
    need(row["status"] == "CLOSED_SCOPED" and record == expected, "exact observed evidence")
    raw = REPORT.read_text(encoding="utf-8").encode("utf-8")
    need(hashlib.sha1(("blob %d\0" % len(raw)).encode() + raw).hexdigest() == record["report_blob"], "report blob")
    tokens = (record["scope"], record["postmain_sha"], f"#{record['postmain_run']}", record["report_blob"], f"#{record['journal_comment']}", "SYNTHETIC_REPEATED_IDS_ONLY", "STEP=36 SUCCESS", "3 named Vitest cases PASS")
    entry = re.search(r"(?ms)^- \[x\] \*\*M32-062\*\*.*?(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    need(entry is not None and all(t in entry.group(0) for t in tokens) and all(t in row["evidence"] for t in tokens), "cross-file proof")
    p, s = row["proof_audit"], row["workflow_step_audit"]
    need(p["workflow_head_sha"] == record["postmain_sha"] and p["workflow_run_id"] == record["postmain_run"] and p["workflow_event"] == "push" and p["workflow_result"] == "COMPLETED_SUCCESS_WORKFLOW_ONLY" and p["individual_test_step_result"] is None and p["operator_runtime_acceptance"] is False and s["job_id"] == record["postmain_job"] and s["step_number"] == record["step"] and s["step_conclusion"] == "SUCCESS_OBSERVED_IN_TERMINAL_JOB" and s["Windows_operator_workflow_admission"] is False, "CI provenance")
    return record
