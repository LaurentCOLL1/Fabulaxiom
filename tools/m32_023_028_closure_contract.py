"""M32-023 / M32-028. Separate Windows fixtures and RAM actor observations."""
import json

from m32_024_029_closure_contract import verify_fixture_evidence


EXPECTED = json.loads(r'''{
    "M32-023": {
        "proof": {
            "scope": "R6_SINGLE_RAM_OWNER_GENERATION_AND_SEPARATE_COOPERATIVE_FIXTURES_ONLY",
            "date": "2026-12-24",
            "workflow_date": "2026-12-24",
            "workflow_event": "push",
            "sha": "38ce3074e95915ddaa10e7a9aeacfe3ce7093c74",
            "run": 51536710402,
            "job": 159275621150,
            "step": 55,
            "step_name": "Rust tests from lockfile",
            "journal_comment": 8031006180,
            "cases": [
                {
                    "step": 55,
                    "name": "m32_p2b_fixture_chronology_actor::tests::p2b_two_clients_serialize_v7_fixture_without_total_order",
                    "path": "src-tauri/src/m32_p2b_fixture_chronology_actor.rs",
                    "blob": "9588ee57197aeb5f5392f391f3fb1032f822427a"
                },
                {
                    "step": 55,
                    "name": "m32_p2b_fixture_chronology_actor::tests::p2b_actor_shutdown_and_drop_revoke_cloned_clients",
                    "path": "src-tauri/src/m32_p2b_fixture_chronology_actor.rs",
                    "blob": "9588ee57197aeb5f5392f391f3fb1032f822427a"
                },
                {
                    "step": 55,
                    "name": "m32_sqlite_vfs_preopen_tests::d2_p1_disposable_session::m32_d2_p1_cooperative_owner_delegated_fileid_wal_shm_positive_is_not_admission",
                    "path": "src-tauri/src/m32_sqlite_vfs_preopen_tests.rs",
                    "blob": "0447dfe43f40a7ce3da1eb0ff6e206e154fc86a5"
                },
                {
                    "step": 55,
                    "name": "m32_p1_integrated_prefix_tests::m32_p1_prefix_unclaimed_or_destroyed_mutex_never_attests_previous_owner",
                    "path": "src-tauri/src/m32_p1_integrated_prefix_tests.rs",
                    "blob": "e6e690e19a8031b701195510d25674f20a83ad24"
                }
            ],
            "observed_in_log": "ok",
            "disposable_only": true,
            "separate_fixtures": true,
            "live_profile_verified": false,
            "writer_admission": false,
            "runtime_admission": false,
            "operator_acceptance": false,
            "confirmation": {
                "head": "234f13d939021ca28239a2fdb3ec188b2bd1bb7b",
                "run": 51537761753,
                "job": 159279056221,
                "step": 55,
                "unchanged_blobs": true,
                "all_named_cases_passed": true
            },
            "connections_per_actor": 1,
            "generation_renewal_ram_only": true,
            "cooperative_mutex_only": true,
            "dacl_applied": false,
            "integrated_writer_proven": false,
            "global_r6_proven": false
        },
        "gate": "REQUIRES_INDEPENDENT_R1_G2_PROOFS",
        "evidence": "R6_SINGLE_RAM_OWNER_GENERATION_AND_SEPARATE_COOPERATIVE_FIXTURES_ONLY EVENT=push SHA=38ce3074e95915ddaa10e7a9aeacfe3ce7093c74 RUN=#51536710402 JOB=#159275621150 STEP=55 SUCCESS NAMED_CASES=4 JOURNAL=#8031006180 NO_RUNTIME_ADMISSION"
    },
    "M32-028": {
        "proof": {
            "scope": "R8_REGISTERED_WIN32_VFS_LIFETIME_AND_RAM_SHUTDOWN_ONLY",
            "date": "2026-12-24",
            "workflow_date": "2026-12-24",
            "workflow_event": "push",
            "sha": "38ce3074e95915ddaa10e7a9aeacfe3ce7093c74",
            "run": 51536710402,
            "job": 159275621150,
            "step": 55,
            "step_name": "Rust tests from lockfile",
            "journal_comment": 8031006180,
            "cases": [
                {
                    "step": 55,
                    "name": "m32_r4_registered_owned_shm_vfs_disposable_tests::r4_registered_owner_shm_runs_normal_wal_sql_only_on_disposable_fixture",
                    "path": "src-tauri/src/m32_r4_registered_owned_shm_vfs_disposable_tests.rs",
                    "blob": "9189c8c50b4e474e3be8afa0df8896bd33221a51"
                },
                {
                    "step": 55,
                    "name": "m32_r4_registered_owned_shm_vfs_disposable_tests::r4_delegated_main_and_wal_native_handle_faults_close_and_veto",
                    "path": "src-tauri/src/m32_r4_registered_owned_shm_vfs_disposable_tests.rs",
                    "blob": "9189c8c50b4e474e3be8afa0df8896bd33221a51"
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
                },
                {
                    "step": 55,
                    "name": "m32_p2_fixture_chronology_service::tests::p2_preopened_fixture_service_rolls_back_failed_batch_and_refuses_cycle",
                    "path": "src-tauri/src/m32_p2_fixture_chronology_service.rs",
                    "blob": "ae300f7ed73a2d85f9d568637f2d4ab52cfd6d95"
                }
            ],
            "observed_in_log": "ok",
            "disposable_only": true,
            "separate_fixtures": true,
            "live_profile_verified": false,
            "writer_admission": false,
            "runtime_admission": false,
            "operator_acceptance": false,
            "confirmation": {
                "head": "234f13d939021ca28239a2fdb3ec188b2bd1bb7b",
                "run": 51537761753,
                "job": 159279056221,
                "step": 55,
                "unchanged_blobs": true,
                "all_named_cases_passed": true
            },
            "queue_capacity": 8,
            "observed_stock_win32_only": true,
            "arbitrary_method_tables_proven": false,
            "all_shutdown_races_proven": false,
            "leak_freedom_proven": false,
            "global_r8_proven": false
        },
        "gate": "REQUIRES_INDEPENDENT_R1_G2_PROOFS",
        "evidence": "R8_REGISTERED_WIN32_VFS_LIFETIME_AND_RAM_SHUTDOWN_ONLY EVENT=push SHA=38ce3074e95915ddaa10e7a9aeacfe3ce7093c74 RUN=#51536710402 JOB=#159275621150 STEP=55 SUCCESS NAMED_CASES=5 JOURNAL=#8031006180 NO_RUNTIME_ADMISSION"
    }
}''')


def qualification_lifetime(checklist, task, matrix=None):
    return verify_fixture_evidence(checklist, task, matrix, EXPECTED[task], "lifetime_qualification")
