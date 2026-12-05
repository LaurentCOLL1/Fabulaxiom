# Stage20/21 et PR #215 — réconciliation groupée (05/12/2026)

QUALIFIED_SCOPED_FICTIONAL_WITNESSES ; SOURCE_ONLY_RECONCILIATION_CANDIDATE ; NO_SEMANTIC_EQUIVALENCE ; NO_RUNTIME_ADMISSION.
#472 MERGED CI #47498006913 PASS HEAD d9fd7f2c78366127bddc5f1de2f479b88d65effc job #145605411647 ; postmain #47502623578 PASS exact main 46d2a10bd88047c63549d6e34b865c04271c924b job #145619819655 ; 95 SUCCESS / 1 SKIP PR-only, étapes 25/31/32/33/90/91/92 PASS, 790/790 frontend, Chromium 119/119 x2. Sept lignes terminales M32_STAGE20_21_RESIDUAL_NAMED_CASE_PASS et marqueur SEVEN_NAMED_CASES_PASS_SYNTHETIC_ONLY sur PR et postmain, pas seulement les commandes imprimées. #38 #7435611526 ; échecs #47493335194/#47370711799 conservés.

## Stage20/21 — sept dispositions D candidates sur preuves qualifiées

#35 HEAD 41ce7b915e76d22785d53d7fffe288d113dd0bf5 non exécuté. Rapport candidat M3_2_PR35_STAGE20_21_RESIDUAL_SEVEN_CANDIDATES_20261205.md. Tous les témoins modernes ci-dessous : src/m32AnchorHistoryDetail.test.tsx, étape 92, PASS nominatif sur les deux jobs précités.

| Cas historique | Témoin moderne exact | Disposition candidate |
| --- | --- | --- |
| test_withdrawal_does_not_delete_original | P3 residual withdrawal reads original historical anchor without deletion | D : consultation de l'ancre déjà révoquée et bytes inchangés, pas mutation |
| test_withdrawal_appends_event_without_deleting_anchor | P3 residual withdrawal evidence does not append an event | D : preuve explicite et absence de création d'événement |
| test_old_anchor_missing_is_refused | P3 residual withdrawal refuses absent anchor | D : refus preuve ancre absente, pas API mutation |
| test_withdrawal_cannot_be_repeated | P3 residual withdrawal refuses duplicate evidence | D : refus doublon de preuve, pas retrait répété |
| test_anchor_with_historical_precedence_cannot_be_withdrawn | P3 residual withdrawal preserves revoked precedence without inferring withdrawal | D : précédence révoquée conservée, lien actif invalide refusé, pas règle mutation historique |
| test_replacement_status_and_history_are_preserved | P3 residual replacement preserves statuses but has no reason field | D : statuts et IDs, pas champ motif dans inspection |
| test_multistep_lineage_exposes_all_human_reasons | P3 residual multistep lineage exposes ids without event ids or motives | D : chaîne complète/incomplète par IDs, pas motifs ni IDs événement inventés |

Réconciliation documentaire candidate 28 T / 22 D / 0 P sur les 50 cas Stage20/21, contre 28 T / 15 D / 7 P précédemment qualifiés. Zéro P dans cet inventaire ne signifie pas sept fonctionnalités historiques réalisées ni une décision finale de portage/abandon. Les écarts fonctionnels D demeurent explicites. Le retrait mutatif reste absent, l'audit RAM motivé distinct de l'inspection.

## #215 — dispositions de conservation modernes groupées

HEAD historique 8203b7323877edc87ffabaad1694c52d2523023d non exécuté. Les quatre blobs modernes sont inchangés depuis le réaudit du 28/11/2026.

| Chemin | Blob moderne | Observation | Orientation non admissive |
| --- | --- | --- | --- |
| src-tauri/src/m32_sqlite_vfs_preopen_tests.rs | 0447dfe43f40a7ce3da1eb0ff6e206e154fc86a5 | Ancien blob 350f5c2e1489af9abe1c11dd7fc18662b4e4f3e6 : 26 fonctions m32_* sur 26 corps identiques (début fn jusqu'à fermeture de même indentation) ; 34 noms modernes uniques ok sur CI #472 et postmain dont 26 anciens et 4 D3b ; lib.rs cfg(all(test, windows)) | KEEP_CURRENT_SOURCE_ONLY_CANDIDATE |
| tools/m32_rust_sqlite_open_inventory.py | 25d9474660cf1dfd35eff9b139014051464d6e42 | Trois fonctions historiques identiques ; EXPECTED élargi 26→32 chemins, six ajoutés, compteur VFS actualisé ; 69 tests agrégés étape 25 PASS | KEEP_CURRENT_SOURCE_ONLY_CANDIDATE |
| tools/test_m32_rust_sqlite_open_inventory.py | fad2b32d5a97593ecdb17e7782f0d45f45baf6eb | 41 noms historiques présents parmi 69 ; 37 corps identiques et 4 seuls compteurs actualisés, rapport du 04/12 et #469 ; 69 tests agrégés étape 25 PASS, pas preuve individuelle de chaque ancien test | KEEP_CURRENT_SOURCE_ONLY_CANDIDATE |
| tools/test_m32_handoff_contract.py | 1938a78747b28f3d770cc3a6aac478e9763d62ee | 152 anciens noms/183 modernes, 7 anciens noms absents déjà examinés le 21/11 ; contrôles modernes partiels ci-dessous | REVIEW_HANDOFF_GUARDS |

Repères modernes pour la revue des sept anciens cas : test_13_writer_gap_is_source_only_refusal et test_135_pr203_terminal_and_unwired_single_owner_writer_candidate / test_136_pr204_terminal_and_new_writer_admission_continuity_strategy attestent des gardes documentaires et du caractère non câblé, pas équivalence old146/147. test_181_p2b_single_owner_chronology_actor_ram_only_and_stops porte sur acteur fictif RAM, pas identité SID ni Ollama réel (old148). test_148_d2_d3ab_port_keeps_exact_windows_only_qualifications couvre le périmètre test-only D2/D3a/D3b et les refus d'admission ; test_149_d3b5_phase_brackets_keep_26_historical_vfs_tests_immutable et test_147_r7_native_sqlite_recovery_is_not_profile_admission bornent les preuves D3b/recovery, sans reprendre les anciennes clés/compteurs ni certifier chaque assertion ancienne (old149–152). Étape 28 PASS agrégée, aucune nouvelle preuve nominative de ces sept contrats Python. Les quatre REVIEW historiques restent non admises ; aucune équivalence des helpers, de l'OS, de la custody atomique ou du writer. Trois orientations modernes sont candidates, pas décisions finales de fermeture de #215.

## Suite

Synthèse des 20 paires de scripts/tests historiques #35 et de leurs écarts ; dossier de disposition final motivé plutôt que microcycles répétitifs. Comparaison des garanties modernes #215 restantes, sans replay. M32-007/050/078 [ ], 21/83, M32-075 [x] scoped. #35/#215 DRAFT NON_ADMITTED. M3.2 IN_PROGRESS_NOT_ACCEPTED. Tous STOP maintenus. PRODUCT_FIRST_PARALLEL_SAFETY. La nouvelle CI et postmain restent nécessaires à cette réconciliation documentaire.
