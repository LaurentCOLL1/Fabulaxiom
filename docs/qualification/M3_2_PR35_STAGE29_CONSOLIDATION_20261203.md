# Stage29 — consolidation nominale des 34 besoins historiques (03/12/2026)

SOURCE_ONLY_CANDIDATE_UNQUALIFIED ; NO_SEMANTIC_EQUIVALENCE ; NO_RUNTIME_ADMISSION.

Parent #459 c3f124b853e637710cab32a7527143ac989c6988, CI #46981882540 SUCCESS HEAD exact 6e3844eaae94ba3e245d8c7b4ef86cb98c3ebbf7 job #143824932797 ; postmain #46984165858 SUCCESS SHA exact main job #143833187345 ; 98/98 agrégés steps 35 et 45, 757/757 frontend, 92 étapes SUCCESS, step 34 skipped. CI #46979437551 FAILURE conservée ; #38 #7360249904 #7360591842 #7362889284.

Ancien HEAD #35 41ce7b915e76d22785d53d7fffe288d113dd0bf5 ; script selection_review blob a6985f28f1f91cd4afc415469ef59c11f867c5c4 ; test blob 86dac0ab3aa3ae3fe524c2d77a406fd1852d2160. 34/34 méthodes et assertions inspectées en source, aucun import/replay historique. Modern Explorer = src/m32SyntheticEventExplorer.test.tsx, Consultation = src/m32ChronologyConsultation.test.tsx, WorldOrder = src/m32WorldOrderComparison.test.tsx. Les locators nominatifs sont des rapprochements de besoins, non des résultats de test individuel ou de parité. T = témoin moderne ciblé ; D = divergence explicite ; P = besoin partiel ouvert. 10 T / 21 D / 3 P = 34.

