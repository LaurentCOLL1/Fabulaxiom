# Stage24 — fenêtres approximatives distinctes (01/12/2026)

SOURCE_ONLY_CANDIDATE_UNQUALIFIED ; NO_SEMANTIC_EQUIVALENCE ; NO_RUNTIME_ADMISSION.
Parent #452 c562f4ce5c313f6306784f1ee2d9c163aa31e0fe, CI #46695820621 SUCCESS HEAD 6fd7e7ac95d1daae50a88cbb94557d39b301a180 job #142815399446 ; postmain #46698610651 SUCCESS SHA exact main job #142825507999 ; 62/62 agrégés steps 35 et 45, Chromium 114/114 deux fois. #38 #7319827411.

Ancien HEAD #35 41ce7b915e76d22785d53d7fffe288d113dd0bf5 : test_text_search_scans_raw_approximate_window, test_canonical_search_in_approximate_window_start, test_canonical_search_in_window_end_and_precision lus en source, aucun replay. TARGETED_MODERN_DISTINCT_APPROXIMATE_WINDOW_TEXT : bornes textuelles optionnelles distinctes, null/absent permis, fin sans début refusée par choix conservateur, maximum 512 UTF-16, Unicode scalaire, seulement approximate ; recherche NFC présentation, pas de parsing, ordre, calendrier ID ou jointure inférés. Six Vitest candidats ; aucun test local attesté. M32-007/050/078 [ ] ; 21/83 ; #35/#215 DRAFT NON_ADMITTED ; tous STOP maintenus. PRODUCT_FIRST_PARALLEL_SAFETY.
