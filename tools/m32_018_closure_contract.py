"""M32-018: controlled substitutions of three disposable Windows file names."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
MATRIX = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"
OBSERVED = json.loads(r'''{
    "scope": "R4_CONTROLLED_TRIAD_FILEID_SUBSTITUTION_DISPOSABLE_ONLY",
    "date": "2026-12-23",
    "workflow_date": "2026-12-23",
    "postmain_sha": "d63cfca17dfe59554e44f03b146ce463177478aa",
    "postmain_run": 51216576021,
    "postmain_job": 158195929851,
    "step": 55,
    "step_name": "Rust tests from lockfile",
    "named_cases": [
        "m32_r4_registered_owned_shm_vfs_disposable_tests::r4_postopen_shm_path_substitution_fails_closed_at_next_wal_lock",
        "m32_r4_registered_owned_shm_vfs_disposable_tests::r4_preheld_wal_main_shm_native_identity_triad_aba_poison_disposable",
        "m32_r4_registered_owned_shm_vfs_disposable_tests::r4_preheld_wal_xopen_preflight_observed_aba_veto_disposable",
        "m32_r4_registered_owned_shm_vfs_disposable_tests::r4_registered_owner_shm_denies_replaced_shm_identity_before_main_xopen",
        "m32_r4_registered_owned_shm_vfs_disposable_tests::r4_three_preheld_no_delete_share_guards_allow_normal_wal_disposable"
    ],
    "named_case_observation": "all ok",
    "test_blob": "9189c8c50b4e474e3be8afa0df8896bd33221a51",
    "source_ci_head": "d171427f8d86d002d048c0c3e67b96c6d9de3684",
    "source_ci_run": 51166777073,
    "source_ci_job": 158026004786,
    "journal_comment": 7977826307,
    "targets": [
        "main",
        "-wal",
        "-shm"
    ],
    "disposable_evidence_only": true,
    "distinct_same_length_decoys": true,
    "observed_restoration_refused": true,
    "rename_blocked_before_and_during_sql": true,
    "triad_integrated_into_xopen": false,
    "atomic_custody_proven": false,
    "unobserved_aba_excluded": false,
    "live_wal_index_proven": false,
    "global_r4_proven": false,
    "writer_stop": true,
    "runtime_admission": false,
    "writer_admission": false,
    "operator_acceptance": false
}''')
EVIDENCE = "R4_CONTROLLED_TRIAD_FILEID_SUBSTITUTION_DISPOSABLE_ONLY POSTMAIN_SHA=d63cfca17dfe59554e44f03b146ce463177478aa POSTMAIN_RUN=#51216576021 JOB=#158195929851 STEP=55 SUCCESS NAMED_CASES=5 BLOB=9189c8c50b4e474e3be8afa0df8896bd33221a51 JOURNAL=#7977826307 NO_RUNTIME_ADMISSION"
TARGET = "src-tauri/src/m32_r4_registered_owned_shm_vfs_disposable_tests.rs"

def qualification_018(checklist, matrix=None):
    def need(ok, reason):
        if not ok:
            raise ValueError("STOP M32-018 closure " + reason)
    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(r for r in matrix["rows"] if r["id"] == "M32-018")
    checked = re.search(r"(?ms)^- \[x\] \*\*M32-018\*\*.*?(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    opened = "- [ ] **M32-018**" in checklist
    need(opened != bool(checked), "checkbox")
    record = row.get("m32_018_substitution_qualification")
    if opened:
        need(row["status"] == "OPEN_NOT_ACCEPTED" and row["evidence"] == "NONE_ACCEPTED" and record is None, "premature proof")
        return None
    need(json.dumps(record, sort_keys=True) == json.dumps(OBSERVED, sort_keys=True) and row["status"] == "CLOSED_SCOPED"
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
    need(all(name.split("::")[-1] in checked.group(0) for name in record["named_cases"]),
         "missing named case")
    need(checked.group(0).count(EVIDENCE) == 1
         and "Garde atomique et exclusion de l’ABA invisible NON PROUVÉES" in checked.group(0)
         and "Writer STOP" in checked.group(0), "scope limits")
    return record