| Test historique | Disposition | Témoin moderne / limite |
| --- | --- | --- |
| `test_selected_locations_are_source_order_only` | D | Explorer: paginates deterministically over stable IDs; tri scalaire, pas ordinal insertion. |
| `test_navigation_cross_page_cursor_points_to_selected_id` | P | Explorer: keeps explicit cross-page selections and the full witness despite reversed source insertion (CANDIDAT); présence sur page vérifiée, pas de localisateur de saut retourné. |
| `test_first_navigation_page_has_null_cursor` | D | Index numérique zéro, aucun jeton ni propriété navigation_cursor. |
| `test_second_anchor_on_third_page` | P | Explorer: keeps explicit cross-page selections and the full witness despite reversed source insertion (CANDIDAT); page 3 constatée, aucun DTO ordinal local. |
| `test_different_navigation_page_width_changes_locator_not_world_relation` | D | Explorer: keeps a fictional world witness stable across page changes without a cursor; taille fixe huit. |
| `test_same_page_both_selection_locations` | P | Consultation: selects the second ID and obtains a transitive before witness; pas de localisateurs explicites des deux ancres. |
| `test_filtered_active_omits_historical_anchors` | T | Explorer: never returns retired rows in the current-only filter; aucun ordinal historique. |
| `test_filtered_navigation_cursor_resumes_with_exact_filter` | D | Explorer: rederives numeric pages after filter changes without a cursor; aucune reprise sérialisée. |
| `test_text_filter_both_endpoints_and_hidden_intermediate` | T | Explorer: keeps hidden intermediate witness edges and swaps relation without changing numeric pages (CANDIDAT); témoin du graphe complet même intermédiaires masqués. |
| `test_text_filter_hiding_one_selected_endpoint_refused` | D | Explorer: preserves explicit comparison when one or both selected anchors become hidden; Stage25 décision moderne. |
| `test_selection_same_id_has_same_location_and_no_evidence` | T | Consultation: permits same selected identity without fabricated edges; identité/témoin uniquement, pas de DTO localisateur. |
| `test_incomparable_selectors_keep_distinct_locations` | T | Consultation: displays incomparable when no human precedence exists; identités distinctes sans preuve de positions. |
| `test_swapped_selection_changes_witness_relation_not_positions` | T | Explorer: keeps hidden intermediate witness edges and swaps relation without changing numeric pages (CANDIDAT); inversion de relation et conservation de lignes. |
| `test_fictional_labels_cannot_override_human_links` | T | WorldOrder: does not treat fictional labels, identity sort or narration as order. |
| `test_witness_second_page_preserves_locations` | D | Explorer rend le témoin complet; keeps explicit cross-page selections and the full witness despite reversed source insertion (CANDIDAT), aucune page du témoin. |
| `test_witness_back_cursor_preserves_locations` | D | Pas de curseur de témoin précédent/suivant. |
| `test_changed_witness_page_width_invalidates_old_cursor` | D | Pas de taille externe ni jeton de témoin. |
| `test_changed_filters_invalidate_old_witness_cursor` | D | Le filtre moderne conserve le témoin; aucun contexte de curseur. |
| `test_changed_selection_invalidates_witness_cursor` | D | Explorer: keeps hidden intermediate witness edges and swaps relation without changing numeric pages (CANDIDAT); recalcul explicite, aucun jeton. |
| `test_navigation_cursor_stale_on_width_change` | D | Taille fixe, aucun cursor fingerprint. |
| `test_navigation_cursor_stale_on_filter_change` | D | Explorer: rederives numeric pages after filter changes without a cursor. |
| `test_navigation_cursor_stale_on_snapshot_change` | D | Explorer: rederives selected witness against the changed snapshot without stale cursor authority (CANDIDAT); recalcul sur snapshot courant, aucun veto de jeton. |
| `test_outside_universe_endpoint_refused` | D | Consultation: refuses cross-Universe snapshots without leaking any assertions; mono-univers, non filtrage d'un mélange. |
| `test_withdrawn_endpoint_refused` | T | WorldOrder: never compares a revoked source ID, including with itself. |
| `test_replaced_endpoint_refused` | T | Explorer: refuses historical selection even if a current namesake is visible. |
| `test_invalid_navigation_page_sizes_refused` | D | Explorer: rejects nonnumeric cursor-like and unsafe page requests; pas de taille fournie. |
| `test_witness_width_still_validated` | D | Aucune largeur du témoin à valider. |
| `test_large_navigation_across_more_than_512_anchors` | D | Explorer: keeps the modern 512-anchor ceiling and refuses 513 before exposing any page. |
| `test_id_only_output_and_no_edit_control` | D | Explorer expose libellés fictifs et motifs humains; can_write=false, aucun selection_review_json. |
| `test_json_deterministic_and_invalid_object_refused` | D | Explorer: rederives deterministic read-only views without mutating supplied fixtures; aucun sérialiseur historique. |
| `test_frozen_objects_and_input_snapshot_preserved` | D | Consultation: preserves synthetic input arrays and selection object unchanged; readonly ne signifie pas gel runtime. |
| `test_selection_refuses_invalid_id` | T | Consultation: refuses invalid selection side, types and missing members; WorldOrder: refuses a selection not present, blank, or from another Universe. |
| `test_empty_or_wrong_universe_refused` | T | Explorer: rejects malformed snapshots universe identities and filter objects. |
| `test_wrong_snapshot_refused` | D | Explorer: distinguishes empty fictional universe from absence and mismatched input; null explicite moderne. |

## Décision de portée
KEEP_MODERN_FIXED_PAGES_FULL_WITNESS_NO_CURSOR : conserver le tri scalaire, la taille fixe huit, le plafond 512, le témoin complet et la sélection explicite du graphe fictif. Aucun token de navigation, aucun DTO de localisation, aucune promesse de reprise intersession ni équivalence de sérialisation. Les trois P sur les localisateurs (saut interpage, ordinal local, double localisation) restent ouverts pour décision produit distincte ; les deux P Stage24 filiation/retrait restent ouverts. Les trois tests ajoutés sont candidats : pages séparées sur source inversée, intermédiaires masqués et inversion, recalcul sur snapshot changé et refus d'une sélection absente. Aucun changement de moteur, aucun portage Python, aucune admission runtime. Stage24/25/29 = 110 dispositions nominales dont cinq P ; autres paires à consolider. M32-007/050/078 [ ] ; 21/83 ; #35/#215 DRAFT NON_ADMITTED ; aucun test local attesté, tous STOP maintenus. PRODUCT_FIRST_PARALLEL_SAFETY.
