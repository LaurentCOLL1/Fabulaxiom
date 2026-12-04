# Stage20/21 — matrice nominale projection / supersession (04/12/2026)

SOURCE_ONLY_CANDIDATE_UNQUALIFIED. NO_SEMANTIC_EQUIVALENCE. NO_RUNTIME_ADMISSION.
Parent main 21d082da783748688e9f682e7b5ea6883a032e89 ; #466 CI #47377121971 HEAD 92c9fe9a56ad5dc28bfca1b3a06b72406e3f0fc5 job #145195072046 PASS ; postmain #47389045908 job #145237127555 PASS exact main, 92 SUCCESS / 1 SKIP PR-only. #47370711799 FAILURE conservée. #35 HEAD 41ce7b915e76d22785d53d7fffe288d113dd0bf5 DRAFT, scripts historiques non exécutés.

50/50 dispositions nominales candidates : 22 T (témoin moderne ciblé), 14 D (divergence ou API distincte assumée candidate), 14 P (besoin partiel, à résoudre). T signifie rapprochement source, non parité ni résultat individuel attesté. D ne signifie pas acceptation globale. P ne signifie pas automatiquement portage requis. CI parent agrégée, aucune nouvelle exécution historique.

Locateurs à SHA exact parent : CP = src/m32ChronologyPreview.test.tsx ; WO = src/m32WorldOrderComparison.test.tsx ; ISO = src/m32WorldOrderIsolation.test.tsx ; LAB = src/m32ManualChronologyLab.test.tsx ; SUP = src/m32FictionalAnchorSupersessionPreview.test.tsx ; HIST = src/m32AnchorHistoryDetail.test.tsx ; INSPECT = src/m32AnchorHistoryInspection.ts ; MANUAL = src/m32FictionalManualChronology.ts ; DECODE = src/M32ChronologyPreview.tsx. Numéros = lignes de début ou intervalles indicatifs ; libellé sans ligne = rapprochement de source à préciser. Les assertions modernes ne sont pas présentées comme des résultats nominatifs CI.

## Stage21 — projection (25)

| Test historique (non exécuté) | Classe | Locateur moderne (source seulement) | Disposition candidate |
| --- | --- | --- | --- |
| `test_universe_view_filters_other_universe` | D | CP60; ISO112 | Projection mono-univers stricte, pas de filtrage multi-univers |
| `test_empty_universe_view_contains_no_cross_universe_objects` | D | CP231–247; ISO112 | Pas de vue vide obtenue par filtrage d'un univers étranger |
| `test_unknown_universe_id_rejected` | T | CP60; WO sélection absente | Refus d'entrée invalide, sans reprendre les codes Python |
| `test_display_order_is_input_order_not_chronology` | D | CP53,260 | Tri d'identité moderne, pas ordre d'insertion garanti |
| `test_read_model_disables_narration_reveal_and_editing` | D | CP sections distinctes,255; LAB105 | Narration distincte visible, révélation non authored, lecture seule |
| `test_historic_exact_label_and_calendar_not_transformed` | T | CP247 | Calendriers et labels littéraux, pas conversion |
| `test_transitive_human_before_relation` | T | WO53 | Chaîne humaine transitive |
| `test_reverse_human_before_relation` | T | WO59 | Relation inverse |
| `test_same_anchor_is_not_a_new_timeline_order` | T | WO65 | Même ID courant, sans relation inventée |
| `test_disconnected_anchors_are_incomparable` | T | WO68 | Incomparabilité |
| `test_exact_labels_never_imply_order_even_in_same_calendar` | P | WO148; ISO155 | Absence d'ordre par label, cas deux dates exactes même calendrier à isoler |
| `test_different_fictional_calendars_not_compared_without_links` | P | WO148; ISO155 | Cas deux calendriers exacts sans lien à isoler |
| `test_cross_universe_inspection_does_not_leak_anchor` | T | ISO102,112 | Refus avant fuite de données |
| `test_cross_universe_order_query_rejected` | T | ISO102; WO sélection absente | Refus de sélection étrangère |
| `test_missing_anchor_rejected` | P | SUP75; LAB400 | Refus ancre absente en correction/comparaison, pas API lineage historique |
| `test_uncorrected_anchor_is_active_with_empty_lineage` | D | HIST8; INSPECT | Ancre current non projetée dans la carte historique; pas de trail singleton |
| `test_replacement_status_and_history_are_preserved` | P | SUP46,323; HIST8 | Statut et lien conservés; motif de remplacement non exposé dans inspection |
| `test_multistep_lineage_exposes_all_human_reasons` | P | HIST8; INSPECT | Chaîne IDs, pas IDs événement ni motifs successifs |
| `test_withdrawal_does_not_delete_original` | P | HIST17; INSPECT | Lecture retrait explicite, pas proposition de retrait |
| `test_withdrawn_anchor_cannot_be_compared_as_current` | T | WO76 | Refus ancre revoked |
| `test_replaced_anchor_cannot_be_compared_as_current` | T | LAB509; CP162 | Refus ancre superseded dans preuve moderne |
| `test_new_unconnected_anchor_does_not_gain_precedences` | P | LAB239; WO68; MANUAL | Nouveau lien non hérité par construction; cas combiné à isoler |
| `test_revision_identity_retained_exactly_as_authored` | T | CP247; LAB175 | Révision historique littérale |
| `test_read_apis_do_not_change_original_snapshot` | T | WO265; CP260 | Lecture sans mutation |
| `test_unrelated_universe_precedences_never_leak` | D | ISO112; CP130 | Refus complet des précédences étrangères plutôt que filtrage |

