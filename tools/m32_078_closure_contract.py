"""Validate the M32-078 scope and exact matrix audit provenance recorded in the ledger."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
MATRIX = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"
OBSERVED = {'scope': 'DOCUMENTARY_MATRIX_SNAPSHOT_ONLY',
 'date': '2026-12-14',
 'workflow_date': '2026-12-14',
 'postmain_sha': 'ff74ca32b8e558c83687a3aace94396fb25fc5c9',
 'postmain_run': 49327830486,
 'postmain_job': 151788445912,
 'journal_comment': 7707178900,
 'driver': 'tools/test_m32_requirements_traceability.py',
 'step': 32,
 'step_name': 'M3.2 requirements test evidence 104-task matrix and deferred '
              'phase scope',
 'source_ci_head': '8bb02c7cb45715c62236fc08434d9798f387378d',
 'source_ci_run': 49312278756,
 'source_ci_job': 151732749082,
 'snapshot_blobs': {'docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json': '4fe0452ba15a2cdbbcab7c13de909b9e196ecdfd',
                    'docs/continuity/M3_2_COMPLETION_MASTER_CHECKLIST_20261109.md': '66b1b77f4b46a7727e6cc97fddd944edf8053c08',
                    'docs/qualification/M3_2_M32_078_ACCEPTED_PROOF_GAPS_20261122.json': 'ad27a3b26575fb9f2b89a51685103f1195bac699'},
 'snapshot_rows': 104,
 'snapshot_closed': 43,
 'snapshot_open': 61,
 'checklist_tests': 24,
 'traceability_tests': 42,
 'runtime_admission': False,
 'operator_acceptance': False}


def qualification_078(checklist, matrix=None):
    """Return the attested documentary scope, or None for an open row."""
    def need(condition, reason):
        if not condition:
            raise ValueError("STOP M32-078 closure " + reason)

    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(item for item in matrix["rows"] if item["id"] == "M32-078")
    closed = re.search(r"(?ms)^- \[x\] \*\*M32-078\*\*.*?(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    opened = "- [ ] **M32-078**" in checklist
    need(opened != bool(closed), "checkbox")
    record = row.get("m32_078_matrix_qualification")
    if opened:
        need(row["status"] == "OPEN_NOT_ACCEPTED" and row["evidence"] == "NONE_ACCEPTED"
             and record is None, "premature proof")
        return None

    need(record == OBSERVED and row["status"] == "CLOSED_SCOPED"
         and row["gate"] == "RUNTIME_NOT_ADMITTED"
         and row["verification_target"] == record["driver"], "exact scoped evidence")
    tokens = (
        record["scope"], record["postmain_sha"], f"#{record['postmain_run']}",
        f"#{record['postmain_job']}", f"#{record['journal_comment']}",
        "STEP=32 SUCCESS (42 contrôles)",
        "NO_RUNTIME_ADMISSION",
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
         and step["job_id"] == record["postmain_job"] and step["step_number"] == record["step"]
         and step["step_name"] == record["step_name"]
         and step["step_conclusion"] == "SUCCESS_OBSERVED_IN_TERMINAL_JOB"
         and step["CI_step_does_not_equal_individual_test_assertion"] is True
         and step["Windows_operator_workflow_admission"] is False, "CI provenance")
    return record
