"""Validate the M32-083 scope and exact suite provenance recorded in the ledger."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
MATRIX = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"
OBSERVED = {
    "scope": "SYNTHETIC_EXPLICIT_READER_DISCLOSURE_ONLY",
    "date": "2026-12-14",
    "workflow_date": "2026-12-13",
    "postmain_sha": "79d9854840a3278d9db93a83db8440d0c038e50c",
    "postmain_run": 49170606512,
    "postmain_job": 151260287167,
    "journal_comment": 7683597302,
    "source_blobs": {
        "src/M32ManualChronologyLab.tsx": "63c36addc8ee07569495060db40f7891fa9e631d",
        "src/m32FictionalManualChronology.ts": "32764503ef434539c09eeea67000cca3d85bbdff",
        "src/m32ManualChronologyLab.test.tsx": "64ffe0f0aff357eb5db52efe107cd5e71872cb77"
    },
    "suites": [
        {
            "step": 35,
            "step_name": "Frontend tests",
            "path": "src/m32ManualChronologyLab.test.tsx",
            "passed": 72
        }
    ],
    "source_fixture_only": True,
    "individual_test_attestation": False,
    "runtime_admission": False,
    "native_writer_proven": False,
    "operator_acceptance": False
}


def qualification_083(checklist, matrix=None):
    """Return the attested source and fixture scope, or None for an open row."""
    def need(condition, reason):
        if not condition:
            raise ValueError("STOP M32-083 closure " + reason)

    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(item for item in matrix["rows"] if item["id"] == "M32-083")
    closed = re.search(r"(?ms)^- \[x\] \*\*M32-083\*\*.*?(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    opened = "- [ ] **M32-083**" in checklist
    need(opened != bool(closed), "checkbox")
    record = row.get("m32_083_disclosure_qualification")
    if opened:
        need(row["status"] == "OPEN_NOT_ACCEPTED" and row["evidence"] == "NONE_ACCEPTED"
             and record is None, "premature proof")
        return None

    need(record == OBSERVED and row["status"] == "CLOSED_SCOPED"
         and row["gate"] == "RUNTIME_NOT_ADMITTED"
         and row["verification_target"] == record["suites"][0]["path"], "exact scoped evidence")
    tokens = (
        record["scope"], record["postmain_sha"], f"#{record['postmain_run']}",
        f"#{record['postmain_job']}", f"#{record['journal_comment']}",
        "STEP=35 SUCCESS (72 cas)",
        "SOURCE_AND_FIXTURE_ONLY", "NO_RUNTIME_ADMISSION",
    )
    need(all(token in row["evidence"] and token in closed.group(0) for token in tokens),
         "checklist and matrix provenance")
    proof, step = row["proof_audit"], row["workflow_step_audit"]
    need(proof["record_review_date"] == step["step_review_date"] == record["date"]
         and proof["workflow_run_date"] == record["workflow_date"]
         and proof["workflow_head_sha"] == record["postmain_sha"]
         and proof["workflow_run_id"] == record["postmain_run"]
         and proof["workflow_event"] == "push" and proof["workflow_attempt"] == 1
         and proof["execution_scope"] == record["scope"]
         and proof["workflow_result"] == "COMPLETED_SUCCESS_WORKFLOW_ONLY"
         and proof["individual_test_step_result"] is None
         and proof["operator_runtime_acceptance"] is False
         and step["job_id"] == record["postmain_job"] and step["step_number"] == 35
         and step["step_name"] == record["suites"][0]["step_name"]
         and step["step_conclusion"] == "SUCCESS_OBSERVED_IN_TERMINAL_JOB"
         and step["CI_step_does_not_equal_individual_test_assertion"] is True
         and step["Windows_operator_workflow_admission"] is False, "CI provenance")
    return record
