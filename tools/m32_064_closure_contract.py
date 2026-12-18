"""M32-064: exact disposable-file persistence evidence; no runtime admission."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
MATRIX = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"
OBSERVED = json.loads(r'''{"scope":"NEW_ONLY_DISPOSABLE_V7_CREATE_CORRECT_REVOKE_LIST_REOPEN_ONLY","date":"2026-12-18","postmain_sha":"12e635d39f65d3a494d00cd5f023c41bd50b1c4b","postmain_run":50320117218,"postmain_job":155220453843,"step":55,"step_name":"Rust tests from lockfile","named_case":"world_time_file_migration_tests::m32_new_only_disposable_v7_chronology_survives_reopen_without_touching_prior_v6","named_case_observation":"ok","test_blob":"da762eeb23d5b09450808fd46a8ca2b473a6ebfb","source_ci_head":"c2686930f0504b55d02e07df3fecd54fc0bf3ed3","source_ci_run":50314409718,"source_ci_job":155200645991,"journal_comment":7850445809,"new_only_disposable":true,"prior_v6_byte_identical":true,"legacy_tables":14,"runtime_admission":false,"writer_admission":false,"operator_acceptance":false}''')
EVIDENCE = "NEW_ONLY_DISPOSABLE_V7_CREATE_CORRECT_REVOKE_LIST_REOPEN_ONLY POSTMAIN_SHA=12e635d39f65d3a494d00cd5f023c41bd50b1c4b POSTMAIN_RUN=#50320117218 JOB=#155220453843 STEP=55 SUCCESS NAMED_CASE=world_time_file_migration_tests::m32_new_only_disposable_v7_chronology_survives_reopen_without_touching_prior_v6 BLOB=da762eeb23d5b09450808fd46a8ca2b473a6ebfb JOURNAL=#7850445809 NO_RUNTIME_ADMISSION"
TARGET = "src-tauri/src/world_time_file_migration_tests.rs"

def qualification_064(checklist, matrix=None):
    def need(ok, reason):
        if not ok:
            raise ValueError("STOP M32-064 closure " + reason)
    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(r for r in matrix["rows"] if r["id"] == "M32-064")
    checked = re.search(r"(?ms)^- \[x\] \*\*M32-064\*\*.*?(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    opened = "- [ ] **M32-064**" in checklist
    need(opened != bool(checked), "checkbox")
    record = row.get("m32_064_persistence_qualification")
    if opened:
        need(row["status"] == "OPEN_NOT_ACCEPTED" and row["evidence"] == "NONE_ACCEPTED" and record is None, "premature proof")
        return None
    need(record == OBSERVED and row["status"] == "CLOSED_SCOPED"
         and row["gate"] == "RUNTIME_NOT_ADMITTED" and row["verification_target"] == TARGET
         and row["evidence"] == EVIDENCE and EVIDENCE in checked.group(0), "exact scope")
    p, s = row["proof_audit"], row["workflow_step_audit"]
    need(p["record_review_date"] == p["workflow_run_date"] == s["step_review_date"] == record["date"]
         and p["workflow_head_sha"] == record["postmain_sha"] and p["workflow_run_id"] == record["postmain_run"]
         and p["workflow_event"] == "push" and p["workflow_attempt"] == 1
         and p["execution_scope"] == record["scope"] and p["workflow_result"] == "COMPLETED_SUCCESS_WORKFLOW_ONLY"
         and p["operator_runtime_acceptance"] is False and p["individual_test_step_result"] is None
         and s["job_id"] == record["postmain_job"] and s["step_number"] == record["step"]
         and s["step_name"] == record["step_name"] and s["step_conclusion"] == "SUCCESS_OBSERVED_IN_TERMINAL_JOB"
         and s["Windows_operator_workflow_admission"] is False
         and s["CI_step_does_not_equal_individual_test_assertion"] is True, "CI provenance")
    return record
