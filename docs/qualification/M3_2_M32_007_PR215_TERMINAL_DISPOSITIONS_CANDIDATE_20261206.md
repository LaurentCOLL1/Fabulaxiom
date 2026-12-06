**ADDENDUM 06/12/2026 — M32-007 SCOPED CANDIDATE #478.** M32-007_TERMINAL_RECONCILIATION_CI_SCOPED ; 2026-12-06 SHA=d8278ae98d891920540b6068a85234625e123df0 RUN=#47636654560 JOB=#146041294837 STEP=33 SUCCESS BLOB=e1a8e11ce717abdb51a6bbeb6fe1b35c91933d1f #38 #7455843432 ; 23 chemins/7 domaines/4 orientations/36 rattachements ; M32-050 qualifiée ; NO_RUNTIME_ADMISSION ; NEW_HEAD_CI_AND_POSTMAIN_REQUIRED. La cartographie a été vérifiée sur HEAD exact, tests 59/60 nominatifs OK (59 tests au total), 98/98 étapes Windows. Les décisions restent source-only et ne confèrent aucune autorité aux 36 exigences. 23/81 branche, 22/82 main ; nouvelle CI et postmain requises ; #35/#215 DRAFT NON_ADMITTED ; M32-078 ouverte, tous STOP maintenus.

# M32-007 — dossier candidat de réconciliation finale #215

06/12/2026 — SOURCE_ONLY_CANDIDATE_UNQUALIFIED ; NO_RUNTIME_ADMISSION ; NO_SEMANTIC_EQUIVALENCE ; NO_HISTORICAL_REPLAY. M32-050 est qualifiée après #477, CI #47610257563 et postmain #47612791117 exact main f1453396de925cd0c2c132dade5a2e5467357c0e, job #145966033042. #38 #7452463300. M32-007 et M32-078 restent ouvertes.

