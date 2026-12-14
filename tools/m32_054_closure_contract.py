"""Validate the M32-054 scope and exact suite provenance recorded in the ledger."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
MATRIX = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"
OBSERVED = {'scope': 'SYNTHETIC_MANUAL_EVENT_FIELDS_AND_PAGINATION_ONLY',
 'date': '2026-12-14',
 'workflow_date': '2026-12-14',
 'postmain_sha': 'bb0e331a080897d9fcf912bee414348bf69733fa',
 'postmain_run': 49197119773,
 'postmain_job': 151345652019,
 'journal_comment': 7687216433,
 'source_blobs': {'src/M32FictionalEventManualWorkshop.tsx': '35038923e35225b1f11bbcc74ca7315dd9637679',
                  'src/M32FictionalEventNotebookPreview.tsx': '2e0fb039236628b583d5ab42aa4b7a02ac74ab50',
                  'src/m32FictionalEventManualWorkshop.test.tsx': '756925c5246e5c60a8511dbbb5f0850823e479e2',
                  'src/m32FictionalEventNotebook.test.tsx': 'f2bdb997886b9754e248a7fa727138721e575792',
                  'src/m32FictionalEventNotebook.ts': 'b9957fab8e107ccf868d0df1d784868b579c72cc',
                  'tools/m32_browser_interaction.cjs': '35871dee3794e6bf833d29ceaf86573ff5ea873d'},
 'suites': [{'path': 'src/m32FictionalEventManualWorkshop.test.tsx',
             'step': 35,
             'step_name': 'Frontend tests',
             'passed': 67},
            {'path': 'src/m32FictionalEventNotebook.test.tsx',
             'step': 35,
             'step_name': 'Frontend tests',
             'passed': 96}],
 'chromium': {'step': 44, 'vite': 119, 'precompiled': 119},
 'source_fixture_only': True,
 'individual_test_attestation': False,
 'runtime_admission': False,
 'native_writer_proven': False,
 'operator_acceptance': False}


def qualification_054(checklist, matrix=None):
    """Return the attested source and fixture scope, or None for an open row."""
    def need(condition, reason):
        if not condition:
            raise ValueError("STOP M32-054 closure " + reason)

    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(item for item in matrix["rows"] if item["id"] == "M32-054")
    closed = re.search(r"(?ms)^- \[x\] \*\*M32-054\*\*.*?(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    opened = "- [ ] **M32-054**" in checklist
    need(opened != bool(closed), "checkbox")
    record = row.get("m32_054_event_qualification")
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
        "STEP=35 SUCCESS (96 + 67 cas)", "STEP=44 SUCCESS (119/119 × 2)",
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
