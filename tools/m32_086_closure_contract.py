"""Validate the M32-086 scope and exact suite provenance recorded in the ledger."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
MATRIX = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"
OBSERVED = {'scope': 'SYNTHETIC_OFFLINE_MANUAL_JOURNEY_ONLY',
 'date': '2026-12-14',
 'workflow_date': '2026-12-14',
 'postmain_sha': '4cb1b6045c39832f7541f187b8126e025d48b721',
 'postmain_run': 49213271663,
 'postmain_job': 151397724704,
 'journal_comment': 7702717878,
 'driver': 'tools/m32_browser_interaction.cjs',
 'driver_blob': '9281d7196d4f61d270dcecc09b213ba7dcfa5451',
 'case': '112-m32070-manual-calendar-dated-event-correction',
 'step': 44,
 'step_name': 'M3.2 real Chromium synthetic-only UI interaction (ephemeral '
              'pinned Playwright)',
 'chromium': {'vite': 119, 'precompiled': 119},
 'marker': 'M32_086_OFFLINE_MANUAL_JOURNEY_PASS',
 'ollama_process_observations': ['before', 'after'],
 'runtime_admission': False,
 'operator_acceptance': False}


def qualification_086(checklist, matrix=None):
    """Return the attested source and fixture scope, or None for an open row."""
    def need(condition, reason):
        if not condition:
            raise ValueError("STOP M32-086 closure " + reason)

    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(item for item in matrix["rows"] if item["id"] == "M32-086")
    closed = re.search(r"(?ms)^- \[x\] \*\*M32-086\*\*.*?(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    opened = "- [ ] **M32-086**" in checklist
    need(opened != bool(closed), "checkbox")
    record = row.get("m32_086_offline_qualification")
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
        "STEP=44 SUCCESS (119/119 × 2)",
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
         and step["job_id"] == record["postmain_job"] and step["step_number"] == record["step"]
         and step["step_name"] == record["step_name"]
         and step["step_conclusion"] == "SUCCESS_OBSERVED_IN_TERMINAL_JOB"
         and step["CI_step_does_not_equal_individual_test_assertion"] is True
         and step["Windows_operator_workflow_admission"] is False, "CI provenance")
    return record
