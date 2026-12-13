"""Validate the M32-058 scope and exact suite provenance recorded in the ledger."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
MATRIX = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"
OBSERVED = {
    "scope": "SYNTHETIC_ACTIVE_CONFLICT_WITNESS_ONLY",
    "date": "2026-12-13",
    "workflow_date": "2026-12-13",
    "postmain_sha": "8b87803f8d1275ace58b6c38b22e7c835a4b185c",
    "postmain_run": 49089442414,
    "postmain_job": 151002369330,
    "journal_comment": 7669746179,
    "source_blobs": {
        "src/M32ChronologyPreview.tsx": "1a986d870a860d6358f000192a11f5ab8e1c4087",
        "src/M32WorldOrderComparison.tsx": "96533437e116b764301fbc9cbb88c07d0a3451db",
        "src/m32ChronologyPreview.test.tsx": "c6aa039d3e8ad0db556dc1a7f53417d82f4c3193",
        "src/m32WorldOrderComparison.test.tsx": "4a22d56ab0fbb3d00eda8f6dfbac3d0b9a1ba196"
    },
    "suites": [
        {
            "step": 37,
            "step_name": "M3.2 isolated synthetic chronology React preview tests",
            "path": "src/m32ChronologyPreview.test.tsx",
            "passed": 21
        },
        {
            "step": 38,
            "step_name": "M3.2 synthetic React world-order comparison tests",
            "path": "src/m32WorldOrderComparison.test.tsx",
            "passed": 44
        }
    ],
    "source_fixture_only": True,
    "individual_test_attestation": False,
    "runtime_admission": False,
    "native_writer_proven": False,
    "operator_acceptance": False
}


def qualification_058(checklist, matrix=None):
    """Return the attested source and fixture scope, or None for an open row."""
    def need(condition, reason):
        if not condition:
            raise ValueError("STOP M32-058 closure " + reason)

    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(item for item in matrix["rows"] if item["id"] == "M32-058")
    closed = re.search(r"(?ms)^- \[x\] \*\*M32-058\*\*.*?(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    opened = "- [ ] **M32-058**" in checklist
    need(opened != bool(closed), "checkbox")
    record = row.get("m32_058_conflict_qualification")
    if opened:
        need(row["status"] == "OPEN_NOT_ACCEPTED" and row["evidence"] == "NONE_ACCEPTED"
             and record is None, "premature proof")
        return None

    need(record == OBSERVED and row["status"] == "CLOSED_SCOPED"
         and row["gate"] == "RUNTIME_NOT_ADMITTED", "exact scoped evidence")
    tokens = (
        record["scope"], record["postmain_sha"], f"#{record['postmain_run']}",
        f"#{record['postmain_job']}", f"#{record['journal_comment']}",
        "STEP=37 SUCCESS (21 cas)", "STEP=38 SUCCESS (44 cas)",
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
         and step["job_id"] == record["postmain_job"] and step["step_number"] == 38
         and step["step_name"] == record["suites"][1]["step_name"]
         and step["step_conclusion"] == "SUCCESS_OBSERVED_IN_TERMINAL_JOB"
         and step["CI_step_does_not_equal_individual_test_assertion"] is True
         and step["Windows_operator_workflow_admission"] is False, "CI provenance")
    return record
