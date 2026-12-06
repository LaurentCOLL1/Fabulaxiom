# Stage22/26/27/28 — 117 dispositions nominales et dernier P (06/12/2026)

SOURCE_ONLY_CANDIDATE_UNQUALIFIED ; NO_SEMANTIC_EQUIVALENCE ; NO_RUNTIME_ADMISSION.
Parent #475 MERGED main 6b9a1d05ae0732c62ada46398aef8ba4431fc353, source CI #47575262957 PASS exact HEAD 752488a49d7c6f04d597df635bbacbddc7e9eb21 job #145847021875, 97 SUCCESS, 797 frontend, Chromium 119/119 x2, sept cas step93 nominatifs PASS. Postmain #47584462979 initialement IN_PROGRESS, désormais SUCCESS SHA exact 6b9a1d05ae0732c62ada46398aef8ba4431fc353 job #145876158016 (96 SUCCESS / 1 SKIP PR-only), 797 frontend, Chromium 119/119 x2, sept cas step93 nominatifs PASS ; #38 #7448363924. #38 #7447876979 et #7447564909 ; HTTP405 précédent conservé. Ancien HEAD #35 41ce7b915e76d22785d53d7fffe288d113dd0bf5 ; 117 méthodes et assertions relues en texte, aucun import/rejeu historique.

T = rapprochement moderne ciblé, pas identité de DTO/erreurs ni preuve de parité. D = différence de contrat explicite, pas clôture du besoin produit ni équivalence. P = preuve complémentaire. Les sept témoins #475 sont qualifiés dans leur périmètre moderne par CI et postmain exactes ; ce rapport reste candidat. Les six candidats de ce lot sont NON_QUALIFIED ; 803 frontend attendus si CI complète, pas PASS.

## Stage22 — 25 cas, blob test 44f30a03c4fe751513394e1a5f1ab0a1646590cc

| N° | Méthode historique | Disposition | Rapprochement / limite moderne |
| --- | --- | --- | --- |
| 1 | `test_world_only_and_source_insertion_order` | D | Tri ID scalaire, non insertion source |
| 2 | `test_other_universe_restricted` | D | Refus projection multi-Univers au lieu de filtrage |
| 3 | `test_missing_universe_is_empty_not_leaked` | D | Distinction projection vide/absente et Univers incompatible |
| 4 | `test_unknown_universe_id_refused` | T | Preview refuse identité Univers vide |
| 5 | `test_correction_is_historical_without_overwriting_original` | D | Supersession moderne distincte, pas d'event_ids/motifs inventés |
| 6 | `test_retraction_keeps_original_card` | D | Retrait en lecture seule, pas de proposition mutative |
| 7 | `test_multiple_corrections_preserve_all_reasons` | D | Filiation IDs, pas tous motifs de correction |
| 8 | `test_human_precedence_before_after` | T | WorldOrder before/after, paire unique non batch |
| 9 | `test_disconnected_anchors_explicitly_incomparable` | T | WorldOrder incomparable |
| 10 | `test_same_anchor_explicitly_same` | T | WorldOrder same sans arête |
| 11 | `test_world_calendar_labels_not_sorted_or_parsed` | T | Preview labels bruts sans conversion ; ID calendrier distinct |
| 12 | `test_revision_id_kept_not_switched_to_latest` | T | Preview révision historique littérale |
| 13 | `test_narration_reveal_and_editing_not_available` | D | Narration séparée, révélation non renseignée, pas de contrôle d'édition |
| 14 | `test_cross_universe_pair_query_fails_closed` | T | WorldOrder sélection étrangère refusée |
| 15 | `test_withdrawn_pair_query_refused` | T | WorldOrder ancre révoquée refusée |
| 16 | `test_wrong_type_comparisons_refused` | D | Pas API comparaison batch |
| 17 | `test_invalid_comparison_item_shape_refused` | D | Pas DTO de tuples de comparaison |
| 18 | `test_blank_comparison_id_refused` | T | WorldOrder sélection vide refusée |
| 19 | `test_duplicate_pairs_refused` | D | Pas batch ni dédoublonnage de paires |
| 20 | `test_too_many_comparisons_refused` | D | Pas limite historique 128 paires, API absente |
| 21 | `test_too_many_anchors_refused` | T | Preview/Explorer refus 513 ancres |
| 22 | `test_max_anchors_accepted_without_sorting` | D | Borne 512 moderne ; ordre ID différent |
| 23 | `test_payload_json_is_deterministic_and_valid` | D | Pas sérialiseur presentation_json |
| 24 | `test_bad_panel_type_refused` | D | Pas API de sérialisation panel |
| 25 | `test_input_is_immutable_and_output_cards_are_frozen` | D | Non-mutation source, pas gel runtime |

