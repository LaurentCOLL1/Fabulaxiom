"""M32-020: explicit limit only; atomic custody unproven and writer STOP."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
MATRIX = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"
OBSERVED = json.loads(r'''{"scope":"R4_EXPLICIT_ATOMIC_CUSTODY_LIMIT_WRITER_STOP_ONLY","date":"2026-12-21","postmain_sha":"93aa0bea73cb31b43d9c585c365007671151a0cf","postmain_run":50717973816,"postmain_job":156503422401,"step":55,"step_name":"Rust tests from lockfile","named_cases":["m32_r4_registered_owned_shm_vfs_disposable_tests::r4_observed_shm_path_aba_restoration_never_rearms_native_callbacks","m32_r4_registered_owned_shm_vfs_disposable_tests::r4_preheld_wal_latched_refusal_blocks_delegated_xopen_disposable","m32_r4_registered_owned_shm_vfs_disposable_tests::r4_preheld_wal_main_shm_native_identity_triad_aba_poison_disposable","m32_r4_registered_owned_shm_vfs_disposable_tests::r4_preheld_wal_no_delete_share_normal_sqlite_wal_compat_disposable","m32_r4_registered_owned_shm_vfs_disposable_tests::r4_preheld_wal_no_delete_share_prevents_name_swap_disposable","m32_r4_registered_owned_shm_vfs_disposable_tests::r4_preheld_wal_postdelegate_native_fault_latches_refusal_disposable","m32_r4_registered_owned_shm_vfs_disposable_tests::r4_preheld_wal_xopen_preflight_observed_aba_veto_disposable","m32_r4_registered_owned_shm_vfs_disposable_tests::r4_three_preheld_no_delete_share_guards_allow_normal_wal_disposable"],"named_case_observation":"all ok","test_blob":"748002f78d2a779bbf6d5b5f5e3ba6cbd9171720","source_ci_head":"db9b7c5d568679f4fb130faf15af728b6fb842fa","source_ci_run":50713722469,"source_ci_job":156489864650,"journal_comment":7900945389,"triage_comment":7900132743,"documentary_alternative_only":true,"disposable_evidence_only":true,"successive_handle_capture":true,"observed_aba_refusal":true,"atomic_custody_proven":false,"unobserved_aba_excluded":false,"live_wal_index_proven":false,"exclusive_non_shm_shortcut_authorized":false,"global_r4_proven":false,"writer_stop":true,"runtime_admission":false,"writer_admission":false,"operator_acceptance":false}''')
EVIDENCE = "R4_EXPLICIT_ATOMIC_CUSTODY_LIMIT_WRITER_STOP_ONLY POSTMAIN_SHA=93aa0bea73cb31b43d9c585c365007671151a0cf POSTMAIN_RUN=#50717973816 JOB=#156503422401 STEP=55 SUCCESS NAMED_CASES=8 BLOB=748002f78d2a779bbf6d5b5f5e3ba6cbd9171720 JOURNAL=#7900945389 NO_RUNTIME_ADMISSION"
TARGET = "src-tauri/src/m32_r4_registered_owned_shm_vfs_disposable_tests.rs"

def qualification_020(checklist, matrix=None):
    def need(ok, reason):
        if not ok:
            raise ValueError("STOP M32-020 closure " + reason)
    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(r for r in matrix["rows"] if r["id"] == "M32-020")
    checked = re.search(r"(?ms)^- \[x\] \*\*M32-020\*\*.*?(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    opened = "- [ ] **M32-020**" in checklist
    need(opened != bool(checked), "checkbox")
    record = row.get("m32_020_explicit_limit_qualification")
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
