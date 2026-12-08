# M32-055 — candidature d'édition non destructive d'ancre sur fixtures

08/12/2026 — parent #483 fusionnée, main a833e2743d94cbce9e00b68b83dc1fc4440c7745, postmain #48119051499 SUCCESS event push exact SHA, job #147664336829 (97 SUCCESS / 1 SKIP PR-only), journal #38 #7528871624. M32-063 27e scoped qualifiée. CI initiale #47987720268 FAILURE conservée ; CI corrigée #48105409913 PASS.

## Critère
Supersession ou révision append-only avec motif humain ; ancien objet toujours consultable.

## Sources relues au SHA exact
- src-tauri/src/m32_manual_chronology.rs blob c5542fed19b338752563f144a9484a34f9f79688 : supersede_anchor_atomically insère nouvelle ancre et décision dans la même transaction, propage l'erreur avant commit ; decide_anchor insère une décision distincte avec reason. list_anchors restitue toutes les ancres de l'univers (pas de filtre current), list_current_anchor_ids exclut les ancres ayant une décision, list_anchor_decisions expose prior_id/replacement_id/reason/source_revision_id.
- src-tauri/sql/m3_2_chronology_decisions_candidate.sql blob 786dc766769467ab6bf3243971855da31ff0dfbd : reason NOT NULL CHECK(length(trim(reason))>0), action limitée, remplacement distinct et obligatoire en supersession, FK composite même univers, UNIQUE prior_anchor_id, remplacement actuel, contrôle de révision source ; triggers UPDATE/DELETE refusés pour décisions. Le caractère humain du motif relève de la saisie auteur, pas d'une authentification de son origine par SQLite.
- src-tauri/sql/m3_1_world_time_v7_candidate.sql blob 248bfabe27d1c409d258d5d654e891e453886197 : triggers UPDATE/DELETE refusés pour ancres.
- fixture() utilise Connection::open_in_memory, configure les FK, migrations v6 RAM, schémas candidats appliqués exclusivement à la fixture ; version effective 6. Aucun fichier opérateur.

## Six tests nominatifs observés ok dans job #147664336829
- m32_manual_chronology::tests::atomic_anchor_supersession_updates_current_selection_not_original
- m32_manual_chronology::tests::explicit_anchor_revocation_keeps_immutable_history
- m32_manual_chronology::tests::failed_atomic_supersession_rolls_back_new_anchor_across_universes
- m32_manual_chronology::tests::historical_revision_reference_is_not_current_head_and_obeys_scope
- m32_manual_chronology::tests::decision_validation_rejects_cross_world_missing_and_wrong_actions
- m32_manual_chronology::tests::retired_anchors_cannot_receive_new_edges

Logs : https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/48119051499/job/147664336829 .
La supersession laisse deux ancres dans la liste historique et une seule ancre actuelle, décision reliant old/new ; la révocation conserve l'original, refuse le doublon, UPDATE et DELETE de la décision. Échec cross-Universe : aucune ancre étrangère ni décision ajoutée ; ancre initiale actuelle. Les contraintes de motif non vide et d'immuabilité des ancres sont des preuves source, non des résultats de tests nominatifs spécifiques. Pas de preuve d'édition UI intégrée, persistance/restart, writer, identité auteur ou admission opérateur.

## Décision proposée
M32-055_ATOMIC_ANCHOR_SUPERSESSION_FIXTURE_SCOPED, preuve source/fixtures seulement. CANDIDATE_EVIDENCE_READY ; checklist encore ouverte jusqu'à intégration des contrats existants, CI exacte et postmain indépendante. Aucun nouveau test fonctionnel nécessaire pour ce périmètre si la revue de clôture confirme les preuves. 27/77 qualifiées ; 28e candidate documentaire non cochée. M32-052/064/067/068/081/088/089/099 restent ouvertes. M3.2 IN_PROGRESS_NOT_ACCEPTED ; PRODUCT_FIRST_PARALLEL_SAFETY ; Writer/R1–R9 NOT_PROVEN ; P4 STOP ; G2B NOT_ACCEPTED ; G2C NOT_AUTHORIZED ; G3 STOP_UNAVAILABLE ; PENDING_EXTERNAL_ATTESTATION(21/3/2), prospective NOT_STARTED ; R2 STOP, R3 partiel, D3c conception, D3b-4/5, D3b-5 STOP ; main/WAL/SHM, live SQLite WAL-index et ABA NOT_PROVEN ; glib #160 OPEN_NOT_REMEDIATED. STOP v6/v7, M:\Fabulaxiom, Greenfield, backups, IPC writer, 007, Hello, recovery. #35/#215 DRAFT NON_ADMITTED. FUTURE_POSTMAIN_REQUIRED. Aucun polling.
