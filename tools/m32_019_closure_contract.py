"""M32-019: exact cooperative disposable two-process WAL evidence; no runtime admission."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
MATRIX = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"
OBSERVED = json.loads(r'''{"scope":"R4_TWO_WINDOWS_PROCESSES_WAL_NORMAL_DISPOSABLE_ONLY","date":"2026-12-20","postmain_sha":"37e12d99144e6d2618cc73f973549cb3db609e5c","postmain_run":50607687632,"postmain_job":156156684388,"step":55,"step_name":"Rust tests from lockfile","named_case":"m32_r4_registered_owned_shm_vfs_disposable_tests::r4_two_windows_processes_serialize_wal_writes_on_fresh_owned_shm","child_case":"m32_r4_registered_owned_shm_vfs_disposable_tests::r4_multiprocess_wal_child_helper","named_case_observation":"ok","child_execution_observed":true,"test_blob":"748002f78d2a779bbf6d5b5f5e3ba6cbd9171720","source_ci_head":"e82b47edd356be4c7bec571c2ba2264d711f1f9f","source_ci_run":50592804095,"source_ci_job":156110220970,"journal_comment":7890934438,"disposable_two_processes_only":true,"wal_normal":true,"contention_busy_or_locked":true,"child_after_parent_commit":true,"expected_sum":24,"main_wal_native_observed":true,"shm_region_zero_one_observed":true,"atomic_custody_proven":false,"aba_proven":false,"global_r4_proven":false,"runtime_admission":false,"writer_admission":false,"operator_acceptance":false}''')
EVIDENCE = "R4_TWO_WINDOWS_PROCESSES_WAL_NORMAL_DISPOSABLE_ONLY POSTMAIN_SHA=37e12d99144e6d2618cc73f973549cb3db609e5c POSTMAIN_RUN=#50607687632 JOB=#156156684388 STEP=55 SUCCESS NAMED_CASE=m32_r4_registered_owned_shm_vfs_disposable_tests::r4_two_windows_processes_serialize_wal_writes_on_fresh_owned_shm BLOB=748002f78d2a779bbf6d5b5f5e3ba6cbd9171720 JOURNAL=#7890934438 NO_RUNTIME_ADMISSION"
TARGET = "src-tauri/src/m32_r4_registered_owned_shm_vfs_disposable_tests.rs"

def qualification_019(checklist, matrix=None):
    def need(ok, reason):
        if not ok:
            raise ValueError("STOP M32-019 closure " + reason)
    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(r for r in matrix["rows"] if r["id"] == "M32-019")
    checked = re.search(r"(?ms)^- \[x\] \*\*M32-019\*\*.*?(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    opened = "- [ ] **M32-019**" in checklist
    need(opened != bool(checked), "checkbox")
    record = row.get("m32_019_multiprocess_qualification")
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
