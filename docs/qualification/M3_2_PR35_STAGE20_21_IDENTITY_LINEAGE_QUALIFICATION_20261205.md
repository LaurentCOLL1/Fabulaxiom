# Stage20/21 — réconciliation identité/filiation (05/12/2026)

QUALIFIED_SCOPED_FICTIONAL_WITNESSES ; SOURCE_ONLY_RECONCILIATION_CANDIDATE ; NO_SEMANTIC_EQUIVALENCE ; NO_RUNTIME_ADMISSION.
#470 MERGED CI #47486829928 job #145570293565 PASS HEAD exact 8190843b9f17b527d183cb4a407876696c4892c9 ; postmain #47488958074 job #145577049909 PASS exact main 77a49c0cc72bd181129f800c0762a780ae4275a4. 94 SUCCESS / 1 SKIP PR-only. Étapes 90 et 91 PASS PR et postmain, 783/783 frontend, Chromium 119/119 x2. Deux lignes terminales M32_IDENTITY_LINEAGE_NAMED_CASE_PASS présentes sur chaque job. #38 #7433977597 append-only. CI #47370711799 FAILURE conservée.

| Besoin historique P | Témoin moderne qualifié | Disposition candidate |
| --- | --- | --- |
| test_same_display_event_names_never_join_by_names | P3 scoped correction selects identity rather than identical fictional date labels | T scoped : correction A, B intacte, provenance, audit, pas d'ordre implicite, baseline inchangée. Le label temporel moderne n'est pas le nom d'événement historique ; aucune parité. |
| test_missing_anchor_rejected | P3 scoped lineage rejects absent evidence endpoints without inventing a missing selection | D : endpoints de preuve absents refusés, pas de mutation, get(absent) undefined ; l'API historique sélectionnée diffère, pas de promesse d'exception sur get absent. |

Locateurs exact main : src/m32ManualChronologyLab.test.tsx blob a277f66cfdfd50bbbaf0d9b7eb4c61f749d84558 ; src/m32AnchorHistoryDetail.test.tsx blob b2914f6ee061e022a280e13b393129147b7488b8. Réconciliation candidate 28 T / 15 D / 7 P (50 total), contre 27 T / 14 D / 9 P intégrés. T ne signifie pas parité ; D ne signifie pas acceptation globale.

## Sept P restants
- test_withdrawal_does_not_delete_original ; test_withdrawal_appends_event_without_deleting_anchor ; test_old_anchor_missing_is_refused ; test_withdrawal_cannot_be_repeated ; test_anchor_with_historical_precedence_cannot_be_withdrawn : API historique de retrait non portée, consultation seulement. Décision de non-portage à étayer ; ne créer aucune commande.
- test_replacement_status_and_history_are_preserved ; test_multistep_lineage_exposes_all_human_reasons : audit RAM motivé distinct de l'inspection ; pas de dérivation de motif à partir du texte ni d'ID événement inventé.

## #215 — revue nominale handoff
HEAD historique 8203b7323877edc87ffabaad1694c52d2523023d, tools/test_m32_handoff_contract.py blob 9bffaf07a0855d91572ee0722f6577257b524cd4 ; main blob 1938a78747b28f3d770cc3a6aac478e9763d62ee. Extraction des définitions indentées test_* : 152 anciens noms / 183 actuels ; 145 noms communs, 7 absents exacts (146 production writer custody, 147 owner P1 SID/Ollama, 148 P1 plan, 149 D2, 150 D3 design, 151 D3a, 152 D3b). 103 segments textuels identiques avec découpe entre définitions, 42 différents selon cette méthode ; ne pas assimiler segments à AST ou preuve comportementale. Les sept ensembles d'assertions historiques avaient déjà été examinés le 21/11 (M3_2_PR215_OLD_HANDOFF_146_147_ASSERTION_REVIEW_20261121.md et M3_2_PR215_OLD_HANDOFF_148_152_ASSERTION_REVIEW_20261121.md) ; l'observation nominale ici confirme les nombres, n'est pas une nouvelle découverte des sept cas. Les numéros modernes sont réemployés ; comparer les garanties négatives modernes sans réutiliser anciens compteurs ou clés, pas de restauration automatique. #215 quatre REVIEW non admises ; inventaire 41 corps / 37 identiques / 4 compteurs seuls conserve sa disposition candidate. Aucun script historique exécuté.

M32-007/050/078 [ ], 21/83, M32-075 [x] scoped. #35/#215 DRAFT NON_ADMITTED. M3.2 IN_PROGRESS_NOT_ACCEPTED. Tous STOP maintenus. PRODUCT_FIRST_PARALLEL_SAFETY.

## Correction du candidat #471 — 05/12/2026

CI #47493335194 FAILURE HEAD b72a90f0b3bd6d0629dffc819cc23d209498b0cf job #145590790893 étape 31 (22 tests, 5 failures, 1 error). Le contrat existant exigeait current_phase=SOURCE_ONLY_CANDIDATE_UNQUALIFIED et la formulation 104 tâches identifiées : 21 clôturées, 83 encore ouvertes. Corrigés dans les documents sans modification de tests ; aucune réussite de la nouvelle CI revendiquée. #38 #7434142268 append-only. Tous STOP maintenus.
