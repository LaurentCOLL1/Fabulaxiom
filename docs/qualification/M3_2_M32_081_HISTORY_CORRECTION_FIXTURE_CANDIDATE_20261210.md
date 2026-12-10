# M32-081 — révocations, corrections et lecture du passé (fixtures)

10/12/2026 — #489 MERGED ; postmain #48630703795 SUCCESS push exact 1046a77907dfc38895dbb83b8aa5cb6ddafe192c job #149453546853 ; étape 55 SUCCESS ; #38 #7601039657 (M32-082 33e qualifiée) ; revue #38 #7601075706.

## Périmètre
Ancres et précédences historiques conservées après révocation/remplacement ; correction atomique avec ancien lien conservé et HEAD de scène inchangé (r3), refus et rollback cycle, Universe étranger ou révision invalide. Référence historique d'ancre distincte du texte actuel ; lecture exacte d'une citation après changement de HEAD dans une fixture facts distincte (pas une preuve intégrée du parcours chronologique). Pas de montage UI, persistance/restart, writer natif, runtime ou recette opérateur. M32-061/064/083 restent ouvertes.

## Sources exactes
- src-tauri/src/m32_manual_chronology.rs : c5542fed19b338752563f144a9484a34f9f79688
- src-tauri/src/m32_p2_fixture_chronology_service.rs : 1d7c4d0423cf55bdcc52dd1b2c4a73ceb652f62d
- src-tauri/src/facts.rs : dd9eb4ce6312010f150eead9f61e34c82a08f81c

## Étape 55 : sept cas Rust existants observés ok
- m32_manual_chronology::tests::explicit_anchor_revocation_keeps_immutable_history
- m32_manual_chronology::tests::atomic_anchor_supersession_updates_current_selection_not_original
- m32_manual_chronology::tests::explicit_precedence_revocation_keeps_old_authored_edge
- m32_manual_chronology::tests::historical_revision_reference_is_not_current_head_and_obeys_scope
- m32_p2_fixture_chronology_service::tests::p2e_atomic_correction_commits_both_assertions_once_with_history
- m32_p2_fixture_chronology_service::tests::p2e_atomic_correction_rolls_back_decision_on_cycle_or_wrong_scope
- facts::tests::cited_historical_revision_read_is_exact_even_after_head_change

Logs https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/48630703795/job/149453546853. Observations historiques P3bl/P3bm/P3bo et Chromium synthétiques conservées sans promotion rétroactive. Aucun nouveau test fonctionnel.

## Décision proposée
M32-081_HISTORY_CORRECTION_FIXTURE_SCOPED ; SOURCE_AND_FIXTURE_ONLY ; SEPARATE_FACTS_FIXTURE_ONLY ; NO_RUNTIME_ADMISSION ; NEW_HEAD_CI_AND_POSTMAIN_REQUIRED. 33/71 main qualifié, 34/70 candidat. M3.2 IN_PROGRESS_NOT_ACCEPTED ; PRODUCT_FIRST_PARALLEL_SAFETY ; Writer/R1–R9 NOT_PROVEN ; P4 STOP ; G2B NOT_ACCEPTED ; G2C NOT_AUTHORIZED ; G3 STOP_UNAVAILABLE ; PENDING_EXTERNAL_ATTESTATION(21/3/2), prospective NOT_STARTED ; R2 STOP, R3 partiel, D3c conception, D3b-4/5, D3b-5 STOP ; main/WAL/SHM, live SQLite WAL-index et ABA NOT_PROVEN ; glib #160 OPEN_NOT_REMEDIATED. STOP v6/v7, M:\Fabulaxiom, Greenfield, backups, IPC writer, 007, Hello, recovery. #35/#215 DRAFT NON_ADMITTED. FUTURE_POSTMAIN_REQUIRED.