Récupération des arbres Git non tronqués (main 696 entrées, #215 388 entrées). HEAD #215 8203b7323877edc87ffabaad1694c52d2523023d ; 23 chemins du diff exact : 6 identiques, 17 divergents, 0 absent. Six documents historiques conservés, treize documents courants conservés, quatre orientations techniques candidates de conservation moderne sans rejeu. Aucun remplacement de code historique.

| Chemin | Décision candidate |
| --- | --- |
| `README.md` | KEEP_CURRENT_DOCUMENT_NO_REBASE |
| `docs/continuity/HANDOFF_CURRENT.json` | KEEP_CURRENT_DOCUMENT_NO_REBASE |
| `docs/continuity/HANDOFF_CURRENT.md` | KEEP_CURRENT_DOCUMENT_NO_REBASE |
| `docs/continuity/HANDOFF_HISTORY.md` | KEEP_CURRENT_DOCUMENT_NO_REBASE |
| `docs/continuity/HANDOFF_PROTOCOL.md` | KEEP_CURRENT_DOCUMENT_NO_REBASE |
| `docs/continuity/M3_2_GATE_DECISION_CURRENT.md` | KEEP_CURRENT_DOCUMENT_NO_REBASE |
| `docs/continuity/NEXT.md` | KEEP_CURRENT_DOCUMENT_NO_REBASE |
| `docs/continuity/README.md` | KEEP_CURRENT_DOCUMENT_NO_REBASE |
| `docs/continuity/RESUME_PROMPT.md` | KEEP_CURRENT_DOCUMENT_NO_REBASE |
| `docs/continuity/RESUME_PROMPT_SHORT.md` | KEEP_CURRENT_DOCUMENT_NO_REBASE |
| `docs/continuity/STATE.md` | KEEP_CURRENT_DOCUMENT_NO_REBASE |
| `docs/qualification/M3_2_V7_P1_D2_DISPOSABLE_SESSION_VFS_WAL_SHM_EXPERIMENT_20261028.md` | KEEP_IDENTICAL_HISTORICAL_DOCUMENT |
| `docs/qualification/M3_2_V7_P1_D3A_WAL_SHM_HANDLE_CUSTODY_DISPOSABLE_WINDOWS_FIXTURE_20261028.md` | KEEP_IDENTICAL_HISTORICAL_DOCUMENT |
| `docs/qualification/M3_2_V7_P1_D3B_DISPOSABLE_WINDOWS_CRASH_RESTART_REFUSAL_FIXTURE_20261028.md` | KEEP_IDENTICAL_HISTORICAL_DOCUMENT |
| `docs/qualification/M3_2_V7_P1_D3_WAL_SHM_LIFECYCLE_CRASH_RESTART_DESIGN_20261028.md` | KEEP_IDENTICAL_HISTORICAL_DOCUMENT |
| `docs/qualification/M3_2_V7_P1_SINGLE_OWNER_SESSION_PROOF_PLAN_20261028.md` | KEEP_IDENTICAL_HISTORICAL_DOCUMENT |
| `docs/qualification/M3_2_V7_PRODUCTION_WRITER_CUSTODY_DESIGN_STUDY_20261028.md` | KEEP_IDENTICAL_HISTORICAL_DOCUMENT |
| `docs/roadmap/FABULAXIOM_ROADMAP_V1.md` | KEEP_CURRENT_DOCUMENT_NO_REBASE |
| `docs/roadmap/ROADMAP_STATUS_CURRENT.md` | KEEP_CURRENT_DOCUMENT_NO_REBASE |
| `src-tauri/src/m32_sqlite_vfs_preopen_tests.rs` | KEEP_CURRENT_TEST_ONLY |
| `tools/m32_rust_sqlite_open_inventory.py` | KEEP_CURRENT_READONLY_INVENTORY |
| `tools/test_m32_handoff_contract.py` | KEEP_CURRENT_GUARDS_NO_HISTORIC_REPLAY |
| `tools/test_m32_rust_sqlite_open_inventory.py` | KEEP_CURRENT_NEGATIVE_TESTS |

Les SHA blob anciens et modernes datés sont dans le registre JSON associé. Les quatre chemins techniques ont les mêmes blobs modernes que l'audit du 28/11. La synthèse #473 rapporte 26 corps Rust historiques identiques parmi 34 modernes, 37 corps Python inventaire identiques sur 41 (quatre compteurs seuls changés), 69 tests inventaire et 183 handoff agrégés. Ce ne sont ni des preuves d'équivalence intégrale ni de runtime. Les sept anciens gardes de handoff (146–152) sont rapprochés dans le JSON ; leurs décisions restent candidates et les obligations résiduelles ne sont pas effacées. Prochaine opération : vérifier les correspondances et rattacher chaque besoin résiduel aux exigences ouvertes avant décision M32-007.

22/82 main ; M32-050 [x] scoped qualifiée ; M32-007/078 [ ] ; #35/#215 DRAFT NON_ADMITTED. M3.2 IN_PROGRESS_NOT_ACCEPTED ; PRODUCT_FIRST_PARALLEL_SAFETY. Tous STOP maintenus. Nouvelle CI HEAD exacte et postmain indépendante requises.

## Rattachement groupé des obligations résiduelles — 06/12/2026

CI initiale #47614670447 PASS exact HEAD 496e7943cbda4c1ce81676b8500d127173d14d99, job #145971971626 étape 33, 57/57 tests ; #38 #7455569144. Cette preuve ne qualifie pas la nouvelle cartographie.

| Garde historique | Exigences ouvertes conservées |
| --- | --- |
| 146 — NO_REPLAY_HISTORIC_COUNTERS_OR_KEYS | M32-009, M32-010, M32-023, M32-030, M32-031, M32-097 |
| 147 — NO_REPLAY_TRUST_OR_OLLAMA_AUTHORITY | M32-009, M32-010, M32-023, M32-024, M32-031, M32-086, M32-091, M32-097 |
| 148 — KEEP_RAM_ACTOR_NEGATIVE_BOUNDARY | M32-023, M32-024, M32-029, M32-031, M32-052, M32-063, M32-068, M32-086 |
| 149 — KEEP_D2_D3_TEST_ONLY_WITNESSES | M32-011, M32-012, M32-013, M32-014, M32-015, M32-016, M32-017, M32-018, M32-019, M32-020, M32-028, M32-084 |
| 150 — KEEP_RECOVERY_AND_ADMISSION_SEPARATE | M32-021, M32-025, M32-026, M32-027, M32-030, M32-087 |
| 151 — KEEP_D3A_AND_R2_R3_NEGATIVE_BOUNDARIES | M32-013, M32-015, M32-016, M32-017, M32-018, M32-019, M32-020, M32-028, M32-084 |
| 152 — KEEP_D3B_REFUSAL_AND_PHASE_BOUNDARIES | M32-025, M32-026, M32-027, M32-028, M32-077, M32-087 |

| Chemin technique | Exigences ouvertes conservées |
| --- | --- |
| `src-tauri/src/m32_sqlite_vfs_preopen_tests.rs` | M32-013, M32-014, M32-015, M32-016, M32-017, M32-018, M32-019, M32-020, M32-025, M32-026, M32-027, M32-028, M32-084, M32-087 |
| `tools/m32_rust_sqlite_open_inventory.py` | M32-021, M32-022, M32-030, M32-031, M32-039, M32-065, M32-084, M32-091 |
| `tools/test_m32_handoff_contract.py` | M32-009, M32-023, M32-025, M32-027, M32-030, M32-031, M32-078, M32-097, M32-098 |
| `tools/test_m32_rust_sqlite_open_inventory.py` | M32-021, M32-022, M32-030, M32-039, M32-065, M32-084, M32-091 |

36 exigences distinctes restent sous leur propre gate ; aucun transfert de preuve, aucune nouvelle admission. Les documents identiques et documents courants ne portent aucune preuve supplémentaire. Les quatre décisions techniques signifient garder le présent, non accepter les anciens modules. Les sept domaines sont tous rattachés, sans réclamer une équivalence intégrale. Nouvelle CI exact HEAD requise avant décision scoped M32-007 ; M32-078 reste ouverte. 22/82 main et branche.
