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
