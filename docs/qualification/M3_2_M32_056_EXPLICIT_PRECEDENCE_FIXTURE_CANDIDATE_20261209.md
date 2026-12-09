# M32-056 — création de précédences explicites sur fixtures

09/12/2026 — #485 fusionnée, main e3534040b6a2bd6018ef9bd288d2ed20f0e9f0c9, postmain #48335847699 SUCCESS event push exact SHA, job #148416555430 étape 55 Rust tests from lockfile SUCCESS ; #38 #7557429634. M32-057 29e scoped qualifiée. Revue M32-056 #38 #7557454936.

## Critère et périmètre
IDs exacts de même Universe ; limites de portée, erreurs déterministes, pas d'ordre global inventé. Périmètre strict : relations orientées before/after sur fixtures préouvertes ou RAM. Erreurs SQL/Domain observées, pas de garantie de message UI stable ni de bornage de requête runtime. Aucun writer ni IPC admis.

## Sources relues au SHA exact
- src-tauri/src/m32_manual_chronology.rs blob c5542fed19b338752563f144a9484a34f9f79688 : create_precedence INSERT paramétré, before/after explicites ; liste limitée à l'univers et tri par ID, pas ordre chronologique inféré.
- src-tauri/src/m32_p2_fixture_chronology_service.rs blob 1d7c4d0423cf55bdcc52dd1b2c4a73ceb652f62d : transaction IMMEDIATE et commit ; erreurs SQL et rollback.
- src-tauri/src/m32_p2b_fixture_chronology_actor.rs blob 9c2fa77968026ddd0ee1d3d32134eb4381db437a : acteur de fixture, refus Domain, instantanés inchangés, deux romans d'un même univers et ancre incomparable.
- src-tauri/sql/m3_1_world_time_v7_candidate.sql blob 248bfabe27d1c409d258d5d654e891e453886197 : FK composites de même univers, auto-lien refusé, paire unique, motif non vide, révision source du même univers, garde récursive de cycle ABORT. Chaînes d'erreur SQL vérifiées en source uniquement.

## Sept cas nominatifs existants observés ok
- m32_manual_chronology::tests::only_human_precedence_orders_events_and_cycles_are_rejected
- m32_manual_chronology::tests::strict_guards_refuse_foreign_universe_and_ambiguous_dates
- m32_p2_fixture_chronology_service::tests::p2_preopened_fixture_service_preserves_historical_source_and_partial_order
- m32_p2_fixture_chronology_service::tests::p2_preopened_fixture_service_rolls_back_failed_batch_and_refuses_cycle
- m32_p2b_fixture_chronology_actor::tests::p2b_two_clients_serialize_v7_fixture_without_total_order
- m32_p2b_fixture_chronology_actor::tests::p2b_actor_failed_relation_rolls_back_and_refuses_cycle_and_foreign_world
- m32_p2b_fixture_chronology_actor::tests::p2n_two_novels_historical_sources_make_one_partial_world_order

Logs https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/48335847699/job/148416555430 .
Aucun nouveau test fonctionnel. Pas de preuve d'action UI inverse, messages UI stables, bornage runtime, persistance/restart, writer natif ni recette opérateur. M32-058 reste ouverte (témoins directs et bornes impossibles non prouvés).

## Décision proposée
M32-056_EXPLICIT_PRECEDENCE_FIXTURE_SCOPED ; SOURCE_AND_FIXTURE_ONLY ; SQL_DOMAIN_ERROR_CLASSES_ONLY ; NO_RUNTIME_ADMISSION ; NEW_HEAD_CI_AND_POSTMAIN_REQUIRED. 29/75 main qualifié ; 30/74 seulement candidat. M3.2 IN_PROGRESS_NOT_ACCEPTED ; PRODUCT_FIRST_PARALLEL_SAFETY ; Writer/R1–R9 NOT_PROVEN ; P4 STOP ; G2B NOT_ACCEPTED ; G2C NOT_AUTHORIZED ; G3 STOP_UNAVAILABLE ; PENDING_EXTERNAL_ATTESTATION(21/3/2), prospective NOT_STARTED ; R2 STOP, R3 partiel, D3c conception, D3b-4/5, D3b-5 STOP ; main/WAL/SHM, live SQLite WAL-index et ABA NOT_PROVEN ; glib #160 OPEN_NOT_REMEDIATED. STOP v6/v7, M:\Fabulaxiom, Greenfield, backups, IPC writer, 007, Hello, recovery. #35/#215 DRAFT NON_ADMITTED. FUTURE_POSTMAIN_REQUIRED. Aucun polling.
