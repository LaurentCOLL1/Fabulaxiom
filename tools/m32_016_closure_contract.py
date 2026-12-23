"""M32-016: separate FileId128 observations and bounded test-VFS lifetime only."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
MATRIX = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"
OBSERVED = json.loads(r'''{
    "scope": "R4_DISTINCT_FILEID_AND_OWNED_SHM_LIFETIME_DISPOSABLE_ONLY",
    "date": "2026-12-23",
    "workflow_date": "2026-12-22",
    "postmain_sha": "ca1cbe08f13e4521a7c7a070a34d3773ab1a47d2",
    "postmain_run": 51165894391,
    "postmain_job": 158022936247,
    "step": 55,
    "step_name": "Rust tests from lockfile",
    "named_cases": [
        "m32_r4_registered_owned_shm_vfs_disposable_tests::r4_delegated_native_main_and_wal_handles_match_fresh_fixture_identities",
        "m32_r4_registered_owned_shm_vfs_disposable_tests::r4_owned_xshm_region_one_shared_native_mapping_and_bounded_veto_disposable",
        "m32_r4_registered_owned_shm_vfs_disposable_tests::r4_registered_owner_shm_runs_normal_wal_sql_only_on_disposable_fixture",
        "m32_r4_wal_shm_disposable_tests::m32_r4_default_win32_wal_shm_sidecar_identity_and_reader_snapshot_disposable"
    ],
    "named_case_observation": "all ok",
    "test_blob": "551b3240721f40bc595fcbfa18362180ffeb6786",
    "owned_vfs_blob": "748002f78d2a779bbf6d5b5f5e3ba6cbd9171720",
    "source_ci_head": "2c641817f1b0be523ca21b576720db90349fe799",
    "source_ci_run": 51123924383,
    "source_ci_job": 157876540071,
    "journal_comment": 7974629122,
    "disposable_evidence_only": true,
    "distinct_journal_file_id": true,
    "independent_main_wal_shm_ids": true,
    "stock_shm_external_view_only": true,
    "owned_vfs_regions": 2,
    "owned_vfs_clients": 2,
    "owned_unmaps_at_least": 2,
    "opaque_stock_mapping_proven": false,
    "exhaustive_lifetime_proven": false,
    "atomic_custody_proven": false,
    "unobserved_aba_excluded": false,
    "live_wal_index_proven": false,
    "global_r4_proven": false,
    "writer_stop": true,
    "runtime_admission": false,
    "writer_admission": false,
    "operator_acceptance": false
}''')
EVIDENCE = "R4_DISTINCT_FILEID_AND_OWNED_SHM_LIFETIME_DISPOSABLE_ONLY POSTMAIN_SHA=ca1cbe08f13e4521a7c7a070a34d3773ab1a47d2 POSTMAIN_RUN=#51165894391 JOB=#158022936247 STEP=55 SUCCESS NAMED_CASES=4 BLOB=551b3240721f40bc595fcbfa18362180ffeb6786 OWNED_VFS_BLOB=748002f78d2a779bbf6d5b5f5e3ba6cbd9171720 JOURNAL=#7974629122 NO_RUNTIME_ADMISSION"
TARGET = "src-tauri/src/m32_r4_wal_shm_disposable_tests.rs"

def qualification_016(checklist, matrix=None):
    def need(ok, reason):
        if not ok:
            raise ValueError("STOP M32-016 closure " + reason)
    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(r for r in matrix["rows"] if r["id"] == "M32-016")
    checked = re.search(r"(?ms)^- \[x\] \*\*M32-016\*\*.*?(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    opened = "- [ ] **M32-016**" in checklist
    need(opened != bool(checked), "checkbox")
    record = row.get("m32_016_sidecar_qualification")
    if opened:
        need(row["status"] == "OPEN_NOT_ACCEPTED" and row["evidence"] == "NONE_ACCEPTED" and record is None, "premature proof")
        return None
    need(record == OBSERVED and row["status"] == "CLOSED_SCOPED"
         and row["gate"] == "REQUIRES_INDEPENDENT_R1_G2_PROOFS" and row["verification_target"] == TARGET
         and row["evidence"] == EVIDENCE and EVIDENCE in checked.group(0), "exact scope")
    p, s = row["proof_audit"], row["workflow_step_audit"]
    need(p["record_review_date"] == s["step_review_date"] == record["date"]
         and p["workflow_run_date"] == record["workflow_date"]
         and p["workflow_head_sha"] == record["postmain_sha"] and p["workflow_run_id"] == record["postmain_run"]
         and p["workflow_event"] == "push" and p["workflow_attempt"] == 1
         and p["execution_scope"] == record["scope"] and p["workflow_result"] == "COMPLETED_SUCCESS_WORKFLOW_ONLY"
         and p["operator_runtime_acceptance"] is False and p["individual_test_step_result"] is None
         and s["job_id"] == record["postmain_job"] and s["step_number"] == record["step"]
         and s["step_name"] == record["step_name"] and s["step_conclusion"] == "SUCCESS_OBSERVED_IN_TERMINAL_JOB"
         and s["Windows_operator_workflow_admission"] is False
         and s["CI_step_does_not_equal_individual_test_assertion"] is True, "CI provenance")
    # The owned mapping comes from a second module at the same historical SHA.
    # A stock external view alone cannot satisfy this contract.
    need(all(name.split("::")[-1] in checked.group(0) for name in record["named_cases"]),
         "missing named case")
    return record
