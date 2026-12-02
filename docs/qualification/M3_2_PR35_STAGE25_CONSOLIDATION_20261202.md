# Stage25 — consolidation nominale des 26 besoins historiques (02/12/2026)

SOURCE_ONLY_CANDIDATE_UNQUALIFIED ; NO_SEMANTIC_EQUIVALENCE ; NO_RUNTIME_ADMISSION.

Parent #458 24ec76e22af561d09e7ff08e4bcad4a50039c806, CI #46969917524 SUCCESS HEAD exact 24a6248adcd09c31437800d2ecf95dce9f70cdc8 job #143781332031 ; postmain #46975929880 SUCCESS SHA exact main job #143803239182 ; 95/95 agrégés steps 35 et 45, 754/754 frontend, 92 étapes SUCCESS, step 34 skipped. #38 #7359502462 #7359511145 #7359830326.

Ancien HEAD #35 41ce7b915e76d22785d53d7fffe288d113dd0bf5 ; script comparison blob 9f6dfd8d09cb4829b6b2ee168f0a1043212d1885 ; test blob 6488ec2fdec95566358e48d0c6ef1ddbb5d7fad7. 26/26 méthodes et assertions inspectées en source, aucun import/replay historique. Modern WorldOrder = src/m32WorldOrderComparison.test.tsx ; Explorer = src/m32SyntheticEventExplorer.test.tsx. Les locators sont des rapprochements de besoins, non des résultats de test individuel ou de parité. T = témoin moderne ciblé ; D = divergence explicite. 16 T / 10 D = 26.

| Test historique | Disposition | Témoin moderne / limite |
| --- | --- | --- |
| `test_explicit_direct_before` | T | WorldOrder: proves direct before with exact authored edge identity |
| `test_explicit_reverse_after` | T | WorldOrder: returns after with the witness still oriented before to after |
| `test_explicit_transitive_before` | T | WorldOrder: proves transitive before with a human edge-by-edge witness |
| `test_active_same_anchor` | T | WorldOrder: identical current ID returns same without invented precedence |
| `test_disconnected_is_incomparable` | T | WorldOrder: declares disconnected events incomparable, never false calendar order |
| `test_fictional_labels_do_not_reorder_explicit_edges` | T | WorldOrder: does not treat fictional labels, identity sort or narration as order |
| `test_distinct_calendars_never_imply_order` | T | WorldOrder: declares disconnected events incomparable, never false calendar order |
| `test_filters_allow_matching_active_exact_pair` | T | Explorer: compares matching exact current anchors without reordering fictional labels (CANDIDAT) |
| `test_literal_filter_matches_both_selected_labels` | T | Explorer: compares matching exact current anchors without reordering fictional labels (CANDIDAT); minuscules modernes, pas de casefold |
| `test_one_filtered_out_anchor_refused` | D | Explorer: preserves explicit comparison when one or both selected anchors become hidden (CANDIDAT); conservation moderne |
| `test_different_calendar_filter_refused` | D | Explorer: preserves explicit comparison when one or both selected anchors become hidden (CANDIDAT); filtre de présentation |
| `test_historical_revision_filter_not_redirected` | T | Explorer: refuses historical selection even if a current namesake is visible (CANDIDAT) |
| `test_replaced_historical_anchor_refused` | T | Explorer: rejects stale historical selected IDs even when filtered out |
| `test_withdrawn_historical_anchor_refused` | T | WorldOrder: never compares a revoked source ID, including with itself |
| `test_status_filter_never_authorizes_replaced_selection` | T | Explorer: refuses historical selection even if a current namesake is visible (CANDIDAT) |
| `test_cross_universe_selection_refused` | D | WorldOrder: refuses a selection not present, blank, or from another Universe; projection mono-univers |
| `test_missing_anchor_selection_refused` | T | WorldOrder: refuses a selection not present, blank, or from another Universe |
| `test_invalid_selection_id_refused` | T | WorldOrder: rejects 257-character selected IDs but permits exactly 256 in fictional data |
| `test_invalid_universe_refused` | T | Explorer: rejects malformed snapshots universe identities and filter objects |
| `test_invalid_snapshot_refused` | D | Explorer: distinguishes empty fictional universe from absence and mismatched input; null explicite |
| `test_invalid_filter_refused` | D | Explorer: rejects malformed snapshots universe identities and filter objects; pas de DTO |
| `test_selection_over_512_items_without_full_panel` | D | Explorer: keeps the modern 512-anchor ceiling and refuses 513 before exposing any page |
| `test_result_independent_of_pagination_width` | D | Explorer: keeps a fictional world witness stable across page changes without a cursor; taille fixe |
| `test_json_flags_are_readonly_and_orders_unavailable` | D | WorldOrder: explicitly denies edit controls and real-data provenance on outputs; pas de comparison_json |
| `test_bad_serialization_object_refused` | D | Pas de sérialiseur public à appeler |
| `test_snapshot_not_mutated_and_output_frozen` | D | WorldOrder: never mutates the submitted synthetic snapshot or its arrays; readonly ≠ gel runtime |

## Décision de portée
KEEP_MODERN_EXPLICIT_SELECTION_WITNESS_NO_FILTER_AUTHORITY : l'ancien compare_filtered_anchors exige les deux ancres actives visibles sous les mêmes filtres ; le moderne valide la sélection explicite sur graphe fictif complet et conserve le témoin même quand les filtres masquent un ou deux événements. Les filtres de présentation ne sont pas un contrôle d'accès. Aucun changement de moteur, aucune admission runtime, aucune parité de DTO/erreurs/JSON/gel. Trois Vitest candidats (matching exact, masquage d'une/deux ancres, sélection historique sans substitution). Stage29 reste à consolider ; les besoins Stage24 filiation/retrait restent ouverts. M32-007/050/078 [ ] ; 21/83 ; #35/#215 DRAFT NON_ADMITTED ; aucun test local attesté, tous STOP maintenus. PRODUCT_FIRST_PARALLEL_SAFETY.

## Échec CI documentaire conservé
CI #46979437551 FAILURE HEAD 53e92e819d5765cbc8a33853a1c441b47657ba5f job #143816034527 step 31 : 4 failures, 1 error (SHA source tronqué et libellé de compteurs incompatible avec contrat). Correction des documents uniquement, aucun affaiblissement des gardes. HEAD #458 exact 24a6248adcd09c31437800d2ecf95dce9f70cdc8 ; #38 #7360249904 corrige les transcriptions précédentes sans les supprimer. Les trois nouveaux Vitest n'ont pas été atteints dans ce run. Nouvelle CI requise.
