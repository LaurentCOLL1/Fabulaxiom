"""M32-009 / M32-010 / M32-021 / M32-022 / M32-084. Independent, test-only Windows observations."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
MATRIX = ROOT / "docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json"
EXPECTED = json.loads(r'''{
    "M32-009": {
        "proof": {
            "scope": "R1_HOSTED_NEW_FILE_PRINCIPAL_ONLY",
            "date": "2026-12-25",
            "workflow_date": "2026-12-25",
            "workflow_event": "pull_request",
            "sha": "cdae380f32690c726f93c2699204291d5e3a2f1f",
            "run": 51839152667,
            "job": 160265628943,
            "step": 55,
            "step_name": "Rust tests from lockfile",
            "journal_comment": 8076552379,
            "cases": [
                {
                    "topic": "hosted_new_file_owner",
                    "step": 55,
                    "name": "m32_p1_integrated_prefix_tests::m32_p1_prefix_fresh_claim_fileid_still_stops_before_sqlite",
                    "path": "src-tauri/src/m32_p1_integrated_prefix_tests.rs",
                    "blob": "24f651aff24e2f5b0a3162fb8e18545b5bbc0347"
                }
            ],
            "observed_in_log": "ok",
            "marker": "M32_009_HOSTED_NEW_FILE_DACL_R2_STOP_PASS",
            "disposable_only": true,
            "hosted_process_token": true,
            "process_session_checked": true,
            "integrity_sid_stable": true,
            "protected_file_dacl_verified": true,
            "existing_profile_refused_before_create": true,
            "foreign_principal_cases_synthetic": true,
            "cooperative_same_sid_only": true,
            "hostile_same_sid_isolation_proven": false,
            "live_profile_verified": false,
            "operator_identity_proven": false,
            "global_r1_proven": false,
            "sqlite_openers": 0,
            "writer_stop": true,
            "writer_admission": false,
            "runtime_admission": false,
            "operator_acceptance": false
        },
        "gate": "REQUIRES_INDEPENDENT_R1_G2_PROOFS",
        "evidence": "R1_HOSTED_NEW_FILE_PRINCIPAL_ONLY EVENT=pull_request SHA=cdae380f32690c726f93c2699204291d5e3a2f1f RUN=#51839152667 JOB=#160265628943 STEP=55 SUCCESS NAMED_CASES=1 JOURNAL=#8076552379 NO_RUNTIME_ADMISSION"
    },
    "M32-010": {
        "proof": {
            "scope": "R1_WINDOWS_FIXTURE_OWNER_DACL_AND_SESSION_REFUSALS_ONLY",
            "date": "2026-12-24",
            "workflow_date": "2026-12-23",
            "workflow_event": "pull_request",
            "sha": "11256b731f1b717310d0e5b0259767f64d98d3ea",
            "run": 51462103879,
            "job": 159029769552,
            "step": 55,
            "step_name": "Rust tests from lockfile",
            "journal_comment": 8022201595,
            "cases": [
                {
                    "topic": "owner_dacl",
                    "step": 55,
                    "name": "m32_p1_integrated_prefix_tests::m32_p1_prefix_unclaimed_or_destroyed_mutex_never_attests_previous_owner",
                    "path": "src-tauri/src/m32_p1_integrated_prefix_tests.rs",
                    "blob": "e6e690e19a8031b701195510d25674f20a83ad24"
                }
            ],
            "observed_in_log": "ok",
            "disposable_only": true,
            "live_profile_verified": false,
            "writer_admission": false,
            "runtime_admission": false,
            "operator_acceptance": false,
            "synthetic_security_descriptors": true,
            "acl_applied": false,
            "win32_mutex_collision": true,
            "global_r1_proven": false
        },
        "gate": "REQUIRES_INDEPENDENT_R1_G2_PROOFS",
        "evidence": "R1_WINDOWS_FIXTURE_OWNER_DACL_AND_SESSION_REFUSALS_ONLY EVENT=pull_request SHA=11256b731f1b717310d0e5b0259767f64d98d3ea RUN=#51462103879 JOB=#159029769552 STEP=55 SUCCESS NAMED_CASES=1 JOURNAL=#8022201595 NO_RUNTIME_ADMISSION"
    },
    "M32-021": {
        "proof": {
            "scope": "R5_PROFILE_AND_NAMED_LINEAGE_REFUSALS_SYNTHETIC_RAM_ONLY",
            "date": "2026-12-25",
            "workflow_date": "2026-12-25",
            "workflow_event": "pull_request",
            "sha": "76abaa4b8396143533c4832ec3a920ab0894676b",
            "run": 51770012505,
            "job": 160044852879,
            "step": 85,
            "step_name": "M3.2 TEST-ONLY borrowed nonmigrating query-only RAM owner 13 Rust cases",
            "journal_comment": 8066929011,
            "cases": [
                {
                    "topic": "ram_lineage",
                    "step": 85,
                    "name": "m32_preopened_query_only_toy::m32_r5_intact_ram_database_requires_independent_profile_and_lineage",
                    "path": "src-tauri/src/m32_preopened_query_only_toy.rs",
                    "blob": "18a15e4f79fdde9f0ffe4243dd5b885e003ddf1c"
                }
            ],
            "observed_in_log": "ok",
            "fictional_versions": [
                3,
                6,
                7
            ],
            "ordinary_reader_versions": [
                6,
                7
            ],
            "scenario_labels_from_source": [
                "baseline",
                "schema owner",
                "ambiguous version",
                "migration view",
                "origin without key",
                "owner",
                "profile",
                "database id",
                "event key",
                "lineage",
                "missing step",
                "orphan",
                "foreign keys disabled",
                "unknown journal"
            ],
            "controls": 3,
            "refused_despite_integrity_ok": 39,
            "individually_logged_scenarios": false,
            "disposable_only": true,
            "live_profile_verified": false,
            "real_history_authenticated": false,
            "durable_identity_proven": false,
            "real_journal_proven": false,
            "global_r5_proven": false,
            "writer_admission": false,
            "runtime_admission": false,
            "operator_acceptance": false
        },
        "gate": "REQUIRES_INDEPENDENT_R1_G2_PROOFS",
        "evidence": "R5_PROFILE_AND_NAMED_LINEAGE_REFUSALS_SYNTHETIC_RAM_ONLY EVENT=pull_request SHA=76abaa4b8396143533c4832ec3a920ab0894676b RUN=#51770012505 JOB=#160044852879 STEP=85 SUCCESS NAMED_CASES=1 JOURNAL=#8066929011 NO_RUNTIME_ADMISSION"
    },
    "M32-022": {
        "proof": {
            "scope": "R5_DISPOSABLE_PREOPEN_REFUSAL_ONLY",
            "date": "2026-12-27",
            "workflow_date": "2026-12-27",
            "workflow_event": "pull_request",
            "sha": "cdce59750464d495ed18ff00a6513467a504edfd",
            "run": 52084723575,
            "job": 161049468784,
            "step": 75,
            "step_name": "M3.2 Win32 read-only source lease toy adversarial qualification",
            "journal_comment": 8116787642,
            "cases": [
                {
                    "topic": "interrupted_journal_and_truncated_wal",
                    "step": 75,
                    "name": "test_hot_journal_sentinel_refused_before_sqlite",
                    "path": "tools/test_m3_2_g3_win_read_lease_toy.py",
                    "blob": "d21d66e9d160afd8da73948e23f2cb21ed4a0b4d"
                },
                {
                    "topic": "held_file_identity",
                    "step": 55,
                    "name": "m32_r2_held_parent_chain_tests::m32_p1_r2_pinned_chain_refuses_unexpected_sidecar_without_editing_it",
                    "path": "src-tauri/src/m32_r2_held_parent_chain_tests.rs",
                    "blob": "3bbef36be5ba9695005523a7722690ec5f8a8bde"
                },
                {
                    "topic": "foreign_schema_key_and_version",
                    "step": 85,
                    "name": "m32_preopened_query_only_toy::toy_08_unexpected_attached_ram_schema_stops",
                    "path": "src-tauri/src/m32_preopened_query_only_toy.rs",
                    "blob": "18a15e4f79fdde9f0ffe4243dd5b885e003ddf1c"
                },
                {
                    "topic": "missing_migration",
                    "step": 85,
                    "name": "m32_preopened_query_only_toy::toy_09_missing_version_row_stops",
                    "path": "src-tauri/src/m32_preopened_query_only_toy.rs",
                    "blob": "18a15e4f79fdde9f0ffe4243dd5b885e003ddf1c"
                }
            ],
            "observed_in_log": "ok",
            "marker": "M32_022_HOT_JOURNAL_AND_TRUNCATED_WAL_REFUSED_BEFORE_OPEN_PASS",
            "guard_blob": "f3f71e694038c9abe64e0ea40b7cb1c1866274a4",
            "disposable_only": true,
            "hot_journal_refused_before_open": true,
            "truncated_wal_refused_before_open": true,
            "ambiguous_inspection_refused": true,
            "unknown_attachment_refused": true,
            "missing_migration_refused": true,
            "version_and_key_mismatch_refused": true,
            "writer_stop": true,
            "sqlite_reopen_after_interruption": false,
            "recovery_executed": false,
            "live_wal_proven": false,
            "global_r5_proven": false,
            "live_profile_verified": false,
            "writer_admission": false,
            "runtime_admission": false,
            "operator_acceptance": false
        },
        "gate": "REQUIRES_INDEPENDENT_R1_G2_PROOFS",
        "evidence": "R5_DISPOSABLE_PREOPEN_REFUSAL_ONLY EVENT=pull_request SHA=cdce59750464d495ed18ff00a6513467a504edfd RUN=#52084723575 JOB=#161049468784 STEP=75 SUCCESS NAMED_CASES=4 JOURNAL=#8116787642 NO_RUNTIME_ADMISSION"
    },
    "M32-084": {
        "proof": {
            "scope": "WINDOWS_NEGATIVE_FILE_AND_RIGHTS_TESTS_DISPOSABLE_ONLY",
            "date": "2026-12-24",
            "workflow_date": "2026-12-23",
            "workflow_event": "push",
            "sha": "6e4e316b4e1f2e084f38b8756ea5052e6247b658",
            "run": 51461321883,
            "job": 159027133227,
            "step": 55,
            "step_name": "Rust tests from lockfile",
            "journal_comment": 8022183094,
            "cases": [
                {
                    "topic": "toctou",
                    "step": 55,
                    "name": "m32_r23_sqlite_handle_boundary_tests::m32_r23_controlled_swap_after_precheck_vetoes_real_sqlite_handle",
                    "path": "src-tauri/src/m32_r23_sqlite_handle_boundary_tests.rs",
                    "blob": "4a371ec391e1cda8983505d8bf62c60b5b5d26b6"
                },
                {
                    "topic": "reparse",
                    "step": 55,
                    "name": "m32_r2_held_parent_chain_tests::m32_p1_r2_held_parent_handles_and_main_id_stop_at_unmapped_shm",
                    "path": "src-tauri/src/m32_r2_held_parent_chain_tests.rs",
                    "blob": "a362ca34ffd906a4ac7fc2add780d001437f6483"
                },
                {
                    "topic": "wal_shm",
                    "step": 55,
                    "name": "m32_r4_registered_owned_shm_vfs_disposable_tests::r4_preheld_wal_main_shm_native_identity_triad_aba_poison_disposable",
                    "path": "src-tauri/src/m32_r4_registered_owned_shm_vfs_disposable_tests.rs",
                    "blob": "9189c8c50b4e474e3be8afa0df8896bd33221a51"
                },
                {
                    "topic": "attach",
                    "step": 85,
                    "name": "m32_preopened_query_only_toy::toy_08_unexpected_attached_ram_schema_stops",
                    "path": "src-tauri/src/m32_preopened_query_only_toy.rs",
                    "blob": "994c9bd9d3a2b40fef0030519499d06cb6cbe46a"
                },
                {
                    "topic": "other_process",
                    "step": 55,
                    "name": "m32_r23_sqlite_handle_boundary_tests::m32_r3_other_process_rename_is_refused_before_and_during_sqlite_xopen",
                    "path": "src-tauri/src/m32_r23_sqlite_handle_boundary_tests.rs",
                    "blob": "4a371ec391e1cda8983505d8bf62c60b5b5d26b6"
                },
                {
                    "topic": "tampering",
                    "step": 55,
                    "name": "m32_r23_sqlite_handle_boundary_tests::m32_r23_replaced_main_name_refuses_before_sqlite_open",
                    "path": "src-tauri/src/m32_r23_sqlite_handle_boundary_tests.rs",
                    "blob": "4a371ec391e1cda8983505d8bf62c60b5b5d26b6"
                },
                {
                    "topic": "stale_generation",
                    "step": 55,
                    "name": "m32_p2b_fixture_chronology_actor::tests::p2b_actor_shutdown_and_drop_revoke_cloned_clients",
                    "path": "src-tauri/src/m32_p2b_fixture_chronology_actor.rs",
                    "blob": "9588ee57197aeb5f5392f391f3fb1032f822427a"
                },
                {
                    "topic": "crash",
                    "step": 55,
                    "name": "m32_sqlite_vfs_preopen_tests::d3b_p1_disposable_crash_refusal::m32_d3b_committed_wal_abandoned_mutex_refuses_unattested_reopen",
                    "path": "src-tauri/src/m32_sqlite_vfs_preopen_tests.rs",
                    "blob": "0447dfe43f40a7ce3da1eb0ff6e206e154fc86a5"
                }
            ],
            "observed_in_log": "ok",
            "disposable_only": true,
            "live_profile_verified": false,
            "writer_admission": false,
            "runtime_admission": false,
            "operator_acceptance": false,
            "additional_step": 85,
            "additional_step_name": "M3.2 TEST-ONLY borrowed nonmigrating query-only RAM owner 13 Rust cases",
            "corroborating_pr_541": {
                "head": "11256b731f1b717310d0e5b0259767f64d98d3ea",
                "run": 51462103879,
                "job": 159029769552,
                "rights_case": {
                    "topic": "owner_dacl",
                    "step": 55,
                    "name": "m32_p1_integrated_prefix_tests::m32_p1_prefix_unclaimed_or_destroyed_mutex_never_attests_previous_owner",
                    "path": "src-tauri/src/m32_p1_integrated_prefix_tests.rs",
                    "blob": "e6e690e19a8031b701195510d25674f20a83ad24"
                },
                "all_eight_reconfirmed": true
            },
            "live_wal_index_proven": false,
            "recovery_authorized": false,
            "global_r1_r9_proven": false
        },
        "gate": "RUNTIME_NOT_ADMITTED",
        "evidence": "WINDOWS_NEGATIVE_FILE_AND_RIGHTS_TESTS_DISPOSABLE_ONLY EVENT=push SHA=6e4e316b4e1f2e084f38b8756ea5052e6247b658 RUN=#51461321883 JOB=#159027133227 STEP=55+85 SUCCESS NAMED_CASES=8 JOURNAL=#8022183094 NO_RUNTIME_ADMISSION"
    }
}''')


def qualification_windows(checklist, task, matrix=None):
    """Match the exact task, named log observations and workflow provenance."""
    def need(ok, reason):
        if not ok:
            raise ValueError(f"STOP {task} Windows evidence {reason}")

    expected = EXPECTED[task]
    matrix = json.loads(MATRIX.read_text(encoding="utf-8")) if matrix is None else matrix
    rows = [r for r in matrix["rows"] if r["id"] == task]
    blocks = re.findall(r"(?ms)^- \[([ x])\] \*\*" + re.escape(task)
                        + r"\*\*(.*?)(?=^- \[[ x]\] \*\*M32-|\Z)", checklist)
    need(len(rows) == len(blocks) == 1, "unique task")
    row, (state, block) = rows[0], blocks[0]
    observed = row.get("windows_negative_qualification")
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
    if task == "M32-009":
        need(all(token in block for token in (
            cases[0]["blob"], observed["marker"], "NEW_ONLY", "EXISTING_PROFILE",
            "SID", "session", "intégrité", "DACL protégée", "same-SID coopérative",
            "R2 STOP avant SQLite", "R1 global NON PROVEN")), "missing hosted owner limits")
    if task == "M32-021":
        need(cases[0]["blob"] in block and "39 refus" in block
             and "Historique réel non authentifié" in block, "missing RAM provenance limits")
    if task == "M32-022":
        need(all(token in block for token in (
            observed["guard_blob"], observed["marker"], *(case["blob"] for case in cases),
            "WAL tronqué", "journal de transaction interrompue", "Aucune récupération",
            "WAL actif NON PROVEN/STOP", "R5 global NON PROVEN")), "missing pre-open refusal limits")
    if task == "M32-084":
        supplement = observed["corroborating_pr_541"]
        cases.append(supplement["rights_case"])
        need(all(str(supplement[k]) in block for k in ("head", "run", "job")),
             "missing corroborating workflow")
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
