# PR #35 Stage24 — recherche NFC des précisions approximatives fictives (30/11/2026)

SOURCE_ONLY_CANDIDATE_UNQUALIFIED ; NO_SEMANTIC_EQUIVALENCE ; NO_RUNTIME_ADMISSION. Parent a8a1678e9cf502464dfce189a08a1ad5e43ce939, #449 CI #46308217893 SUCCESS HEAD exact da6bfbcc252e6fdb1dcccfc6fd43e5290c888fa0, postmain #46352999517 SUCCESS exact main job #141630543647 ; suite explorateur 44/44 steps 35 et 45, logs agrégés non nominatifs ; Chromium 114/114 deux fois. Stage23 pagination, Stage24 NFC libellés et types qualifiés dans leur périmètre, 84/84 dispositions de chemin source-only, 21/83 checklist.

Ancien HEAD #35 41ce7b915e76d22785d53d7fffe288d113dd0bf5. Assertions historiques lues dans tools/test_m3_2_chronology_navigation_reference.py : test_text_search_scans_raw_approximate_window, test_text_search_not_hidden_date_comparison, test_canonical_search_in_window_end_and_precision. Aucun import, aucune exécution historique.

Décision TARGETED_MODERN_NFC_APPROXIMATE_PRECISION_SEARCH : étendre la comparaison de présentation NFC/minuscules/NFC au seul precision_text existant des ancres approximate. Afficher la précision littérale dans la ligne, échappée par React ; aucune modification des identités, révisions, libellés originaux, graphe ou données. Pas de suppression d'accents, pas de NFKC, pas de date inférée, pas de recherche par nom de calendrier ni référence de révision dans ce texte. Validation complète avant filtrage, témoins et sélections préservés, combinaison avec les filtres existants. Référence https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Global_Objects/String/normalize.

Six tests Vitest candidats dans src/m32SyntheticEventExplorer.test.tsx :
- finds canonical approximate precision in both Unicode representations
- preserves literal precision and refuses accent stripping
- intersects precision search with status time kind and exact revision
- does not search calendars revisions or inferred dates as precision
- keeps the active witness and global refusal when precision hides anchors
- renders original approximate precision as escaped text

Les anciennes bornes de fenêtres temporelles distinctes ne sont pas présentes dans la projection actuelle ; aucune équivalence déclarée. Calendrier historique ID vs nom moderne, ensembles de statuts, curseurs restent ouverts. Composant non monté en production ; aucun changement SQLite, Tauri IPC, writer, migrations, données opérateur ou runtime admis. M32-007 [ ] ; M32-050 [ ] ; M32-078 [ ] ; #35/#215 DRAFT NON_ADMITTED. Tous STOP maintenus. CI Windows HEAD exact puis postmain indépendante obligatoires ; aucun test local attesté. PRODUCT_FIRST_PARALLEL_SAFETY.
