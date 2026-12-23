"""M32-013: delegated main handle at the disposable Windows xOpen boundary."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
MATRIX = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"
OBSERVED = json.loads(r'''{
    "scope": "R3_DELEGATED_MAIN_XOPEN_FILEID128_VOLUME_DISPOSABLE_ONLY",
    "date": "2026-12-23",
    "workflow_date": "2026-12-23",
    "postmain_sha": "1d646bd8f7c0be9093ceac4916cd1d6981a21628",
    "postmain_run": 51237450422,
    "postmain_job": 158265455186,
    "step": 55,
    "step_name": "Rust tests from lockfile",
    "named_cases": [
        "m32_sqlite_vfs_preopen_tests::m32_vfs_fixture_fileid128_precheck_then_internal_name_swap_is_not_atomic",
        "m32_sqlite_vfs_preopen_tests::m32_vfs_fixture_xopen_delegated_handle_matches_before_sqlite_accepts",
        "m32_sqlite_vfs_preopen_tests::m32_vfs_fixture_xopen_delegated_substitution_closes_and_vetoes"
    ],
    "named_case_observation": "all ok",
    "test_blob": "0447dfe43f40a7ce3da1eb0ff6e206e154fc86a5",
    "source_ci_head": "215a1ad557cc3e5a3d5a3407ccc251997b27bcf7",
    "source_ci_run": 51217263640,
    "source_ci_job": 158198232460,
    "journal_comment": 7979549427,
    "disposable_evidence_only": true,
    "delegated_file_control": "SQLITE_FCNTL_WIN32_GET_HANDLE",
    "volume_and_file_id_128": true,
    "checked_before_xopen_success": true,
    "substitution_vetoed": true,
    "path_precheck_counterexample": true,
    "pathname_atomicity_proven": false,
    "unobserved_aba_excluded": false,
    "sidecar_binding_proven": false,
    "global_r3_proven": false,
    "writer_stop": true,
    "runtime_admission": false,
    "writer_admission": false,
    "operator_acceptance": false
}''')
EVIDENCE = "R3_DELEGATED_MAIN_XOPEN_FILEID128_VOLUME_DISPOSABLE_ONLY POSTMAIN_SHA=1d646bd8f7c0be9093ceac4916cd1d6981a21628 POSTMAIN_RUN=#51237450422 JOB=#158265455186 STEP=55 SUCCESS NAMED_CASES=3 BLOB=0447dfe43f40a7ce3da1eb0ff6e206e154fc86a5 JOURNAL=#7979549427 NO_RUNTIME_ADMISSION"
TARGET = "src-tauri/src/m32_sqlite_vfs_preopen_tests.rs"

def qualification_013(checklist, matrix=None):
    def need(ok, reason):
        if not ok:
            raise ValueError("STOP M32-013 closure " + reason)
    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(r for r in matrix["rows"] if r["id"] == "M32-013")
    checked = re.search(r"(?ms)^- \[x\] \*\*M32-013\*\*.*?(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    opened = "- [ ] **M32-013**" in checklist
    need(opened != bool(checked), "checkbox")
    record = row.get("m32_013_delegated_main_qualification")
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
         and record["delegated_file_control"] in checked.group(0)
         and "Aucune garde atomique" in checked.group(0)
         and "Writer STOP" in checked.group(0), "scope limits")
    return record