Sous-total 10 T / 15 D / 0 P.

## Stage26 — 32 cas, blob test 11e93ed4e45f5da5f488bb01b21e8eb6e05b49f0

| N° | Méthode historique | Disposition | Rapprochement / limite moderne |
| --- | --- | --- | --- |
| 1 | `test_direct_before_has_original_edge_id` | T | WorldOrder lien direct ID exact |
| 2 | `test_direct_after_uses_forward_world_edge` | T | WorldOrder reverse, #475 orientation exacte |
| 3 | `test_transitive_before_preserves_both_human_links` | T | WorldOrder transitif, #475 chaîne contiguë |
| 4 | `test_transitive_after_preserves_forward_witness` | T | WorldOrder reverse, #475 orientation exacte |
| 5 | `test_ambiguous_equal_hop_path_is_stable_in_source_order` | D | Départage par ID scalaire et non insertion |
| 6 | `test_direct_edge_is_shorter_than_transitive_path` | T | WorldOrder chemin minimal |
| 7 | `test_same_active_id_needs_no_precedence` | T | WorldOrder same sans témoin inventé |
| 8 | `test_incomparable_has_no_invented_witness` | T | WorldOrder incomparable sans chaîne |
| 9 | `test_incomparable_not_claimed_equal_or_impossible` | T | WorldOrder incomparable ≠ identité |
| 10 | `test_calendar_text_does_not_invert_authored_order` | T | WorldOrder libellés sans inversion inférée |
| 11 | `test_different_calendars_do_not_infer_any_witness` | T | Stage21 calendriers distincts sans ordre |
| 12 | `test_status_filter_active_keeps_valid_witness` | T | Explorer statut courant et témoin conservé |
| 13 | `test_text_filter_applies_to_endpoints_only` | T | Explorer intermédiaire masqué, chaîne conservée |
| 14 | `test_intermediate_data_is_id_only_no_label` | T | #475 métadonnées ancre exclues ; motif humain déclaré conservé |
| 15 | `test_filter_excludes_one_endpoint_fail_closed` | D | Filtre de présentation ne retire pas autorité de sélection explicite |
| 16 | `test_cross_universe_endpoint_rejected` | T | WorldOrder sélection étrangère refusée |
| 17 | `test_nonexistent_endpoint_rejected` | T | WorldOrder sélection absente refusée |
| 18 | `test_replaced_anchor_rejected` | T | Explorer sélection historique refusée sans redirection |
| 19 | `test_withdrawn_anchor_rejected` | T | WorldOrder révoqué refusé |
| 20 | `test_same_withdrawn_anchor_rejected` | T | WorldOrder révoqué même ID refusé |
| 21 | `test_invalid_universe_rejected` | T | WorldOrder/Preview Univers invalide refusé |
| 22 | `test_invalid_snapshot_rejected` | T | Explorer projection invalide refusée |
| 23 | `test_invalid_id_type_rejected` | P | Dernier P : six nouveaux candidats couvrent types invalides, deux côtés ; CI requise |
| 24 | `test_invalid_filter_rejected` | D | Pas filtre dans API WorldOrder ; validation Explorer distincte |
| 25 | `test_more_than_512_anchors_without_full_panel` | D | 513 ancres refusées au lieu d'autoriser requête |
| 26 | `test_chain_node_count_matches_edge_count` | T | #475 72 arêtes et 73 noeuds contigus |
| 27 | `test_chain_semantics_not_total_chronology` | T | WorldOrder plus court témoin, pas ordre total, lecture seule |
| 28 | `test_narration_and_reader_reveal_unavailable` | D | Pas DTO ancien d'ordres indisponibles ; narration séparée |
| 29 | `test_json_deterministic` | D | Pas sérialiseur public witness_json |
| 30 | `test_invalid_output_rejected` | D | Pas API de sérialisation témoin |
| 31 | `test_result_frozen` | D | Readonly TS ≠ gel runtime |
| 32 | `test_original_snapshot_unchanged` | T | WorldOrder non-mutation fixture |

Sous-total 23 T / 8 D / 1 P.

## Stage27 — 30 cas, blob test a7b64a754ee42b74c4e8bb0d65e83cb929cd0d8c