## Stage20 — supersession (25)

| Test historique (non exécuté) | Classe | Locateur moderne (source seulement) | Disposition candidate |
| --- | --- | --- | --- |
| `test_replacement_retains_old_bytes_and_returns_new_snapshot` | D | SUP46,108; MANUAL | Statut superseded copié, baseline intacte; pas égalité stricte de l'ancienne ligne |
| `test_withdrawal_appends_event_without_deleting_anchor` | P | HIST17; INSPECT | Retrait consultable, pas commande d'ajout événement |
| `test_replacement_chain_preserves_every_historic_revision` | P | HIST8; LAB175; MANUAL | Chaîne historique lisible; preuve enchaînée de deux corrections RAM à isoler |
| `test_fork_from_superseded_anchor_is_refused` | T | SUP75 | Refus ancre déjà superseded |
| `test_duplicate_supersession_event_id_is_refused` | D | MANUAL; INSPECT | Pas ID d'événement supersession fourni; refus preuves doublonnées distinct |
| `test_cross_universe_replacement_is_refused` | D | LAB110; MANUAL | Univers hérité et entrée sans universe_id; pas API replacement étrangère |
| `test_old_anchor_missing_is_refused` | P | SUP75; LAB400 | Refus ancre manquante pour correction; API retrait non portée |
| `test_replacement_id_must_be_fresh` | D | MANUAL | Identifiant généré, pas ID de remplacement fourni |
| `test_withdrawal_cannot_be_repeated` | P | HIST17; INSPECT | Pas commande de retrait répétable |
| `test_blank_human_reason_refused` | T | SUP317,334 | Motif obligatoire chemin strict uniquement; fixture legacy distincte |
| `test_anchor_with_historical_precedence_cannot_be_replaced` | D | LAB91,97,255 | Refus tant que lien current, correction après révocation explicite |
| `test_anchor_with_historical_precedence_cannot_be_withdrawn` | P | HIST17; INSPECT | Pas commande retrait; aucune preuve du refus mutation retrait |
| `test_historical_cycle_is_rejected_even_if_user_intends_reversal` | D | CP142; LAB69 | Cycle current refusé; historique révoqué conservé |
| `test_self_edge_is_rejected` | T | LAB76; CP162–213 | Refus relation réflexive |
| `test_duplicate_edge_is_rejected` | D | CP182; LAB76 | Doublon current refusé, pas règle sur toutes relations historiques |
| `test_cross_universe_historical_precedence_is_rejected` | T | CP130; ISO112 | Refus précédence étrangère |
| `test_unrelated_events_remain_unordered` | P | WO68; MANUAL | Aucune création d'arête par correction; cas combiné à isoler |
| `test_unknown_anchor_has_no_implied_gregorian_time` | T | LAB51,175; SUP60 | Aucune date grégorienne implicite, provenance conservée |
| `test_incorrect_exact_shape_rejected` | T | SUP71; LAB65 | Calendrier et label requis dans correction exacte |
| `test_incorrect_approximate_shape_rejected` | T | SUP71; CP118 | Précision et calendrier requis |
| `test_incorrect_unknown_shape_rejected` | T | CP104 | Rejet label fabriqué sur unknown dans projection |
| `test_valid_one_sided_approximate_window_preserved` | D | DECODE | Borne finale seule refusée, précision seule permise, fenêtre historique différente |
| `test_duplicate_historical_anchor_id_rejected` | T | CP60; ISO139 | Refus ID ancre dupliqué |
| `test_same_display_event_names_never_join_by_names` | P | ISO70,139; MANUAL | Identité et non jointure par noms; cas correction homonyme à isoler |
| `test_invalid_assertion_does_not_mutate_original` | T | SUP108; LAB69 | Refus sans mutation baseline |

## Suite

Priorité P : compléter les témoins modernes de deux ancres exactes sans lien et de correction RAM enchaînée ; distinguer filiation consultable, motifs absents et commande de retrait non portée. Les divergences historical/current, formes des fenêtres, identité des événements et portée mono-univers ne doivent pas être effacées par une équivalence déclarative. Pas de nouvelle API ni persistance dans ce lot.

M32-007/050/078 [ ], 21/83, M32-075 [x] scoped. #35/#215 DRAFT NON_ADMITTED ; quatre REVIEW #215 restent ouvertes. M3.2 IN_PROGRESS_NOT_ACCEPTED. Tous STOP maintenus. PRODUCT_FIRST_PARALLEL_SAFETY.
