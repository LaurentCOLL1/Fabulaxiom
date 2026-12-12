"""M32-053 calendar creation and readback on disposable fixtures only."""
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "docs/qualification/M3_2_M32_053_CALENDAR_UNIVERSE_FIXTURE_CANDIDATE_20261212.md"
MATRIX = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"

def qualification_053(checklist, matrix=None):
    def need(condition, reason):
        if not condition:
            raise ValueError("STOP M32-053 closure " + reason)
    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(r for r in matrix["rows"] if r["id"] == "M32-053")
    record = row.get("m32_053_calendar_qualification")
    checked = "- [x] **M32-053**" in checklist
    opened = "- [ ] **M32-053**" in checklist
    need(checked != opened, "checkbox")
    if opened:
        need(row["status"] == "OPEN_NOT_ACCEPTED" and row["evidence"] == "NONE_ACCEPTED" and record is None, "premature proof")
        return None
    expected = {
        "scope": "M32-053_CALENDAR_UNIVERSE_FIXTURE_SCOPED",
        "date": "2026-12-12",
        "workflow_date": "2026-12-11",
        "report_blob": "8f53cc31bad02e6d36bad8668ebba1c535cff723",
        "postmain_sha": "d21cc871eb5facdc9a88ec7d2e2e1f0da5a65ed3",
        "postmain_run": 48878765002,
        "postmain_job": 150314420072,
        "step": 55,
        "named_cases": 4,
        "source_fixture_only": True,
        "homonymous_calendars_isolated": True,
        "foreign_calendar_refused": True,
        "exact_reference_and_label_preserved": True,
        "calendar_mapping_proven": False,
        "native_writer_proven": False,
        "journal_comment": 7639811106,
        "runtime_admission": False,
        "operator_acceptance": False,
        "candidate_ci_and_postmain_required": True
    }
    need(row["status"] == "CLOSED_SCOPED" and record == expected, "exact observed evidence")
    raw = REPORT.read_text(encoding="utf-8").encode("utf-8")
    need(hashlib.sha1(("blob %d\0" % len(raw)).encode() + raw).hexdigest() == record["report_blob"], "report blob")
    tokens = (
        record["scope"], record["postmain_sha"], f"#{record['postmain_run']}",
        f"#{record['postmain_job']}", record["report_blob"], f"#{record['journal_comment']}",
        "NO_CALENDAR_MAPPING", "STEP=55 SUCCESS", "4 named Rust cases ok",
    )
    entry = re.search(r"(?ms)^- \[x\] \*\*M32-053\*\*.*?(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    need(entry is not None and all(t in entry.group(0) for t in tokens) and all(t in row["evidence"] for t in tokens), "cross-file proof")
    p, s = row["proof_audit"], row["workflow_step_audit"]
    need(p["workflow_head_sha"] == record["postmain_sha"]
         and p["workflow_run_id"] == record["postmain_run"]
         and p["workflow_event"] == "push"
         and p["workflow_result"] == "COMPLETED_SUCCESS_WORKFLOW_ONLY"
         and p["individual_test_step_result"] is None
         and p["operator_runtime_acceptance"] is False
         and s["job_id"] == record["postmain_job"]
         and s["step_number"] == record["step"]
         and s["step_conclusion"] == "SUCCESS_OBSERVED_IN_TERMINAL_JOB"
         and s["Windows_operator_workflow_admission"] is False, "CI provenance")
    need(p["workflow_run_date"] == record["workflow_date"]
         and p["record_review_date"] == s["step_review_date"] == record["date"]
         and row["gate"] == "RUNTIME_NOT_ADMITTED", "scope and dates")
    return record
