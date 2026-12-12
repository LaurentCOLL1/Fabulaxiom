"""M32-079 temporal evidence on separate synthetic fixtures only."""
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "docs/qualification/M3_2_M32_079_TWO_UNIVERSES_FOUR_KINDS_FIXTURE_CANDIDATE_20261212.md"
MATRIX = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"

def qualification_079(checklist, matrix=None):
    def need(condition, reason):
        if not condition:
            raise ValueError("STOP M32-079 closure " + reason)
    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(r for r in matrix["rows"] if r["id"] == "M32-079")
    record = row.get("m32_079_temporal_qualification")
    checked = "- [x] **M32-079**" in checklist
    opened = "- [ ] **M32-079**" in checklist
    need(checked != opened, "checkbox")
    if opened:
        need(row["status"] == "OPEN_NOT_ACCEPTED" and row["evidence"] == "NONE_ACCEPTED" and record is None, "premature proof")
        return None
    expected = {
        "scope": "M32-079_TWO_UNIVERSES_FOUR_KINDS_FIXTURE_SCOPED",
        "date": "2026-12-12",
        "workflow_date": "2026-12-12",
        "report_blob": "584e3dea4166353d7975e3f7ffd750f6b3b364ec",
        "postmain_sha": "4910cbd85d9fe4be1e1d0bf2bf0fd07e3ed68e3a",
        "postmain_run": 48926174988,
        "postmain_job": 150477098430,
        "step": 55,
        "named_rust": 4,
        "named_vitest_step_36": 2,
        "chromium_step_44": [
            33,
            37,
            86
        ],
        "chromium_passes_each": 2,
        "workshop_suite_step_35": 67,
        "workshop_source_review": [
            45,
            49,
            50,
            65,
            66
        ],
        "workshop_individual_results_attested": False,
        "source_fixture_only": True,
        "universes": 2,
        "novels_per_universe": 2,
        "time_kinds": [
            "exact",
            "approximate",
            "relative",
            "unknown"
        ],
        "no_implicit_conversion": True,
        "calendar_mapping_proven": False,
        "integrated_journey_proven": False,
        "native_writer_proven": False,
        "journal_comment": 7648882951,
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
        "NO_IMPLICIT_CONVERSION", "STEP=55 SUCCESS", "4 named Rust cases ok",
        "STEP=36 SUCCESS", "2 named Vitest cases PASS", "STEP=44 SUCCESS",
        "Chromium 33/37/86 x2", "STEP=35 WORKSHOP_67_SUITE_ONLY",
    )
    entry = re.search(r"(?ms)^- \[x\] \*\*M32-079\*\*.*?(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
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
    need(row["synthetic_suite_observation"]["requirement_acceptance"] is False
         and row["synthetic_named_case_observation"]["requirement_acceptance"] is False
         and row["latest_p3bn_candidate"]["runtime_acceptance"] is False,
         "historical observations must remain separate")
    return record
