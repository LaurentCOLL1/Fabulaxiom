"""Scoped security fixes only. Operator screenshots are recorded evidence, not live API access."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
MATRIX = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"
OBSERVED_SHA = "9a5b1ecebf67f5da45d60510010d7282eff3a928"
RUN, JOB = 50114959245, 154521545975
PROOFS = {
    "M32-092": ("VITE_LAUNCH_EDITOR_ALERTS_2_TO_9_FIXED_ONLY", list(range(2, 10)), 69,
                "M3.2 Vite 8.1.7 and Rolldown 1.1.7 security lock contract (10 refusals)"),
    "M32-093": ("GLIB_ALERT_1_FIXED_GRAPH_ONLY", [1], 58,
                "M3.2 Linux Rust selected GLib/GTK advisory exposure audit (no Linux build)"),
}


def qualification_security(checklist, task, matrix=None):
    """Fail closed on mismatched scope, exact CI provenance or screenshot claims."""
    def need(condition, reason):
        if not condition:
            raise ValueError("STOP " + task + " closure " + reason)

    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    row = next(item for item in matrix["rows"] if item["id"] == task)
    checked = re.search(r"(?ms)^- \[x\] \*\*" + task + r"\*\*.*?(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    opened = f"- [ ] **{task}**" in checklist
    need(opened != bool(checked), "checkbox")
    record = row.get("security_closure_scope")
    if opened:
        need(row["status"] == "OPEN_NOT_ACCEPTED" and row["evidence"] == "NONE_ACCEPTED" and record is None,
             "premature proof")
        return None

    scope, alerts, step, name = PROOFS[task]
    expected = dict(date="2026-12-17", scope=scope, postmain_sha=OBSERVED_SHA,
                    postmain_run=RUN, postmain_job=JOB, step=step, step_name=name,
                    operator_screenshot_journal=7814756586, security_issue_journal=7814757525,
                    fixed_alerts=alerts, remaining_open_alert=10, scanner_directly_accessed=False,
                    linux_build_performed=False, linux_distribution_authorized=False,
                    runtime_admission=False, writer_admission=False)
    need(record == expected and row["status"] == "CLOSED_SCOPED"
         and row["gate"] == "RUNTIME_NOT_ADMITTED", "exact evidence")
    tokens = (scope, OBSERVED_SHA, f"#{RUN}", f"#{JOB}", f"STEP={step} SUCCESS",
              "OPERATOR_SCREENSHOTS_FIXED_ALERTS=" + ",".join(map(str, alerts)),
              "#7814756586", "#7814757525", "COOKIE_10_OPEN", "NO_RUNTIME_ADMISSION")
    need(all(t in row["evidence"] and t in checked.group(0) for t in tokens), "evidence tokens")
    proof, observed = row["proof_audit"], row["workflow_step_audit"]
    need(proof["record_review_date"] == observed["step_review_date"] == record["date"]
         and proof["workflow_run_date"] == record["date"]
         and proof["workflow_head_sha"] == OBSERVED_SHA and proof["workflow_run_id"] == RUN
         and proof["workflow_event"] == "push" and proof["workflow_attempt"] == 1
         and proof["execution_scope"] == scope
         and proof["workflow_result"] == "COMPLETED_SUCCESS_WORKFLOW_ONLY"
         and proof["individual_test_step_result"] is None
         and proof["operator_runtime_acceptance"] is False
         and observed["job_id"] == JOB and observed["step_number"] == step
         and observed["step_name"] == name
         and observed["step_conclusion"] == "SUCCESS_OBSERVED_IN_TERMINAL_JOB"
         and observed["CI_step_does_not_equal_individual_test_assertion"] is True
         and observed["Windows_operator_workflow_admission"] is False, "CI provenance")
    return record
