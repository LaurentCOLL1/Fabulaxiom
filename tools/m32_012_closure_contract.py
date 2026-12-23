"""M32-012: observed parent replacement before xOpen on disposable Windows files."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
MATRIX = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"
OBSERVED = json.loads(r'''{
    "scope": "R2_OBSERVED_ANCESTOR_REPLACEMENT_BEFORE_XOPEN_DISPOSABLE_ONLY",
    "date": "2026-12-23",
    "workflow_date": "2026-12-23",
    "postmain_sha": "d5c762eb12b6a48a84ac6aee74e81ed4c17b2fa2",
    "postmain_run": 51300588930,
    "postmain_job": 158474356559,
    "step": 55,
    "step_name": "Rust tests from lockfile",
    "named_cases": [
        "m32_r23_sqlite_handle_boundary_tests::m32_r23_controlled_swap_after_precheck_vetoes_real_sqlite_handle",
        "m32_r23_sqlite_handle_boundary_tests::m32_r23_replaced_main_name_refuses_before_sqlite_open",
        "m32_r23_sqlite_handle_boundary_tests::m32_r23_pinned_ancestors_and_actual_sqlite_handle_match_on_fresh_fixture"
    ],
    "named_case_observation": "all ok",
    "test_blob": "4a371ec391e1cda8983505d8bf62c60b5b5d26b6",
    "source_ci_head": "5d1042d1ca26c00bdfd33adea8d7e4b6406b75fc",
    "source_ci_run": 51288355091,
    "source_ci_job": 158432959791,
    "journal_comment": 7991686202,
    "disposable_evidence_only": true,
    "ancestor_targets": [
        "fictional-profile",
        "database"
    ],
    "initial_handles_released": true,
    "same_main_file_id": true,
    "volume_and_parent_file_id_128": true,
    "refused_before_xopen": true,
    "observed_restoration_refused": true,
    "atomic_custody_proven": false,
    "unobserved_aba_excluded": false,
    "global_r2_proven": false,
    "writer_stop": true,
    "runtime_admission": false,
    "writer_admission": false,
    "operator_acceptance": false
}''')
EVIDENCE = "R2_OBSERVED_ANCESTOR_REPLACEMENT_BEFORE_XOPEN_DISPOSABLE_ONLY POSTMAIN_SHA=d5c762eb12b6a48a84ac6aee74e81ed4c17b2fa2 POSTMAIN_RUN=#51300588930 JOB=#158474356559 STEP=55 SUCCESS NAMED_CASES=3 BLOB=4a371ec391e1cda8983505d8bf62c60b5b5d26b6 JOURNAL=#7991686202 NO_RUNTIME_ADMISSION"
TARGET = "src-tauri/src/m32_r23_sqlite_handle_boundary_tests.rs"

def qualification_012(checklist, matrix=None):
    def need(ok, reason):
        if not ok:
            raise ValueError("STOP M32-012 closure " + reason)
    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(r for r in matrix["rows"] if r["id"] == "M32-012")
    checked = re.search(r"(?ms)^- \[x\] \*\*M32-012\*\*.*?(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    opened = "- [ ] **M32-012**" in checklist
    need(opened != bool(checked), "checkbox")
    record = row.get("m32_012_ancestor_qualification")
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
         and "ABA invisible entre observations et garde atomique NON PROVEN/STOP" in checked.group(0)
         and "FileId128" in checked.group(0)
         and "Writer STOP" in checked.group(0), "scope limits")
    return record
