# Stage20/21 — sept frontières résiduelles fictives (05/12/2026)

SOURCE_ONLY_CANDIDATE_UNQUALIFIED ; NO_SEMANTIC_EQUIVALENCE ; NO_RUNTIME_ADMISSION.
Parent #471 MERGED CI #47494248837 PASS HEAD fef7b26e09211e46d7b0111d7c1fc21a361a779b job #145593667396 ; postmain #47496164968 PASS exact main a0dc78e0b2d6ea7e2e75724d0d598ff0ccbae38d job #145599644031 ; 94 SUCCESS/1 SKIP PR-only, étapes 31/32/33/90/91 PASS, 783 frontend, Chromium 119/119 x2. #38 #7434677869 ; échecs #47493335194/#47370711799 conservés. #35 HEAD 41ce7b915e76d22785d53d7fffe288d113dd0bf5 non exécuté.

Sept cas historiques restants : les cinq retraits portent sur propose_withdrawal et ses effets, inexistants dans l'atelier moderne. Deux cas de filiation attendent des motifs structurés et IDs d'événement absents de l'inspection moderne. La correction RAM motivée reste distincte, déjà qualifiée par le témoin Stage20 à deux corrections. Pas de nouvelle commande, pas de dérivation de texte d'audit, pas de fabrication d'identifiants.

| Cas historique | Nouveau témoin candidat exact dans src/m32AnchorHistoryDetail.test.tsx | Disposition D conditionnelle |
| --- | --- | --- |
| test_withdrawal_does_not_delete_original | P3 residual withdrawal reads original historical anchor without deletion | Consultation d'ancre déjà revoked, aucune mutation |
| test_withdrawal_appends_event_without_deleting_anchor | P3 residual withdrawal evidence does not append an event | Preuve explicite, aucun événement créé |
| test_old_anchor_missing_is_refused | P3 residual withdrawal refuses absent anchor | Refus de preuve absente, pas API mutation |
| test_withdrawal_cannot_be_repeated | P3 residual withdrawal refuses duplicate evidence | Refus doublon de preuve, pas retrait répété |
| test_anchor_with_historical_precedence_cannot_be_withdrawn | P3 residual withdrawal preserves revoked precedence without inferring withdrawal | Relation révoquée conservée, lien actif invalide refusé, pas règle mutation historique |
| test_replacement_status_and_history_are_preserved | P3 residual replacement preserves statuses but has no reason field | Statuts/IDs fournis, motif non exposé dans la vue |
| test_multistep_lineage_exposes_all_human_reasons | P3 residual multistep lineage exposes ids without event ids or motives | Filiation partielle/complète par IDs, aucune invention |

Candidats non exécutés au checkpoint. Nouvelle étape CI exige 7 noms exacts, un fichier exact, zéro échec ; 790 frontend attendus, Chromium 119/119 x2 attendu. 28 T/15 D/7 P intégrés, objectif conditionnel 28 T/22 D/0 P uniquement après CI PR et postmain, revue de disposition et réconciliation documentaire ; D n'est ni parité ni validation d'une fonctionnalité manquante. Les quatre REVIEW #215 et autres chemins historiques #35 restent à traiter. M32-007/050/078 [ ], 21/83 ; M32-075 [x] scoped. M3.2 IN_PROGRESS_NOT_ACCEPTED, PRODUCT_FIRST_PARALLEL_SAFETY. Tous STOP maintenus. Lots groupés conformément à la directive du 05/12, aucun allègement des tests.