| N° | Méthode historique | Disposition | Rapprochement / limite moderne |
| --- | --- | --- | --- |
| 1 | `test_before_message_explicit` | T | WorldOrder libellé Avant explicite |
| 2 | `test_direct_step_preserves_original_ids` | D | Liste ordonnée mais pas champ DTO link_number |
| 3 | `test_reverse_after_message_and_forward_edge` | T | WorldOrder reverse et chaîne orientée |
| 4 | `test_transitive_steps_preserve_original_order` | D | Ordre de liens conservé ; pas champs link_number/path_start/end |
| 5 | `test_transitive_after_is_oriented_before_to_after` | T | WorldOrder orientation inverse, #475 |
| 6 | `test_equal_length_path_tie_does_not_invent_time` | D | Départage ID scalaire, chaîne illustrative |
| 7 | `test_shortest_single_edge_overrides_longer_examples` | T | WorldOrder plus court direct |
| 8 | `test_same_id_has_no_fake_precedence` | T | WorldOrder same et aucun lien fictif |
| 9 | `test_incomparable_has_no_chain_or_paths` | T | WorldOrder incomparable sans chaîne |
| 10 | `test_indeterminate_does_not_mean_impossible` | T | Message indéterminé, pas impossibilité |
| 11 | `test_inverted_fictional_labels_do_not_invert_authored_link` | T | WorldOrder libellés non inférés |
| 12 | `test_unrelated_calendars_have_no_implied_order` | T | Stage21 calendriers distincts sans ordre |
| 13 | `test_filtered_endpoints_both_visible` | T | Explorer sélection explicite sous filtre |
| 14 | `test_intermediate_not_matching_filter_still_id_only` | T | Explorer intermédiaire masqué et #475 métadonnées ancre absentes |
| 15 | `test_filtered_endpoint_rejected` | D | Filtre non autorité, sélection conservée |
| 16 | `test_wrong_universe_rejected` | T | WorldOrder Univers étranger refusé |
| 17 | `test_unknown_id_rejected` | T | WorldOrder sélection absente refusée |
| 18 | `test_replaced_id_rejected` | T | Explorer historique refusé |
| 19 | `test_withdrawn_id_rejected` | T | WorldOrder révoqué refusé |
| 20 | `test_same_withdrawn_id_rejected` | T | WorldOrder même révoqué refusé |
| 21 | `test_invalid_universe_rejected` | T | WorldOrder/Preview Univers invalide refusé |
| 22 | `test_invalid_snapshot_rejected` | T | Explorer projection invalide refusée |
| 23 | `test_invalid_filters_rejected` | D | Pas filtre WorldOrder, validation Explorer distincte |
| 24 | `test_more_than_512_anchors_without_full_panel` | D | 513 ancres refusées |
| 25 | `test_read_only_and_unavailable_orders` | D | DTO identifiant seulement et ordres indisponibles non identiques au moderne |
| 26 | `test_output_never_includes_raw_calendar_source_text` | T | #475 métadonnées ancre exclues, motif humain explicite conservé |
| 27 | `test_json_is_deterministic_and_structured` | D | Pas sérialiseur public ni champ link_number |
| 28 | `test_serialization_rejects_non_panel` | D | Pas API de sérialisation panel |
| 29 | `test_result_and_steps_frozen` | D | Readonly TS ≠ gel runtime |
| 30 | `test_snapshot_not_modified` | T | WorldOrder non-mutation fixture |

Sous-total 20 T / 10 D / 0 P.

## Stage28 — 30 cas, blob test 9b4c19e7c3a62d6f56566655ac489af26e31cc4e

