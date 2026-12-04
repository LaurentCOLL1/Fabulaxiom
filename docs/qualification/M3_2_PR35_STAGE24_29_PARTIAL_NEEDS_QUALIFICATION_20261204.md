# Stage24/29 — réconciliation des cinq besoins partiels (04/12/2026)

SOURCE_ONLY_CANDIDATE_UNQUALIFIED pour cette réconciliation documentaire ; les preuves d'exécution antérieures sont qualifiées uniquement dans leur périmètre fictif moderne. NO_SEMANTIC_EQUIVALENCE ; NO_RUNTIME_ADMISSION.

Parent main 10b83516976fef04fc7dbb39bab3da79ef09cc00. #35 HEAD historique 41ce7b915e76d22785d53d7fffe288d113dd0bf5, lecture source seulement. Aucune exécution Python historique.

| Besoin historique | Disposition moderne qualifiée | Preuve |
| --- | --- | --- |
| test_filter_replaced_only | Filiation explicite, sans inférence ; chaîne fournie complète/incomplète distinguée | #463 suite agrégée 9/9 ; #464 affichage 3/3 agrégé et Chromium 118 |
| test_filter_withdrawn_only | Motif littéral fourni, preuve absente distinguée ; pas de confusion avec révocation de précédence | #463 suite agrégée 9/9 ; #464 affichage 3/3 agrégé et Chromium 118–119 |
| test_navigation_cross_page_cursor_points_to_selected_id | Navigation numérique filtrée vers sélection, sans curseur | #461 Chromium 115–116 |
| test_second_anchor_on_third_page | Localisation et saut de la deuxième sélection sur troisième page | #461 Chromium 115 |
| test_same_page_both_selection_locations | Deux localisateurs indépendants, positions explicites et réinitialisation | #461 Chromium 116–117 |

#461 source CI #47137112900 HEAD e3e09a97f51a09ba56d2244496da09d19e1c2288 job #144362132260 ; postmain #47148067243 SHA c3b2d731fe5c80ee2b1a79a90c53beb479ad1752 job #144401527506 ; cas 115–117 PASS nominatifs dans les deux modes, 117/117 chacun.
#463 source CI #47199321467 HEAD 906908386e8cdc7c76e39338efa6728615ada8ca job #144586210555 ; postmain #47202192048 SHA 6c34ed3e4d2d4c4395c5cdc9464ca17fb769727b job #144596559540 ; 9/9 agrégé.
#464 source CI #47208286775 HEAD 6c65e26a80976974df1fd08fb4d427a2a60131de job #144618472327 ; postmain #47263653964 SHA 10b83516976fef04fc7dbb39bab3da79ef09cc00 job #144808941141 ; cas 118–119 PASS nominatifs dans les deux modes dev_loopback et precompiled_strict_CSP, 119/119 chacun ; 777/777 frontend, 9/9 projection et 3/3 affichage agrégés, 106/106 explorateur ; 30 blobs fictifs exacts, inline script denied PASS. Postmain 92 étapes SUCCESS, 1 SKIP PR-only. CI #47198413569, #47204959112, #47207310514 FAILURE conservées. #38 #7400775094/#7401030660.

Consolidations historiques conservées : Stage24 50 (24 T, 24 D, 2 P), Stage25 26 (16 T, 10 D), Stage29 34 (10 T, 21 D, 3 P). Total 110 (50 T, 55 D, 5 P initiaux). Les cinq P disposent maintenant de témoins modernes qualifiés dans le contrat fictif, pas de réécriture rétroactive de leur classification historique. Aucun reste P identifié dans ces trois inventaires, ce qui ne clôt pas toutes les paires de #35. Les 84 dispositions par chemin ne sont pas une preuve d'équivalence. Autres paires à examiner, en priorité projection/supersession, puis quatre REVIEW de #215 ; aucun script historique exécuté.

M32-007/050/078 [ ] ; 104 tâches identifiées : 21 clôturées, 83 encore ouvertes ; M3.2 IN_PROGRESS_NOT_ACCEPTED ; #35/#215 DRAFT NON_ADMITTED. Toutes les interdictions STOP restent actives ; PRODUCT_FIRST_PARALLEL_SAFETY. Cette PR documentaire doit elle-même passer sa CI exacte et sa postmain.
