# PR #35 Stage24 — ensembles de statuts fictifs (30/11/2026)

SOURCE_ONLY_CANDIDATE_UNQUALIFIED ; NO_SEMANTIC_EQUIVALENCE ; NO_RUNTIME_ADMISSION.

Parent a3831fef3a3d333a396d010b838f5cfd4b67e018, #450 CI #46438360337 SUCCESS HEAD exact de43852d68af18d86a95fc732ae95859204cb476, Windows job #141916360166 ; postmain #46456498506 SUCCESS exact main job #141980857265 ; suite explorateur 50/50 steps 35 et 45, logs agrégés non nominatifs ; Chromium fictif 114/114 deux fois sur chaque CI. Registre append-only #38 #7290490387. Protect main ACTIVE strict bypass=[].

Ancien HEAD #35 41ce7b915e76d22785d53d7fffe288d113dd0bf5 : test_filter_multiple_statuses, test_invalid_status_refused, test_duplicate_status_refused lus en source seulement. Aucun import, aucun replay. Statuts modernes current/revoked/superseded, sans équivalence déclarée aux statuts historiques.

Décision TARGETED_MODERN_FICTIONAL_STATUS_SETS : accepter les ensembles explicites bornés et distincts, préserver tous les anciens presets et ajouter les trois combinaisons manquantes au sélecteur. Ensemble vide = aucune ligne, sans perte de sélection, de témoin ni de compteurs globaux. Validation globale avant filtrage des lignes ; refus des statuts inconnus, doublons et tableaux creux. Intersection avec révision exacte, recherche textuelle et types temporels. Aucun changement de graphe ou de runtime.

Six Vitest candidats dans src/m32SyntheticEventExplorer.test.tsx, non exécutés localement. CI Windows HEAD exact et postmain indépendante obligatoires. Stage23 pagination, Stage24 NFC libellés, types et précision approximative qualifiés dans leurs périmètres fictifs. Autres écarts Stage24 (identité calendrier, fenêtres distinctes) ouverts. M32-007/050 [ ] ; M32-078 [ ] ; 21/83 ; #35/#215 DRAFT NON_ADMITTED. Tous STOP maintenus. PRODUCT_FIRST_PARALLEL_SAFETY.
