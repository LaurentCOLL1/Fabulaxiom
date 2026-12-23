"""M32-011: held directories and final names on disposable Windows files."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
MATRIX = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"
OBSERVED = json.loads(r'''{
    "scope": "R2_HELD_CHAIN_FINAL_PATH_REFUSALS_DISPOSABLE_ONLY",
    "date": "2026-12-23",
    "workflow_date": "2026-12-23",
    "postmain_sha": "b8ada83efad60c9959a259af40f9eb11fc2d6949",
    "postmain_run": 51326709666,
    "postmain_job": 158563350200,
    "step": 55,
    "step_name": "Rust tests from lockfile",
    "named_cases": [
        "m32_r2_held_parent_chain_tests::m32_p1_r2_held_parent_handles_and_main_id_stop_at_unmapped_shm"
    ],
    "named_case_observation": "ok",
    "test_blob": "29d372648761c0d7592b4e897ac5088b6b2f30de",
    "source_ci_head": "c0902a3e23318f2b61f3c2caed4e1d15c98482ec",
    "source_ci_run": 51301276265,
    "source_ci_job": 158476683164,
    "journal_comment": 7993149297,
    "disposable_evidence_only": true,
    "held_directories": 3,
    "volume_and_file_id_128": true,
    "held_and_reopened_names_checked": true,
    "opened_main_id_and_final_name_checked": true,
    "final_name_api": "GetFinalPathNameByHandleW",
    "junction_creation_observed": true,
    "refusal_targets": [
        "junction",
        "alternate_data_stream",
        "device_path",
        "verbatim_path",
        "wrong_final_name"
    ],
    "sqlite_openers": 0,
    "stop_at": "R4ShmMappingUnproven",
    "atomic_custody_proven": false,
    "unobserved_aba_excluded": false,
    "global_r2_proven": false,
    "writer_stop": true,
    "runtime_admission": false,
    "writer_admission": false,
    "operator_acceptance": false
}''')
EVIDENCE = "R2_HELD_CHAIN_FINAL_PATH_REFUSALS_DISPOSABLE_ONLY POSTMAIN_SHA=b8ada83efad60c9959a259af40f9eb11fc2d6949 POSTMAIN_RUN=#51326709666 JOB=#158563350200 STEP=55 SUCCESS NAMED_CASES=1 BLOB=29d372648761c0d7592b4e897ac5088b6b2f30de JOURNAL=#7993149297 NO_RUNTIME_ADMISSION"
TARGET = "src-tauri/src/m32_r2_held_parent_chain_tests.rs"


def qualification_011(checklist, matrix=None):
    def need(ok, reason):
        if not ok:
            raise ValueError("STOP M32-011 closure " + reason)
    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(r for r in matrix["rows"] if r["id"] == "M32-011")
    checked = re.search(r"(?ms)^- \[x\] \*\*M32-011\*\*.*?(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    opened = "- [ ] **M32-011**" in checklist
    need(opened != bool(checked), "checkbox")
    record = row.get("m32_011_chain_qualification")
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
         and all(token in checked.group(0) for token in
                 ("FileId128", "GetFinalPathNameByHandleW", "jonction", "ADS", "périphérique",
                  "R4ShmMappingUnproven", "Aucune ouverture SQLite"))
         and "Writer STOP" in checked.group(0), "scope limits")
    return record
