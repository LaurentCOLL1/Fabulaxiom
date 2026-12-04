# Stage20/21 — quatre tests de régression fictifs candidats (04/12/2026)

SOURCE_ONLY_CANDIDATE_UNQUALIFIED. NO_SEMANTIC_EQUIVALENCE. NO_RUNTIME_ADMISSION.
Parent main 67344b4104a340b0b4aa376333c192d4ee8f45de ; #467 CI #47397279802 PASS HEAD 8a1654c13b0274f5dc95f28ff44b2bb91f18f18e ; postmain #47404598014 PASS exact main job #145291666196 (92 SUCCESS / 1 SKIP PR-only). #38 #7421387575. #35/#215 DRAFT NON_ADMITTED.

Matrice historique de référence : M3_2_PR35_STAGE20_21_NOMINAL_CONSOLIDATION_20261204.md (22 T / 14 D / 14 P). Aucune reclassification acquise avant CI exacte et postmain indépendante. Pas d'exécution des scripts historiques.

| Test moderne candidat | Besoin P historique ciblé | Assertions |
|---|---|---|
| Stage21 exact dates in the same fictional calendar remain incomparable | test_exact_labels_never_imply_order_even_in_same_calendar | deux sens, incomparable, témoin vide, bytes inchangés |
| Stage21 exact dates in distinct fictional calendars remain incomparable | test_different_fictional_calendars_not_compared_without_links | deux sens, incomparable, témoin vide, bytes inchangés |
| Stage20/21 corrected fictional anchor never inherits revoked precedence | test_new_unconnected_anchor_does_not_gain_precedences ; test_unrelated_events_remain_unordered | refus current et baseline inchangée, révocation explicite, historique intact, deux sens sans témoin |
| Stage20 two successive RAM corrections retain each historical revision | test_replacement_chain_preserves_every_historic_revision | trois IDs distincts, deux statuts historiques, révisions et liens d'audit motivés, snapshots antérieurs inchangés, pas de G3 |

Ajouts exclusivement tests : src/m32WorldOrderComparison.test.tsx et src/m32ManualChronologyLab.test.tsx. CI : ajout final d'une étape de vérification JSON ciblée, quatre noms exacts et fichiers attendus, refus d'échec, doublon, fichier inattendu ou absence. Aucun contrôle antérieur retiré ou assoupli. Compteur frontend attendu 781, Chromium attendu 119/119 x2 (inchangé). Aucun résultat revendiqué avant exécution.

Objectif après preuve : cinq P potentiellement rapprochés, 27 T / 14 D / 9 P, sous réserve de réconciliation du périmètre. La chaîne de motifs d'audit RAM ne constitue pas l'exposition des motifs de filiation via inspection. Aucune commande de retrait ni portage historique ; divergences de contrats maintenues. M32-007/050/078 [ ], 21/83, M32-075 [x] scoped. M3.2 IN_PROGRESS_NOT_ACCEPTED. Tous STOP maintenus. PRODUCT_FIRST_PARALLEL_SAFETY.
