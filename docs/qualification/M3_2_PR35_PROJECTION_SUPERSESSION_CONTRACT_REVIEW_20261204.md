# PR #35 — projection / supersession : comparaison de contrats (04/12/2026)

SOURCE_ONLY_CANDIDATE_UNQUALIFIED. NO_SEMANTIC_EQUIVALENCE. NO_RUNTIME_ADMISSION.
Parent main `cb6380bed049cf1ae7c50f7a3b4996bc24528dd2`, #465 MERGED (HEAD 27fae8eff04a4f1ab0edf1dcfd536ae38f0e2c9b ; CI #47265698257 SUCCESS ; postmain #47267581812 SUCCESS SHA exact). #35 DRAFT HEAD 41ce7b915e76d22785d53d7fffe288d113dd0bf5. Aucun code historique exécuté, aucun fichier historique porté.

## Sources lues à SHA exact

| Chemin | Blob |
| --- | --- |
| tools/m3_2_chronology_projection_reference.py (#35) | b4fbf91d787e7083672d5c068b5f02bc16eacf91 |
| tools/test_m3_2_chronology_projection_reference.py (#35) | 9f5d7917ac30d7f11d142fe1db72bae0ae971ab7 |
| tools/m3_2_supersession_reference.py (#35) | 77ff7cf61e8fe6df581cab3ba83b21cd4e0c5c3a |
| tools/test_m3_2_supersession_reference.py (#35) | cc91ab96c0928974a4f01230a4365dde9e88862b |
| src/M32ChronologyPreview.tsx (main) | 28ff0108d722aa45c895f4e90b1b7206189455f8 |
| src/M32WorldOrderComparison.tsx (main) | db2a1e47ef7081343da6e2301cd7ffe4670526b5 |
| src/m32FictionalManualChronology.ts (main) | 46be0a4716b4af46769a398fcb5eb10c3c6d54a3 |
| src/m32FictionalAnchorSupersessionPreview.ts (main) | e0690447164d4b8932cd37de7100fab186ba6d2e |
| src/m32FictionalAnchorSupersessionPreview.test.tsx (main) | ff85a0b4e7a277541d26edc9714c3990494fb1eb |
| src/m32AnchorHistoryInspection.ts (main) | 0fff4f576f5b1ec6d8ae602dd1d9895aee71dd05 |

## Comparaison source-only, décisions candidates

| Contrat historique | Contrat moderne observé | Disposition candidate |
| --- | --- | --- |
| Stage21 universe_view filtre les ancres d'un snapshot multi-univers, ordre d'insertion | decodeM32ChronologyProjection refuse un univers étranger, attend une projection déjà isolée | KEEP_FAIL_CLOSED_SINGLE_UNIVERSE ; ne pas importer le filtrage permissif |
| Stage21 lecture sans narration ni révélation ni édition | Comparaison fictive sans édition, projection contient narration distincte, révélation not_authored | KEEP_SEPARATE_ORDERS ; non équivalence des vues |
| Stage21 same/before/after/incomparable par liens humains | compareM32WorldOrder utilise les liens current, refuse endpoints non current, témoin BFS ordonné par ID | CANDIDATE_SCOPED_WITNESS ; pas de parité du graphe historique |
| Stage20 refus de toute précédence historique sur l'ancre corrigée ; cycles et doublons sur toutes arêtes | previewFictionalCorrection refuse les arêtes current ; decode contrôle cycles et paires current, conserve historiques | KEEP_MODERN_EXPLICIT_REVOCATION ; différence substantielle, ne jamais ignorer une arête current ni réactiver une arête révoquée |
| Stage20 tuple d'ancres immuables, statut dérivé des événements | supersedeFictionalAnchor copie l'ancienne ancre avec statut superseded, ajoute une ancre current et une entrée audit | KEEP_MODERN_STATUS_COPY ; conservation des champs historiques, pas identité octet à octet de la ligne modifiée |
| Stage20 identifiant événement, motif obligatoire, retrait terminal, contrôles de réutilisation | strict previewMotivatedFictionalAnchorSupersession exige motif non vide borné ; chemin fixture historique accepte absence de motif ; audit moderne différent | PARTIAL ; pas de portage de l'API historique, distinguer strict UI et fixture |
| Stage21 lineage contient event_ids et reasons pour chaque étape | inspectM32AnchorHistory expose IDs d'ancres et complete ; motif de retrait littéral seulement ; preuve manquante explicite | PARTIAL ; pas de fabrication de motifs de remplacement, IDs d'événement ou disposition terminale |
| Stage20 propose_withdrawal ajoute événement sans nouvelle ancre | inspectM32AnchorHistory lit une preuve de retrait explicite sur ancre revoked ; pas de proposition de retrait attestée dans le module de correction lu | PARTIAL ; lecture de retrait ≠ commande de retrait ; aucune nouvelle écriture |
| Stage20 approximate accepte borne initiale OU finale, en exige au moins une | projection TS permet absence des deux mais refuse borne finale seule ; atelier construit précision et calendrier | KEEP_MODERN_WINDOW_CONTRACT à confirmer par tests ; aucune conversion de calendrier |
| Stage20 exact/unknown formes strictes ; identifiants distincts des noms | décodeur TS valide formes, unicité et univers, IDs scalaires, source revision explicite ; contrat exact/approximate pas identique | CANDIDATE_SCOPED_WITNESS ; aucune équivalence des validations |

## Inventaire nominal (50 méthodes historiques, aucune exécution)

Stage21 projection (25) :
- Isolement / vue : test_universe_view_filters_other_universe, test_empty_universe_view_contains_no_cross_universe_objects, test_unknown_universe_id_rejected, test_display_order_is_input_order_not_chronology, test_read_model_disables_narration_reveal_and_editing.
- Ordre / labels : test_historic_exact_label_and_calendar_not_transformed, test_transitive_human_before_relation, test_reverse_human_before_relation, test_same_anchor_is_not_a_new_timeline_order, test_disconnected_anchors_are_incomparable, test_exact_labels_never_imply_order_even_in_same_calendar, test_different_fictional_calendars_not_compared_without_links.
- Refus / isolation : test_cross_universe_inspection_does_not_leak_anchor, test_cross_universe_order_query_rejected, test_missing_anchor_rejected, test_withdrawn_anchor_cannot_be_compared_as_current, test_replaced_anchor_cannot_be_compared_as_current, test_unrelated_universe_precedences_never_leak.
- Historique : test_uncorrected_anchor_is_active_with_empty_lineage, test_replacement_status_and_history_are_preserved, test_multistep_lineage_exposes_all_human_reasons, test_withdrawal_does_not_delete_original, test_new_unconnected_anchor_does_not_gain_precedences, test_revision_identity_retained_exactly_as_authored, test_read_apis_do_not_change_original_snapshot.

Stage20 supersession (25) :
- Conservation : test_replacement_retains_old_bytes_and_returns_new_snapshot, test_withdrawal_appends_event_without_deleting_anchor, test_replacement_chain_preserves_every_historic_revision, test_invalid_assertion_does_not_mutate_original.
- Refus événement : test_fork_from_superseded_anchor_is_refused, test_duplicate_supersession_event_id_is_refused, test_cross_universe_replacement_is_refused, test_old_anchor_missing_is_refused, test_replacement_id_must_be_fresh, test_withdrawal_cannot_be_repeated, test_blank_human_reason_refused.
- Graphe : test_anchor_with_historical_precedence_cannot_be_replaced, test_anchor_with_historical_precedence_cannot_be_withdrawn, test_historical_cycle_is_rejected_even_if_user_intends_reversal, test_self_edge_is_rejected, test_duplicate_edge_is_rejected, test_cross_universe_historical_precedence_is_rejected, test_unrelated_events_remain_unordered.
- Formes / identité : test_unknown_anchor_has_no_implied_gregorian_time, test_incorrect_exact_shape_rejected, test_incorrect_approximate_shape_rejected, test_incorrect_unknown_shape_rejected, test_valid_one_sided_approximate_window_preserved, test_duplicate_historical_anchor_id_rejected, test_same_display_event_names_never_join_by_names.

## Prochaines preuves candidates (sans extension de runtime)

1. Comparer les tests modernes exacts aux 50 noms (ce rapport ne qualifie pas 50 dispositions individuelles).
2. Priorité : correction après révocation explicite, conservation du lien révoqué et refus si un lien current subsiste ; non-mutation de la baseline dans les deux cas.
3. Vérifier la distinction preuve de filiation manquante / retrait littéral / motif de remplacement absent ; ne pas produire de motif ou d'identifiant d'événement par inférence.
4. Consigner divergence fenêtre finale seule et différence de formes ; aucun changement de validateur sans décision documentée.
5. Conserver #35/#215 DRAFT, quatre REVIEW #215 non admises. M32-007/050/078 [ ], 21/83. Aucune clôture nouvelle ; aucune parité historique ni portage Python.

Tous STOP maintenus : Writer/R1–R9 NOT_PROVEN ; P4 STOP ; G2B NOT_ACCEPTED ; G2C NOT_AUTHORIZED ; G3 STOP_UNAVAILABLE ; PENDING_EXTERNAL_ATTESTATION(21/3/2), prospective NOT_STARTED ; R2 STOP, R3 partiel, D3c conception, D3b-4/5, D3b-5 STOP ; main/WAL/SHM, live SQLite WAL-index et ABA NOT_PROVEN ; glib #160 OPEN_NOT_REMEDIATED. STOP v6/v7, M:\Fabulaxiom, Greenfield, backups, IPC writer, 007, Hello, recovery. PRODUCT_FIRST_PARALLEL_SAFETY.

CI Windows HEAD exacte, revue diff/reviews/threads, Protect main ACTIVE strict bypass=[], squash expected_head_sha et postmain indépendante requis. Rapport seul, aucun changement de garde ou de produit ; continuité à actualiser après qualification.
