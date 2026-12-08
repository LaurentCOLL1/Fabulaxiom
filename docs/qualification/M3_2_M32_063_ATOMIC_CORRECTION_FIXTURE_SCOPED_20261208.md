# M32-063 — atomicité métier et refus de répétition (fixtures SQLite uniquement)

08/12/2026 — audit de main 047d274524d49c72edee6732cc810640e468d3e6, postmain #47971957612 SUCCESS, job #147159965833 step 55 Rust tests from lockfile. #482 postmain journal #7505974077. Aucun accès à un fichier opérateur.

## Critère et périmètre
BEGIN IMMEDIATE / commit / rollback, corrections sans effet supplémentaire lors d'un doublon refusé, aucun succès partiel après erreur. Périmètre source et fixtures de chronologie P2/P2e ; ni writer réel ni admission Windows, ni atomicité native main/WAL/SHM ou crash recovery. L'idempotence de résultat métier signifie ici refus de la répétition sans duplication de décision ; aucune promesse de réponse SUCCESS identique, d'exactly-once distribué ou de reprise après perte d'acquittement.

## Source relue au SHA exact
- src-tauri/src/m32_p2_fixture_chronology_service.rs (blob 1d7c4d0423cf55bdcc52dd1b2c4a73ceb652f62d) : correct_precedence_atomically démarre TransactionBehavior::Immediate ; stage_atomic_correction écrit décision puis reformulation ; commit seulement après les deux succès, propagation d'erreur et rollback de la transaction abandonnée. La prévisualisation rollback explicitement. Les overlays ultérieurs non admis ne sont pas assimilés à P2e.
- src-tauri/src/m32_p2b_fixture_chronology_actor.rs (blob 9c2fa77968026ddd0ee1d3d32134eb4381db437a) : une commande atomique, erreur de domaine distincte, worker fixture propriétaire.
- src-tauri/src/m32_manual_chronology.rs (blob c5542fed19b338752563f144a9484a34f9f79688) : supersede_anchor_atomically utilise une transaction distincte (DEFERRED par défaut, ne pas annoncer IMMEDIATE partout) ; création + décision indivisibles ; décisions historiques conservées, répétition rejetée.
- src-tauri/sql/m3_2_active_precedence_candidate.sql (blob 4cec6e522c93f1be2605d1fc4040e58f58a29c9b) : unicité de la relation révoquée, trigger refusant doublon actif, lien étranger, cycle, ancre retirée ; reformulations immuables.
- docs/qualification/M3_2_P2E_ATOMIC_CHRONOLOGY_CORRECTION_FIXTURE_20261104.md (blob 927cc422c4e6eb0000f8ca078a6f954f51a76f2d) : historique P2e, ne pas hériter son ancienne CI.

## Neuf tests nominatifs observés ok dans le job exact #147159965833 step 55

| Cas exact | Conclusion |
| --- | --- |
| m32_manual_chronology::tests::atomic_anchor_supersession_updates_current_selection_not_original | ok |
| m32_manual_chronology::tests::explicit_precedence_revocation_keeps_old_authored_edge | ok |
| m32_manual_chronology::tests::failed_atomic_supersession_rolls_back_new_anchor_across_universes | ok |
| m32_p2_fixture_chronology_service::tests::p2_preopened_fixture_service_rolls_back_failed_batch_and_refuses_cycle | ok |
| m32_p2_fixture_chronology_service::tests::p2c_preopened_fixture_revoke_is_append_only_scoped_and_idempotently_refused | ok |
| m32_p2_fixture_chronology_service::tests::p2e_atomic_correction_commits_both_assertions_once_with_history | ok |
| m32_p2_fixture_chronology_service::tests::p2e_atomic_correction_rolls_back_decision_on_cycle_or_wrong_scope | ok |
| m32_p2b_fixture_chronology_actor::tests::p2d_actor_serialized_restatement_preserves_original_and_refuses_duplicates | ok |
| m32_p2b_fixture_chronology_actor::tests::p2e_actor_atomic_correction_is_single_command_and_failure_is_non_destructive | ok |

Logs : https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/47971957612/job/147159965833 . Les deux insertions P2e sont validées ensemble, l'échec laisse zéro décision et zéro reformulation, l'ancienne relation reste active ; erreur cycle, univers étranger, révision absente. La répétition est refusée par les contrôles d'unicité ; pas d'attestation d'un replay distribué. La correction d'ancre conserve l'original et le refus interunivers annule l'ancre nouvellement créée. Le client de fixture reçoit une erreur et non un succès partiel.

## Décision proposée
CANDIDATE_CLOSED_SCOPED pour atomicité métier des opérations décrites et refus sans duplication, sur SQLite fictif préouvert. Aucun nouveau test fonctionnel, aucune modification du moteur. Toute extension aux autres couches, concurrence adversariale, crash, persistance complète ou reprise IPC relève de preuves indépendantes ; M32-014/017/018/019/020/023/024/025/026/064/068/084/087/089 restent ouvertes. M3.2 IN_PROGRESS_NOT_ACCEPTED ; PRODUCT_FIRST_PARALLEL_SAFETY ; Writer/R1–R9 NOT_PROVEN ; P4 STOP ; G2B NOT_ACCEPTED ; G2C NOT_AUTHORIZED ; G3 STOP_UNAVAILABLE ; PENDING_EXTERNAL_ATTESTATION(21/3/2), prospective NOT_STARTED ; R2 STOP, R3 partiel, D3c conception, D3b-4/5, D3b-5 STOP ; main/WAL/SHM, live SQLite WAL-index et ABA NOT_PROVEN ; glib #160 OPEN_NOT_REMEDIATED. STOP v6/v7, M:\Fabulaxiom, Greenfield, backups, IPC writer, 007, Hello, recovery. Nouvelle CI HEAD exacte et postmain indépendante obligatoires.
