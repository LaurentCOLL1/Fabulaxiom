"""M32-014: native main lock phases across two disposable Windows processes; no runtime admission."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
MATRIX = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"
OBSERVED = json.loads(r'''{"scope":"R3_TWO_WINDOWS_PROCESSES_MAIN_NATIVE_LOCK_PHASES_DISPOSABLE_ONLY","date":"2026-12-20","postmain_sha":"d42c4c2f38ddfe85ee060ab45ef4f4ef8de8da53","postmain_run":50689258410,"postmain_job":156412444058,"step":55,"step_name":"Rust tests from lockfile","named_case":"m32_r3_preopened_readonly_vfs_tests::m32_r3_win32_native_reserved_pending_exclusive_phase_matrix_without_sqlite_writer","named_case_observation":"ok","parent_child_observation":"both ok","test_blob":"614e17e5d4e989505dc88ca7635f4b2c6563d0c7","source_ci_head":"dc10dfe0ec0b60cef23e574199f899b55844c09a","source_ci_run":50678316345,"source_ci_job":156377919493,"journal_comment":7899438939,"disposable_two_processes_only":true,"shared_simultaneous":true,"reserved_pending_exclusive_observed":true,"release_observed":true,"fileid128_stable":true,"sidecars_absent":true,"concurrent_sqlite_writer":false,"global_r3_proven":false,"atomic_custody_proven":false,"aba_proven":false,"runtime_admission":false,"writer_admission":false,"operator_acceptance":false}''')
EVIDENCE = "R3_TWO_WINDOWS_PROCESSES_MAIN_NATIVE_LOCK_PHASES_DISPOSABLE_ONLY POSTMAIN_SHA=d42c4c2f38ddfe85ee060ab45ef4f4ef8de8da53 POSTMAIN_RUN=#50689258410 JOB=#156412444058 STEP=55 SUCCESS NAMED_CASE=m32_r3_preopened_readonly_vfs_tests::m32_r3_win32_native_reserved_pending_exclusive_phase_matrix_without_sqlite_writer PARENT_CHILD_OK BLOB=614e17e5d4e989505dc88ca7635f4b2c6563d0c7 JOURNAL=#7899438939 NO_RUNTIME_ADMISSION"
TARGET = "src-tauri/src/m32_r3_preopened_readonly_vfs_tests.rs"

def qualification_014(checklist, matrix=None):
    def need(ok, reason):
        if not ok:
            raise ValueError("STOP M32-014 closure " + reason)
    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(r for r in matrix["rows"] if r["id"] == "M32-014")
    checked = re.search(r"(?ms)^- \[x\] \*\*M32-014\*\*.*?(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    opened = "- [ ] **M32-014**" in checklist
    need(opened != bool(checked), "checkbox")
    record = row.get("m32_014_native_lock_qualification")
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
