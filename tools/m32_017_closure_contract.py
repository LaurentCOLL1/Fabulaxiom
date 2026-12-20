"""M32-017: four SHM callbacks on bounded disposable WAL; no runtime admission."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
MATRIX = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"
OBSERVED = json.loads(r'''{"scope":"R4_FOUR_SHM_CALLBACKS_WAL_NORMAL_TWO_REGIONS_DISPOSABLE_ONLY","date":"2026-12-20","postmain_sha":"8079354c23b21e940a732ae92f7bc5dc4a9fe7ec","postmain_run":50664792024,"postmain_job":156335388556,"step":55,"step_name":"Rust tests from lockfile","named_cases":["m32_r4_registered_owned_shm_vfs_disposable_tests::r4_registered_owner_shm_runs_normal_wal_sql_only_on_disposable_fixture","m32_r4_registered_owned_shm_vfs_disposable_tests::r4_owned_xshm_region_one_shared_native_mapping_and_bounded_veto_disposable","m32_r4_registered_owned_shm_vfs_disposable_tests::r4_two_windows_processes_serialize_wal_writes_on_fresh_owned_shm"],"named_case_observation":"ok","test_blob":"748002f78d2a779bbf6d5b5f5e3ba6cbd9171720","source_ci_head":"31ec0201864b646ad0dd2e4f383c583ec0fa388d","source_ci_run":50655308234,"source_ci_job":156305804035,"journal_comment":7892617898,"disposable_two_regions_only":true,"wal_normal":true,"all_four_callbacks_exercised":true,"version_guard_source_only":true,"cleanup_observed":true,"all_versions_lifetimes_proven":false,"dynamic_growth_proven":false,"atomic_custody_proven":false,"aba_proven":false,"global_r4_proven":false,"runtime_admission":false,"writer_admission":false,"operator_acceptance":false}''')
EVIDENCE = "R4_FOUR_SHM_CALLBACKS_WAL_NORMAL_TWO_REGIONS_DISPOSABLE_ONLY POSTMAIN_SHA=8079354c23b21e940a732ae92f7bc5dc4a9fe7ec POSTMAIN_RUN=#50664792024 JOB=#156335388556 STEP=55 SUCCESS NAMED_CASES=3 BLOB=748002f78d2a779bbf6d5b5f5e3ba6cbd9171720 JOURNAL=#7892617898 NO_RUNTIME_ADMISSION"
TARGET = "src-tauri/src/m32_r4_registered_owned_shm_vfs_disposable_tests.rs"

def qualification_017(checklist, matrix=None):
    def need(ok, reason):
        if not ok:
            raise ValueError("STOP M32-017 closure " + reason)
    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(r for r in matrix["rows"] if r["id"] == "M32-017")
    checked = re.search(r"(?ms)^- \[x\] \*\*M32-017\*\*.*?(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    opened = "- [ ] **M32-017**" in checklist
    need(opened != bool(checked), "checkbox")
    record = row.get("m32_017_shm_qualification")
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
