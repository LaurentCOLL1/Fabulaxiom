# PR #35 Stage23 — décision ciblée de pagination fictive moderne (29/11/2026)

SOURCE_ONLY_CANDIDATE_UNQUALIFIED ; NO_SEMANTIC_EQUIVALENCE ; NO_RUNTIME_ADMISSION. Parent 914f1dab0e1e0322de29e15ebbc69bf5acffee15, #446 postmain #46231170371 SUCCESS exact main, job #141247071271, test #49 ok et Chromium 114/114 deux fois. 84/84 dispositions de chemin qualifiées dans leur périmètre source-only, 21/83 checklist. Ancien HEAD #35 41ce7b915e76d22785d53d7fffe288d113dd0bf5.

Relecture du fichier historique tools/test_m3_2_chronology_pagination_reference.py (26 méthodes nominales ; assertions ci-dessous lues, aucun import ni exécution). Comparaison avec src/M32SyntheticEventExplorer.tsx et src/M32ChronologyPreview.tsx au parent exact.

| Besoin historique ciblé | Décision moderne candidate |
| --- | --- |
| test_source_insertion_order_not_world_time : liste a,b,c,d | Garder tri scalaire d'ID, pas ordre d'insertion ni inférence monde. Refus de reproduire cet ordre historique. |
| test_513_anchors_use_multiple_pages_not_stage22_hard_veto : 513 IDs uniques, dernier a512 | Garder borne de sécurité 512 ; refus avant filtrage même si une seule ligne correspond. Ne pas élargir pour copier Stage23. |
| test_stale_cursor_rejected_when_snapshot_changes et test_cursor_does_not_claim_authentication_or_editing | Aucun curseur fingerprint historique introduit ; modèle actuel page numérique de présentation, pas autorité. Besoin de reprise inter-snapshot distinct et non couvert. |
| test_snapshot_never_mutated_by_paging : repr inchangé | Témoin moderne ciblé de non-mutation et de couverture des IDs sur fixture inventée. |

Trois tests Vitest candidats ajoutés dans src/m32SyntheticEventExplorer.test.tsx : 
- covers each fictional ID exactly once across all bounded pages even after input reversal
- keeps the modern 512-anchor ceiling and refuses 513 before exposing any page
- keeps a fictional world witness stable across page changes without a cursor

KEEP_MODERN_BOUNDED_ID_PAGING_NO_LEGACY_CURSOR : non-rejeu ciblé pour ces besoins de présentation ; aucun remplacement global, aucune parité d'assertions, autres besoins Stage23 et 19 autres paires encore ouverts. Pas de modification du moteur React, du runtime, de SQLite, IPC, writer ou de données opérateur. M32-007 [ ] ; M32-050 [ ] ; M32-078 [ ] ; #35/#215 DRAFT NON_ADMITTED. Nouvelle CI exacte et postmain obligatoires ; aucun test local attesté. PRODUCT_FIRST_PARALLEL_SAFETY ; tous STOP maintenus.
