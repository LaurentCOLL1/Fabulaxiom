"""M32-015: exact disposable read-only callback evidence; no runtime admission."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
MATRIX = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"
OBSERVED = json.loads(r'''{"scope":"R3_READONLY_CLOSE_ERROR_DISPOSABLE_ONLY","date":"2026-12-19","postmain_sha":"09c3602e21944a3da4678997e0c97bba96f1fd83","postmain_run":50451235066,"postmain_job":155669621275,"step":55,"step_name":"Rust tests from lockfile","named_cases":["m32_r3_preopened_readonly_vfs_tests::m32_r3_preopened_readonly_file_adapter_refuses_write_open_before_dispatch","m32_r3_preopened_readonly_vfs_tests::m32_r3_sqlite_close_during_readonly_transaction_releases_native_shared"],"named_case_observation":"ok","test_blob":"b6fc01399aa489e2c300887e3d22d23a68193724","source_ci_head":"7bf556f3d6168baae042a5071a8969d6fbd8ee75","source_ci_run":50389941207,"source_ci_job":155464917563,"journal_comment":7863884714,"disposable_readonly_only":true,"exact_once_owned_file":true,"null_methods_after_close":true,"native_unlock_failure_cleanup":true,"pre_dispatch_refusal_only":true,"runtime_admission":false,"writer_admission":false,"operator_acceptance":false}''')
EVIDENCE = "R3_READONLY_CLOSE_ERROR_DISPOSABLE_ONLY POSTMAIN_SHA=09c3602e21944a3da4678997e0c97bba96f1fd83 POSTMAIN_RUN=#50451235066 JOB=#155669621275 STEP=55 SUCCESS NAMED_CASES=m32_r3_preopened_readonly_vfs_tests::m32_r3_preopened_readonly_file_adapter_refuses_write_open_before_dispatch,m32_r3_preopened_readonly_vfs_tests::m32_r3_sqlite_close_during_readonly_transaction_releases_native_shared BLOB=b6fc01399aa489e2c300887e3d22d23a68193724 JOURNAL=#7863884714 NO_RUNTIME_ADMISSION"
TARGET = "src-tauri/src/m32_r3_preopened_readonly_vfs_tests.rs"

def qualification_015(checklist, matrix=None):
    def need(ok, reason):
        if not ok:
            raise ValueError("STOP M32-015 closure " + reason)
    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(r for r in matrix["rows"] if r["id"] == "M32-015")
    checked = re.search(r"(?ms)^- \[x\] \*\*M32-015\*\*.*?(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    opened = "- [ ] **M32-015**" in checklist
    need(opened != bool(checked), "checkbox")
    record = row.get("m32_015_close_qualification")
    if opened:
        need(row["status"] == "OPEN_NOT_ACCEPTED" and row["evidence"] == "NONE_ACCEPTED" and record is None, "premature proof")
        return None
    need(record == OBSERVED and row["status"] == "CLOSED_SCOPED"
         and row["gate"] == "REQUIRES_INDEPENDENT_R1_G2_PROOFS" and row["verification_target"] == TARGET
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