| N° | Méthode historique | Disposition | Rapprochement / limite moderne |
| --- | --- | --- | --- |
| 1 | `test_direct_authored_witness_one_step` | T | WorldOrder direct, un lien, aucune pagination |
| 2 | `test_two_step_chain_has_original_link_numbers` | D | Liste ordonnée sans champ link_number |
| 3 | `test_reverse_selection_preserves_forward_world_links` | T | WorldOrder reverse, #475 orientation longue |
| 4 | `test_second_page_keeps_absolute_link_number` | D | Pas pagination de témoin ni curseur |
| 5 | `test_previous_page_restores_first` | D | Pas navigation précédente de témoin |
| 6 | `test_long_witness_72_links_over_64_maximum` | D | #475 72 liens complets, pas découpage 64/8 |
| 7 | `test_long_three_page_bidirectional_visit` | D | #475 liste complète, pas trois pages de 25 |
| 8 | `test_same_anchor_has_no_fake_link_or_cursor` | T | WorldOrder same sans lien ni curseur |
| 9 | `test_incomparable_has_no_fake_links` | T | WorldOrder incomparable sans lien |
| 10 | `test_empty_witness_rejects_non_null_cursor` | D | Pas entrée curseur |
| 11 | `test_page_size_change_refused` | D | Pas paramètre largeur du témoin |
| 12 | `test_endpoint_change_refused` | D | Pas curseur lié aux extrémités |
| 13 | `test_reverse_selection_changes_cursor_scope` | D | Pas curseur lié à orientation |
| 14 | `test_filter_change_refused` | D | Pas curseur lié au filtre |
| 15 | `test_snapshot_change_refused` | D | Pas fingerprint de snapshot ; recomputation moderne |
| 16 | `test_wrong_universe_cursor_refused` | D | Pas curseur inter-Univers |
| 17 | `test_out_of_universe_endpoint_refused` | T | WorldOrder sélection étrangère refusée |
| 18 | `test_withdrawn_endpoint_refused` | T | WorldOrder historique refusé |
| 19 | `test_bad_cursor_encoding_refused` | D | Pas décodeur de curseur |
| 20 | `test_boolean_cursor_offset_refused` | D | Pas offset de curseur |
| 21 | `test_negative_offset_refused` | D | Pas offset de curseur |
| 22 | `test_non_aligned_offset_refused` | D | Pas offset de curseur |
| 23 | `test_out_of_range_offset_refused` | D | Pas offset de curseur |
| 24 | `test_tampered_fingerprint_refused` | D | Pas fingerprint de curseur |
| 25 | `test_duplicate_cursor_keys_refused` | D | Pas parseur de clés de curseur |
| 26 | `test_boolean_and_out_of_bounds_width_refused` | D | Pas largeur de page du témoin |
| 27 | `test_wrong_snapshot_refused` | T | Explorer/WorldOrder projection invalide, pas fallback |
| 28 | `test_id_only_and_non_authoritative_transport` | D | DTO ID-only divergent, motif humain explicite moderne |
| 29 | `test_json_determinism_and_invalid_object` | D | Pas sérialiseur public de page de témoin |
| 30 | `test_frozen_output_and_unchanged_snapshot` | D | Non-mutation source attestable, pas gel runtime |

Sous-total 7 T / 23 D / 0 P.

## Bilan et candidat du dernier P
60 T / 56 D / 1 P = 117. Les six nouveaux cas src/m32WorldOrderComparison.test.tsx sont des témoins modernes candidats du Stage26 #23, en passant directement les paramètres à compareM32WorldOrder et au composant sans arguments par défaut :
- null et undefined, deux côtés ;
- true/false, aucune coercition ;
- nombres dont NaN/Infinity ;
- vide et espaces seuls ;
- objets/tableaux ;
- 257 scalaires et substituts UTF-16 isolés.
Validation attendue avant rendu, refus sans motif ou témoin, non-mutation. Étape CI nominative dédiée ; 6 exacts attendus, pas de test local attesté. En cas de CI HEAD exacte et postmain indépendantes PASS, reclassement ciblé candidat 61 T / 56 D / 0 P ; pas avant. Le seuil 256 scalaires moderne préexistant est conservé. Aucun ancien curseur, sérialiseur, gel runtime ou batch porté. Les 56 D restent divergences explicites ; aucun besoin déclaré définitivement abandonné.

Locators modernes : src/m32WorldOrderComparison.test.tsx ; src/m32ChronologyPreview.test.tsx ; src/m32ChronologyConsultation.test.tsx ; src/m32SyntheticEventExplorer.test.tsx ; src/m32AnchorHistoryDetail.test.tsx. La CI agrégée n'est pas une preuve nominative de chaque assertion historique. Les 20 paires restent 0 portées/0 admises ; #35/#215 DRAFT NON_ADMITTED, quatre REVIEW non admises. M32-007 [ ] ; M32-050 [ ] ; M32-078 [ ] ; M32-075 [x] scoped qualifiée ; 104 tâches identifiées : 21 clôturées, 83 encore ouvertes ; 21/83. M3.2 IN_PROGRESS_NOT_ACCEPTED ; PRODUCT_FIRST_PARALLEL_SAFETY.
STOP Writer/R1–R9 NOT_PROVEN ; P4 STOP ; G2B NOT_ACCEPTED ; G2C NOT_AUTHORIZED ; G3 STOP_UNAVAILABLE ; PENDING_EXTERNAL_ATTESTATION(21/3/2), prospective NOT_STARTED ; R2 STOP, R3 partiel, D3c conception, D3b-4/5, D3b-5 STOP ; main/WAL/SHM, live SQLite WAL-index et ABA NOT_PROVEN ; glib #160 OPEN_NOT_REMEDIATED. STOP v6/v7, M:\Fabulaxiom, Greenfield, backups, IPC writer, 007, Hello, recovery.
Parent postmain PASS ; continuités et deux prompts synchronisés pour nouvelle PR DRAFT, nouvelle CI propre et postmain obligatoires. Aucun code produit, aucune donnée opérateur.
