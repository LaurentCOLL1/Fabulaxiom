# M32-080 — prévention des cycles et conflits déterministes (fixtures)

10/12/2026 — #487 fusionnée, main aac28e38cfef709e5b3b74c7d0b145df53597904, postmain #48471695702 SUCCESS push exact SHA, job #148897245790, étapes 55 et 36 SUCCESS ; #38 #7588487410 (M32-062 31e scoped qualifiée) ; revue #38 #7588523843.

## Périmètre
Cycles directs/transitifs, auto-liens, doublons et opposition avant/après refusés ; annulation et état conservé. Précédences révoquées exclues ; chaîne active la plus courte stable à la borne du graphe fictif. Sources et fixtures SQLite/Rust jetables et comparaison React synthétique non montée uniquement. Pas de preuve runtime, writer natif, persistance/restart, bornes temporelles impossibles ou affichage complet des conflits (M32-058 reste ouverte).

## Sources exactes
- src-tauri/src/m32_manual_chronology.rs : c5542fed19b338752563f144a9484a34f9f79688
- src-tauri/src/world_time_schema_tests.rs : 0b964445de7e414642954e5300d6fd4a97ba71ab
- src-tauri/src/m32_p2b_fixture_chronology_actor.rs : 9c2fa77968026ddd0ee1d3d32134eb4381db437a
- src/m32WorldOrderBoundaries.test.tsx : 5d3e4955c807e59cd7bc90dc3edb8d52c6f21d3d
- src/M32WorldOrderComparison.tsx : db2a1e47ef7081343da6e2301cd7ffe4670526b5

## Étape 55 — cinq cas Rust existants observés ok
- m32_manual_chronology::tests::only_human_precedence_orders_events_and_cycles_are_rejected
- m32_manual_chronology::tests::recursive_chain_cycles_duplicates_self_and_legacy_backdoors_fail
- m32_manual_chronology::tests::successor_active_graph_rejects_raw_cycles_and_duplicates
- world_time_schema_tests::before_after_cycles_and_self_edges_fail_without_changing_history
- m32_p2b_fixture_chronology_actor::tests::p2b_actor_failed_relation_rolls_back_and_refuses_cycle_and_foreign_world

## Étape 36 — cinq cas Vitest nominatifs observés M32_NAMED_VITEST_CASE_PASS
src/m32WorldOrderBoundaries.test.tsx :
- accepts the exact 512-anchor/2048-edge limit and stable shortest witness
- refuses 2049 relations even when overflow is only historical
- refuses 513 anchors or 2049 narration entries with no partial display
- fails closed on a cycle anywhere in the full allowed graph, even for same-ID
- ignores a revoked back-edge at the exact relation cap without changing history

Logs https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/48471695702/job/148897245790. Les observations historiques de suite/cas restent partielles, sans promotion rétroactive. Aucun nouveau test fonctionnel.

## Décision proposée
M32-080_DETERMINISTIC_GRAPH_REFUSAL_FIXTURE_SCOPED ; SOURCE_AND_FIXTURE_ONLY ; BOUNDED_SYNTHETIC_WITNESS_ONLY ; NO_RUNTIME_ADMISSION ; NEW_HEAD_CI_AND_POSTMAIN_REQUIRED. 31/73 main qualifié ; 32/72 seulement candidat. M3.2 IN_PROGRESS_NOT_ACCEPTED ; PRODUCT_FIRST_PARALLEL_SAFETY ; Writer/R1–R9 NOT_PROVEN ; P4 STOP ; G2B NOT_ACCEPTED ; G2C NOT_AUTHORIZED ; G3 STOP_UNAVAILABLE ; PENDING_EXTERNAL_ATTESTATION(21/3/2), prospective NOT_STARTED ; R2 STOP, R3 partiel, D3c conception, D3b-4/5, D3b-5 STOP ; main/WAL/SHM, live SQLite WAL-index et ABA NOT_PROVEN ; glib #160 OPEN_NOT_REMEDIATED. STOP v6/v7, M:\Fabulaxiom, Greenfield, backups, IPC writer, 007, Hello, recovery. #35/#215 DRAFT NON_ADMITTED. FUTURE_POSTMAIN_REQUIRED.
