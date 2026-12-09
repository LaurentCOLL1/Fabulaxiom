# M32-057 — révocation et correction non destructives de précédences sur fixtures

09/12/2026 — parent #484 fusionnée, main 6539c6b232c1f4aafb4b46dedd876de618662147, postmain #48192515129 SUCCESS event push exact SHA, job #147923737982, étape 55 Rust tests from lockfile SUCCESS ; #38 #7540258499. M32-055 28e scoped qualifiée. CI #48170461669 FAILURE conservée ; CI corrigée #48176179608 PASS.

## Critère
Lien précédent conservé, révocation datée dans l'histoire, rollback et diff exacts ; pas de suppression en cascade.

## Sources relues au SHA exact
- src-tauri/src/m32_manual_chronology.rs blob c5542fed19b338752563f144a9484a34f9f79688 : decide_precedence insère une décision distincte ; list_precedences conserve l'inventaire historique, list_current_precedence_ids exclut les décisions, list_active_precedence_graph traite le graphe actif.
- src-tauri/src/m32_p2_fixture_chronology_service.rs blob 1d7c4d0423cf55bdcc52dd1b2c4a73ceb652f62d : revoke_precedence transaction IMMEDIATE ; stage_atomic_correction ajoute révocation et nouvelle assertion, correct_precedence_atomically transaction IMMEDIATE et commit conjoint ; preview_atomic_correction calcule active_before/active_after et rollback explicite. P2d refuse les couches ultérieures. Prévisualisation non réservante, pas jeton de confirmation.
- src-tauri/src/m32_p2b_fixture_chronology_actor.rs blob 9c2fa77968026ddd0ee1d3d32134eb4381db437a : commandes et tests sur acteur de fixture préouverte ; aucun IPC runtime.
- src-tauri/sql/m3_2_chronology_decisions_candidate.sql blob 786dc766769467ab6bf3243971855da31ff0dfbd : world_time_precedence_decisions created_at_utc TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP ; motif non vide, décision immutable UPDATE/DELETE refusés, FK RESTRICT, unicité de prior_precedence_id, périmètre et provenance. La date UTC est la date technique de la décision, pas une date fictive ni une horloge certifiée.
- src-tauri/sql/m3_2_active_precedence_candidate.sql blob 4cec6e522c93f1be2605d1fc4040e58f58a29c9b : nouvelle assertion append-only, created_at_utc, FK RESTRICT et triggers d'immuabilité.
- src-tauri/sql/m3_1_world_time_v7_candidate.sql blob 248bfabe27d1c409d258d5d654e891e453886197 : précédences originales immuables UPDATE/DELETE refusés.
- Fixture manuelle RAM v6 + overlays candidats ; fixture service RAM v7 inventée et préouverte uniquement. Aucun fichier opérateur.

## Sept tests nominatifs observés ok dans job #147923737982
- m32_manual_chronology::tests::explicit_precedence_revocation_keeps_old_authored_edge
- m32_manual_chronology::tests::p3av_revoking_one_edge_never_cascades_to_independent_human_relation
- m32_p2_fixture_chronology_service::tests::p2c_preopened_fixture_revoke_is_append_only_scoped_and_idempotently_refused
- m32_p2_fixture_chronology_service::tests::p2e_atomic_correction_commits_both_assertions_once_with_history
- m32_p2_fixture_chronology_service::tests::p2e_atomic_correction_rolls_back_decision_on_cycle_or_wrong_scope
- m32_p2_fixture_chronology_service::tests::p2g_preview_shows_before_after_partial_order_without_persisting
- m32_p2b_fixture_chronology_actor::tests::p2e_actor_atomic_correction_is_single_command_and_failure_is_non_destructive

Logs https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/48192515129/job/147923737982 .
Ancien lien retenu, autre lien indépendant non supprimé, refus doublons/étranger, commit correction conjoint, rollback sur cycle/mauvais scope/source, avant/après identifiants exacts et aperçu non persisté. Date technique de révocation : preuve source SQL, pas un test nominatif spécifique ni une preuve d'affichage UI. Aucun nouveau test fonctionnel nécessaire pour ce périmètre. Ne prouve ni persistance/restart, ni correction de toutes les générations, ni admission writer, ni recette opérateur.

## Décision proposée
M32-057_PRECEDENCE_CORRECTION_FIXTURE_SCOPED ; SOURCE_AND_FIXTURE_ONLY ; REVOCATION_UTC_SOURCE_CONSTRAINT ; NO_RUNTIME_ADMISSION ; NEW_HEAD_CI_AND_POSTMAIN_REQUIRED. 28/76 qualifiées main ; 29/75 seulement candidature après intégration du contrat. M32-052/064/067/068/081/088/089/099 restent ouvertes. M3.2 IN_PROGRESS_NOT_ACCEPTED ; PRODUCT_FIRST_PARALLEL_SAFETY ; Writer/R1–R9 NOT_PROVEN ; P4 STOP ; G2B NOT_ACCEPTED ; G2C NOT_AUTHORIZED ; G3 STOP_UNAVAILABLE ; PENDING_EXTERNAL_ATTESTATION(21/3/2), prospective NOT_STARTED ; R2 STOP, R3 partiel, D3c conception, D3b-4/5, D3b-5 STOP ; main/WAL/SHM, live SQLite WAL-index et ABA NOT_PROVEN ; glib #160 OPEN_NOT_REMEDIATED. STOP v6/v7, M:\Fabulaxiom, Greenfield, backups, IPC writer, 007, Hello, recovery. #35/#215 DRAFT NON_ADMITTED. FUTURE_POSTMAIN_REQUIRED. Aucun polling.
