# PR #35 Stage24 — recherche canonique des seuls libellés fictifs (29/11/2026)

SOURCE_ONLY_CANDIDATE_UNQUALIFIED ; NO_SEMANTIC_EQUIVALENCE ; NO_RUNTIME_ADMISSION. Parent 09ed4fdccec3391fc226b013d2ba63b87fbcacdf, #447 CI #46238677302 SUCCESS HEAD exact 3478c1da4b3b4a162bfc2b4acc8ed434d8a8dd26, postmain #46241214706 SUCCESS exact main job #141278208993 ; suite explorateur 31/31 steps 35 et 45, logs agrégés et non nominatifs ; Chromium 114/114 deux fois. Stage23 qualifiée dans son périmètre, 84/84 dispositions de chemin source-only, 21/83 checklist.

Ancien HEAD #35 41ce7b915e76d22785d53d7fffe288d113dd0bf5. Relecture source-only de tools/test_m3_2_chronology_navigation_reference.py, notamment test_nfc_query_finds_decomposed_source_label, test_decomposed_query_finds_nfc_source_label, test_unicode_canonical_search_is_case_insensitive, test_canonical_search_never_strips_accents et test_canonical_search_preserves_universe_and_revision. Aucun import, aucune exécution historique.

Décision TARGETED_MODERN_NFC_LABEL_SEARCH_ONLY : normaliser les copies temporaires de la requête et du libellé via NFC, toLowerCase puis NFC. Le terme de recherche ID conserve le comportement préexistant (trim/toLowerCase, sans NFC), sélection et référence de révision restent exactes ; aucune normalisation des valeurs restituées, aucun changement de tri, de bornes, de validation complète du graphe ou de pagination. Pas de NFKC, pas de suppression d'accents, pas de casefold Python intégral. Références publiques : https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Global_Objects/String/normalize et https://www.unicode.org/faq/normalization.html.

Six tests Vitest candidats dans src/m32SyntheticEventExplorer.test.tsx :
- matches a composed query against a decomposed fictional label without rewriting it
- matches a decomposed query against a composed fictional label case-insensitively
- does not strip accents or apply compatibility folding in fictional label search
- keeps canonical-equivalent anchor IDs distinct in the ID search and exact selections
- keeps exact revision IDs and historical status independent of canonical label search
- keeps full graph refusal and the selected witness independent of canonical label search

Les anciennes recherches de fenêtre approximative et de précision, les filtres par calendrier et type temporel, les ensembles de statuts et les curseurs liés au snapshot restent à décider ; aucune équivalence globale revendiquée. Le composant reste non monté en production ; aucun changement SQLite, Tauri IPC, writer, migrations, données opérateur ou runtime admis. M32-007 [ ] ; M32-050 [ ] ; M32-078 [ ] ; #35/#215 DRAFT NON_ADMITTED. Tous STOP maintenus. CI Windows HEAD exact puis postmain indépendante obligatoires ; aucun test local attesté. PRODUCT_FIRST_PARALLEL_SAFETY.
