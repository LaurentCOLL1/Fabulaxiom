"""M32-024 / M32-029. Independent, test-only Windows observations."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
MATRIX = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"
EXPECTED = json.loads(r'''{
    "M32-024": {
        "proof": {
            "scope": "R6_COOPERATIVE_WINDOWS_AND_RAM_STALE_REFUSAL_ONLY",
            "date": "2026-12-24",
            "workflow_date": "2026-12-24",
            "workflow_event": "push",
            "sha": "201a138f090e716b69e18c131a068e10725a31cd",
            "run": 51519073177,
            "job": 159218292194,
            "step": 55,
            "step_name": "Rust tests from lockfile",
            "journal_comment": 8025088016,
            "cases": [
                {
                    "step": 55,
                    "name": "m32_v7_admission_preflight_tests::m32_s2_a2_two_cooperating_processes_are_not_writer_admission",
                    "path": "src-tauri/src/m32_v7_admission_preflight_tests.rs",
                    "blob": "cc95415f606558ceb9088f2397255c8cf4f9c0b3"
                },
                {
                    "step": 55,
                    "name": "m32_v7_admission_preflight_tests::m32_s2_a2_abandoned_and_precreated_named_object_stop",
                    "path": "src-tauri/src/m32_v7_admission_preflight_tests.rs",
                    "blob": "cc95415f606558ceb9088f2397255c8cf4f9c0b3"
                },
                {
                    "step": 55,
                    "name": "m32_sqlite_vfs_preopen_tests::d2_p1_disposable_session::m32_d2_p1_abandoned_mutex_refuses_before_sqlite_xopen",
                    "path": "src-tauri/src/m32_sqlite_vfs_preopen_tests.rs",
                    "blob": "0447dfe43f40a7ce3da1eb0ff6e206e154fc86a5"
                },
                {
                    "step": 55,
                    "name": "m32_r4_registered_owned_shm_vfs_disposable_tests::r4_two_windows_processes_serialize_wal_writes_on_fresh_owned_shm",
                    "path": "src-tauri/src/m32_r4_registered_owned_shm_vfs_disposable_tests.rs",
                    "blob": "9189c8c50b4e474e3be8afa0df8896bd33221a51"
                },
                {
                    "step": 55,
                    "name": "m32_p2b_fixture_chronology_actor::tests::p2b_actor_shutdown_and_drop_revoke_cloned_clients",
                    "path": "src-tauri/src/m32_p2b_fixture_chronology_actor.rs",
                    "blob": "9588ee57197aeb5f5392f391f3fb1032f822427a"
                }
            ],
            "observed_in_log": "ok",
            "disposable_only": true,
            "live_profile_verified": false,
            "writer_admission": false,
            "runtime_admission": false,
            "operator_acceptance": false,
            "confirmation": {
                "head": "fcd5bb8808f4b1326cb4ce002cb8e2b01427dccc",
                "run": 51519816430,
                "job": 159220722534,
                "step": 55,
                "unchanged_blobs": true,
                "all_named_cases_passed": true
            },
            "cooperative_mutex_only": true,
            "stale_session_ram_only": true,
            "integrated_writer_proven": false,
            "global_r6_proven": false
        },
        "gate": "REQUIRES_INDEPENDENT_R1_G2_PROOFS",
        "evidence": "R6_COOPERATIVE_WINDOWS_AND_RAM_STALE_REFUSAL_ONLY EVENT=push SHA=201a138f090e716b69e18c131a068e10725a31cd RUN=#51519073177 JOB=#159218292194 STEP=55 SUCCESS NAMED_CASES=5 JOURNAL=#8025088016 NO_RUNTIME_ADMISSION"
    },
    "M32-029": {
        "proof": {
            "scope": "R8_P2B_RAM_TYPED_DEADLINE_AND_FAIL_CLOSED_ONLY",
            "date": "2026-12-24",
            "workflow_date": "2026-12-24",
            "workflow_event": "push",
            "sha": "201a138f090e716b69e18c131a068e10725a31cd",
            "run": 51519073177,
            "job": 159218292194,
            "step": 55,
            "step_name": "Rust tests from lockfile",
            "journal_comment": 8025088016,
            "cases": [
                {
                    "step": 55,
                    "name": "m32_p2b_fixture_chronology_actor::tests::p2b_actor_shutdown_and_drop_revoke_cloned_clients",
                    "path": "src-tauri/src/m32_p2b_fixture_chronology_actor.rs",
                    "blob": "9588ee57197aeb5f5392f391f3fb1032f822427a"
                },
                {
                    "step": 55,
                    "name": "m32_p2_fixture_chronology_service::tests::p2_preopened_fixture_service_rolls_back_failed_batch_and_refuses_cycle",
                    "path": "src-tauri/src/m32_p2_fixture_chronology_service.rs",
                    "blob": "ae300f7ed73a2d85f9d568637f2d4ab52cfd6d95"
                },
                {
                    "step": 55,
                    "name": "m32_p2b_fixture_chronology_actor::tests::p2b_actor_rejects_unqualified_v6_and_query_only",
                    "path": "src-tauri/src/m32_p2b_fixture_chronology_actor.rs",
                    "blob": "9588ee57197aeb5f5392f391f3fb1032f822427a"
                }
            ],
            "observed_in_log": "ok",
            "disposable_only": true,
            "live_profile_verified": false,
            "writer_admission": false,
            "runtime_admission": false,
            "operator_acceptance": false,
            "confirmation": {
                "head": "fcd5bb8808f4b1326cb4ce002cb8e2b01427dccc",
                "run": 51519816430,
                "job": 159220722534,
                "step": 55,
                "unchanged_blobs": true,
                "all_named_cases_passed": true
            },
            "queue_capacity": 8,
            "response_budget_seconds": 5,
            "busy_timeout_ms": 0,
            "cooperative_interruption": true,
            "hard_deadline_proven": false,
            "global_r8_proven": false
        },
        "gate": "REQUIRES_INDEPENDENT_R1_G2_PROOFS",
        "evidence": "R8_P2B_RAM_TYPED_DEADLINE_AND_FAIL_CLOSED_ONLY EVENT=push SHA=201a138f090e716b69e18c131a068e10725a31cd RUN=#51519073177 JOB=#159218292194 STEP=55 SUCCESS NAMED_CASES=3 JOURNAL=#8025088016 NO_RUNTIME_ADMISSION"
    }
}''')


def qualification_refusals(checklist, task, matrix=None):
    return verify_fixture_evidence(checklist, task, matrix, EXPECTED[task], "bounded_refusal_qualification")


def verify_fixture_evidence(checklist, task, matrix, expected, field):
    """Match the exact task, named log observations and workflow provenance."""
    def need(ok, reason):
        if not ok:
            raise ValueError(f"STOP {task} Windows evidence {reason}")

    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    rows = [r for r in matrix["rows"] if r["id"] == task]
    blocks = re.findall(r"(?ms)^- \[([ x])\] \*\*" + re.escape(task)
                        + r"\*\*(.*?)(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    need(len(rows) == len(blocks) == 1, "unique task")
    row, (state, block) = rows[0], blocks[0]
    observed = row.get(field)
    need(row["gate"] == expected["gate"], "gate drift")
    if state == " ":
        need(row["status"] == "OPEN_NOT_ACCEPTED" and row["evidence"] == "NONE_ACCEPTED"
             and observed is None, "premature promotion")
        return None

    need(json.dumps(observed, sort_keys=True) == json.dumps(expected["proof"], sort_keys=True),
         "case, blob or scope drift")
    need(row["status"] == "CLOSED_SCOPED" and row["evidence"] == expected["evidence"]
         and block.count(expected["evidence"]) == 1
         and row["verification_target"] == observed["cases"][0]["path"], "scoped evidence")
    cases = list(observed["cases"])
    confirmation = observed["confirmation"]
    need(all(str(confirmation[k]) in block for k in ("head", "run", "job")),
         "missing confirming PR workflow")
    need(all(case["blob"] in block for case in cases), "missing source blob")
    need(all(case["name"].split("::")[-1] in block for case in cases), "missing named case")
    need(all(token in block for token in ("Writer STOP", "FUTURE_POSTMAIN_REQUIRED",
                                          "Aucune admission opérateur")), "limits")
    audit = row["proof_audit"]
    step = row["workflow_step_audit"]
    url = f"https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/{observed['run']}"
    need(audit["record_review_date"] == step["step_review_date"] == observed["date"]
         and audit["workflow_run_date"] == observed["workflow_date"]
         and audit["workflow_head_sha"] == observed["sha"]
         and audit["workflow_run_id"] == observed["run"]
         and audit["workflow_event"] == observed["workflow_event"] and audit["workflow_attempt"] == 1
         and audit["workflow_log_reference"] == url and audit["execution_scope"] == observed["scope"]
         and audit["workflow_result"] == "COMPLETED_SUCCESS_WORKFLOW_ONLY"
         and audit["operator_runtime_acceptance"] is False and audit["individual_test_step_result"] is None
         and step["job_id"] == observed["job"] and step["step_number"] == observed["step"]
         and step["step_name"] == observed["step_name"]
         and step["step_conclusion"] == "SUCCESS_OBSERVED_IN_TERMINAL_JOB"
         and step["step_log_locator"] == f"{url}/job/{observed['job']}#step:{observed['step']}:1"
         and step["Windows_operator_workflow_admission"] is False
         and step["CI_step_does_not_equal_individual_test_assertion"] is True, "workflow attribution")
    return observed
