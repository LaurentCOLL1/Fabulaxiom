# PR #35 Stage24 — multisélection des types temporels fictifs (29/11/2026)

SOURCE_ONLY_CANDIDATE_UNQUALIFIED ; NO_SEMANTIC_EQUIVALENCE ; NO_RUNTIME_ADMISSION. Parent de6e1c11c2129ba0570fa46edea358d61c522915, #448 CI #46259486273 SUCCESS HEAD exact 60f61098cf4f42a15f205ce1765d730bdaf1bf78, postmain #46297255085 SUCCESS exact main job #141453925346 ; suite explorateur 37/37 steps 35 et 45, logs agrégés non nominatifs ; Chromium 114/114 deux fois. Stage23 pagination et Stage24 NFC qualifiées dans leur périmètre, 84/84 dispositions de chemin source-only, 21/83 checklist.

Ancien HEAD #35 41ce7b915e76d22785d53d7fffe288d113dd0bf5. Assertions historiques lues dans tools/test_m3_2_chronology_navigation_reference.py : test_filter_exact_time_kind_only, test_filter_multiple_time_kinds, test_combined_filters. Aucun import, aucune exécution historique.

Décision TARGETED_MODERN_FICTIONAL_TIME_KIND_MULTI_FILTER : quatre types existants exact/approximate/relative/unknown ; tous cochés initialement, sélection vide = zéro ligne, doublons et valeurs invalides refusés. Intersection avec statut, révision exacte et recherche NFC des libellés ; validation complète du graphe avant filtrage, témoins et sélections préservés, tri scalaire ID et pagination bornée conservés. Les contrôles natifs React checked/onChange mettent à jour un tableau sans mutation et réinitialisent la page ; référence https://react.dev/reference/react-dom/components/input. Aucun ordre temporel inféré, aucun nouveau type de date, aucun changement des données.

Sept tests Vitest candidats dans src/m32SyntheticEventExplorer.test.tsx :
- defaults to all four fictional time kinds without altering existing pages
- filters multiple time kinds in deterministic ID order
- treats an empty time-kind selection as no rows while preserving the witness
- intersects time kind with status revision and canonical label search
- refuses invalid duplicate sparse and oversized time-kind filters
- refuses a hidden foreign Universe and preserves the original graph
- renders four accessible checked time-kind controls

Le calendrier historique utilise un identifiant alors que le modèle fictif moderne expose un nom ; aucune équivalence déclarée. Les recherches fenêtre/précision, les ensembles de statuts et les curseurs restent ouverts. Le composant reste non monté en production ; aucun changement SQLite, Tauri IPC, writer, migrations, données opérateur ou runtime admis. M32-007 [ ] ; M32-050 [ ] ; M32-078 [ ] ; #35/#215 DRAFT NON_ADMITTED. Tous STOP maintenus. CI Windows HEAD exact puis postmain indépendante obligatoires ; aucun test local attesté. PRODUCT_FIRST_PARALLEL_SAFETY.
