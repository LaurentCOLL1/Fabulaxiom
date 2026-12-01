# PR #35 Stage24 — filtre du nom de calendrier fictif (01/12/2026)

SOURCE_ONLY_CANDIDATE_UNQUALIFIED ; NO_SEMANTIC_EQUIVALENCE ; NO_RUNTIME_ADMISSION.

Parent ba64c0f6af43737b3f15c03fe50794437d61ad1d, #451 CI #46575995911 SUCCESS HEAD exact ff1394c27063101c72ee4384dd7fdca008c72a94 job #142398492339 ; postmain #46671779432 SUCCESS exact main job #142728664018 ; suite explorateur 56/56 steps 35 et 45, logs agrégés non nominatifs ; Chromium fictif 114/114 deux fois sur chaque CI. #38 #7318187562. Échecs #46503616008 et #46519239201 conservés.

Ancien HEAD #35 41ce7b915e76d22785d53d7fffe288d113dd0bf5 : test_filter_calendar_is_exact_not_inferred lu en source, aucun import ni replay. Stage24 ancien filtre calendar_id ; projection moderne ne contient que calendar_name, aucune identité authentifiée, aucune équivalence globale.

TARGETED_MODERN_EXACT_CALENDAR_DISPLAY_NAME : filtre de présentation exact, sans NFC, casefold, trim, inférence, jointure ou ID inventé. Nom vide = tous les calendriers et ancres sans calendrier. Noms distincts de la projection fictive validée, choix bornés et scalaires ; recherche textuelle inchangée. Validation du graphe complet avant filtrage des lignes ; témoins, sélections et compteurs préservés ; texte échappé React. Six Vitest candidats, aucun test local attesté. Identité calendar_id et fenêtres temporelles distinctes restent non prouvées. M32-007/050/078 [ ] ; 21/83 ; #35/#215 DRAFT NON_ADMITTED ; tous STOP maintenus. PRODUCT_FIRST_PARALLEL_SAFETY.
