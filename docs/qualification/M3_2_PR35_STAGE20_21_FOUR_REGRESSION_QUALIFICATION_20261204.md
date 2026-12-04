# Stage20/21 — réconciliation des quatre preuves modernes (04/12/2026)

QUALIFIED_SCOPED_FICTIONAL_WITNESSES ; NO_SEMANTIC_EQUIVALENCE ; NO_RUNTIME_ADMISSION.
#468 MERGED CI #47407711841 job #145302599334 PASS HEAD exact e90816f71f5eb6a3ee2b79461e75ee1e9e95bfbb ; postmain #47417202389 job #145335968127 PASS exact main fbd9c52314fbbdb424a7212776aa2ed27af85e8d. Étape 90 PASS sur les deux jobs, quatre lignes terminales M32_STAGE20_21_NAMED_CASE_PASS, 781/781 frontend, Chromium 119/119 x2. Postmain 93 SUCCESS / 1 SKIP PR-only. #47370711799 FAILURE conservée. Sources historiques #35 HEAD 41ce7b915e76d22785d53d7fffe288d113dd0bf5 non exécutées.

| Besoin historique P | Témoin moderne qualifié (nom exact) | Portée / disposition |
| --- | --- | --- |
| test_exact_labels_never_imply_order_even_in_same_calendar | Stage21 exact dates in the same fictional calendar remain incomparable | T scoped : deux sens, labels 999/001, aucun lien, témoin vide, bytes inchangés |
| test_different_fictional_calendars_not_compared_without_links | Stage21 exact dates in distinct fictional calendars remain incomparable | T scoped : deux calendriers nommés, aucun lien ni conversion, deux sens, bytes inchangés |
| test_new_unconnected_anchor_does_not_gain_precedences | Stage20/21 corrected fictional anchor never inherits revoked precedence | T scoped : ancienne relation révoquée conservée, aucun transfert, refus préalable current, deux sens incomparables |
| test_unrelated_events_remain_unordered | Stage20/21 corrected fictional anchor never inherits revoked precedence | T scoped : aucune relation active ajoutée par correction, pas égalité du snapshot historique |
| test_replacement_chain_preserves_every_historic_revision | Stage20 two successive RAM corrections retain each historical revision | T scoped : trois identités, statuts, provenance, deux liens d'audit motivés, snapshots antérieurs inchangés |

Locateurs exact main : src/m32WorldOrderComparison.test.tsx blob b71b0386cb4237ddfdc34978e169518a6e5f9f93 lignes 467 et 479 ; src/m32ManualChronologyLab.test.tsx blob c520c996c09261bd5198a832fd92c8a12028ffbd lignes 623 et 639. Rapport antérieur M3_2_PR35_STAGE20_21_NOMINAL_CONSOLIDATION_20261204.md conservé comme état daté. Réconciliation candidate : 27 T / 14 D / 9 P, dont seulement ces cinq T disposent ici de quatre nouveaux témoins nominatifs. T ne signifie pas parité historique.

## Neuf P restants
- test_missing_anchor_rejected : contrat d'inspection absent distinct d'une API lineage à sélection.
- test_replacement_status_and_history_are_preserved ; test_multistep_lineage_exposes_all_human_reasons : audit RAM motivé ne prouve pas l'exposition des motifs/IDs événement dans l'inspection.
- test_withdrawal_does_not_delete_original ; test_withdrawal_appends_event_without_deleting_anchor ; test_old_anchor_missing_is_refused ; test_withdrawal_cannot_be_repeated ; test_anchor_with_historical_precedence_cannot_be_withdrawn : API historique de retrait non portée, consultation seulement ; décision explicite à documenter, pas de commande ajoutée.
- test_same_display_event_names_never_join_by_names : correction par identité distincte, témoin combiné à isoler.

## #215 — outil d'inventaire, disposition candidate sans portage
HEAD historique 8203b7323877edc87ffabaad1694c52d2523023d : tools/m32_rust_sqlite_open_inventory.py blob 724cad9eb0112c0982b829961839a6f9d3686686 ; main exact blob 25d9474660cf1dfd35eff9b139014051464d6e42. PATTERNS et texte à partir de class ReviewRequired identiques (trois fonctions). EXPECTED 26→32 chemins, aucun supprimé, six ajoutés ; seul compteur commun modifié m32_sqlite_vfs_preopen_tests.rs (22,0,0,0,0,23,0)→(27,0,0,0,0,28,0). Tests historiques 41/41 noms présents dans 69 actuels (blobs 083b03306a7a0f729eabeb0a13545be6d67774f2 / fad2b32d5a97593ecdb17e7782f0d45f45baf6eb). Postmain #47417202389 job #145335968127 étape 25 SUCCESS, journal Ran 69 tests. Garder outil moderne sans portage : KEEP_CURRENT_SOURCE_ONLY_CANDIDATE. Ce résultat agrégé n'atteste pas chaque ancien test à l'identique ; les quatre REVIEW demeurent non admises, notamment la revue des tests et gardes restantes. Aucun script historique exécuté, aucun writer absent démontré.

M32-007/050/078 [ ], 21/83, M32-075 [x] scoped. #35/#215 DRAFT NON_ADMITTED. M3.2 IN_PROGRESS_NOT_ACCEPTED. Tous STOP maintenus. PRODUCT_FIRST_PARALLEL_SAFETY.
