# PR #35 — décisions de non-rejeu des 42 sources et tests absents

28/11/2026 — SOURCE_ONLY_CANDIDATE_UNQUALIFIED ; ARCHIVE_CODE_NO_BULK_REPLAY ; NO_SEMANTIC_EQUIVALENCE ; NO_RUNTIME_ADMISSION. Parent main `6301c0816faaa002c49dc28325ca47c55cc1e78c` ; PR #35 HEAD `41ce7b915e76d22785d53d7fffe288d113dd0bf5`. Arbres récursifs non tronqués : 42/42 SHA historiques concordants et 42/42 chemins absents. Aucune exécution, import, compilation ni portage ancien.

| Chemin | Blob historique | Décision candidate de conservation |
| --- | --- | --- |
| `src-tauri/src/m32_isolated_preflight.rs` | `49a41a233e342a0ea541f74c4cea7dfedcb887c5` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `src-tauri/src/m32_sqlite_concurrency_tests.rs` | `a940fb0996ae9361c69768979969f4b29ad7f6aa` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/m3_2_chronology_batch_coherence_reference.py` | `092906f5d7c1f71303f3eff0659eebaa42926c9f` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/m3_2_chronology_comparison_batch_reference.py` | `fabc802887e5f7960c0fac255021050d87e03339` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/m3_2_chronology_comparison_reference.py` | `9f6dfd8d09cb4829b6b2ee168f0a1043212d1885` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/m3_2_chronology_navigation_reference.py` | `5826f9c79532e11520e139637859b1d778f92e7f` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/m3_2_chronology_pagination_reference.py` | `f3f1da59524ea863044b87346f6fde87ce4a5597` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/m3_2_chronology_presentation_reference.py` | `811f29ba968a401fbafa3dbf423ddee0527c505b` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/m3_2_chronology_projection_reference.py` | `b4fbf91d787e7083672d5c068b5f02bc16eacf91` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/m3_2_chronology_readonly_handoff_reference.py` | `0f3607ad9e74dd1934e0e0ab21a39dd25e9587f2` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/m3_2_chronology_selection_review_reference.py` | `a6985f28f1f91cd4afc415469ef59c11f867c5c4` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/m3_2_chronology_witness_consultation_reference.py` | `93969516981211ffd3723daaa222121c55cf9773` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/m3_2_chronology_witness_presentation_reference.py` | `c346fbf923ca4e6bf87d188c846b167ea4c479af` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/m3_2_chronology_witness_reference.py` | `8dfdf8b706593c84be5b151b61080ae44c3dd007` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/m3_2_direct_custody_readonly.py` | `b50f86359708e0ccc37679d77a50c79192d58de8` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/m3_2_independent_authority_gate.py` | `baafb72e571de8dc85986749a7c9755ef7f5ca44` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/m3_2_isolated_v7_physical_readonly.py` | `2a6bb6f67eb7e2c97483b25d2e27f5e3dbe37acd` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/m3_2_m31_semantic_readonly.py` | `82044b24c8f70fd9c5f414c53cd20039e98ae682` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/m3_2_multiroot_readonly.py` | `171fdd7c067f217c2985d510908326507a187d6b` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/m3_2_operator_readonly_gate.py` | `6a2281e9b12e2a83f282e1bfd936eb3314ef6108` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/m3_2_provenance_triage.py` | `0f40cc90905b2e22dcde364b3896a86dc7b62200` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/m3_2_supersession_reference.py` | `77ff7cf61e8fe6df581cab3ba83b21cd4e0c5c3a` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/test_m3_2_chronology_batch_coherence_reference.py` | `cfea445305060c139f62248f8b01cb812a169296` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/test_m3_2_chronology_comparison_batch_reference.py` | `f9696030d20321d9dc9789a1fb12ce5cca3b39c3` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/test_m3_2_chronology_comparison_reference.py` | `6488ec2fdec95566358e48d0c6ef1ddbb5d7fad7` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/test_m3_2_chronology_navigation_reference.py` | `91fabd546a22fb8f98481f7f0b8cba85600a1490` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/test_m3_2_chronology_pagination_reference.py` | `77793b6f55fcc4b2a9696424c3d9c44bf50a5833` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/test_m3_2_chronology_presentation_reference.py` | `44f30a03c4fe751513394e1a5f1ab0a1646590cc` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/test_m3_2_chronology_projection_reference.py` | `9f5d7917ac30d7f11d142fe1db72bae0ae971ab7` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/test_m3_2_chronology_readonly_handoff_reference.py` | `131887a4552551eda574f55ad64538026478abe0` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/test_m3_2_chronology_selection_review_reference.py` | `86dac0ab3aa3ae3fe524c2d77a406fd1852d2160` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/test_m3_2_chronology_witness_consultation_reference.py` | `9b4c19e7c3a62d6f56566655ac489af26e31cc4e` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/test_m3_2_chronology_witness_presentation_reference.py` | `a7b64a754ee42b74c4e8bb0d65e83cb929cd0d8c` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/test_m3_2_chronology_witness_reference.py` | `11e93ed4e45f5da5f488bb01b21e8eb6e05b49f0` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/test_m3_2_direct_custody_readonly.py` | `fd98291dd4590d9c446415bcc0c1d177dd2bafa8` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/test_m3_2_independent_authority_gate.py` | `d03b32d9e6d18be114fd7096392c6e73f0301088` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/test_m3_2_isolated_v7_physical_readonly.py` | `0b1cd5393ff6943126b4ee8e0fb4bc655ef4fec5` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/test_m3_2_m31_semantic_readonly.py` | `d1831b3c2b3b3f09f0f87cd99608fc18123464a4` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/test_m3_2_multiroot_readonly.py` | `87d1fe01a8f193a2efddc82f53a1e2d230b4b1ef` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/test_m3_2_operator_readonly_gate.py` | `ca7ada469eec00f07d984be8aefc4f881661c0c7` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/test_m3_2_provenance_triage.py` | `6703160f7ca532f6c9c8f99ece2a84e5b01187da` | ARCHIVE_CODE_NO_BULK_REPLAY |
| `tools/test_m3_2_supersession_reference.py` | `cc91ab96c0928974a4f01230a4365dde9e88862b` | ARCHIVE_CODE_NO_BULK_REPLAY |

## Fondement et limites

Réutilisation des rapports source-only déjà présents sur main, relus dans ce cycle : M3_2_PR35_TWENTY_PYTHON_PAIRS_SCOPE_20261122.md ; M3_2_PR35_STAGE11_18_AUTHORITY_SOURCES_READONLY_SCOPE_20261122.md ; M3_2_PR35_STAGE19_20_22_SOURCE_SCOPE_20261122.md ; M3_2_PR35_STAGE24_25_29_SCOPED_SOURCE_REVIEW_20261122.md ; M3_2_PR35_STAGE26_27_28_WITNESS_SOURCE_AUDIT_20261122.md ; M3_2_PR35_STAGE30_31_32_BATCH_HANDOFF_SOURCE_REVIEW_20261122.md ; M3_2_PR35_TWO_ABSENT_RUST_FILES_SOURCE_REVIEW_20261123.md. Ces rapports décrivent les 20 paires et deux modules, sans preuve de parité ou exécution de leurs assertions ; les garder à leur statut historique.

- 7 paires d'autorité/provenance (Stages11/12/13/14/16/18/19) : anciennes lectures de fichiers, éventuellement SQLite sous conditions et CLI. Ne pas réintroduire ; PENDING_EXTERNAL_ATTESTATION(21/3/2), aucun accès opérateur.
- 13 paires de chronologie fictive (Stages20–32) : ancien snapshot Python et dépendances interdépendantes. Écarts non résolus : curseurs liés à snapshot/filtres/taille, Unicode NFC/casefold, multiplicités de statuts, sélection visible et même univers, tie-break de témoin, DTO ID-only, pagination témoin, cohérence des paires et lots 1–16. Ces besoins doivent être examinés indépendamment dans les exigences modernes ; aucune équivalence des assertions, aucune décision d'inutilité, aucun abandon des besoins produit.
- Deux Rust : préflight IPC ancien bloqué et concurrence SQLite de fixture jetable uniquement, non transposable au main/WAL/SHM réel. Ne pas rétablir le feature m32-isolated-preflight ni sa commande ; pas de preuve R1–R9 ou ABA.
- Les 20 noms de fichiers test Python sont référencés dans l'ancien workflow, 0 dans le courant ; l'ancienne étape --features m32-isolated-preflight n'existe plus. 21 étapes historiques rapprochées de leurs sources absentes, **écarts de couverture toujours ouverts**, aucun PASS hérité.

Décision : conserver les blobs historiques à leur SHA ; ne pas copier en bloc, ne pas supprimer la branche historique. Ce sous-registre décide uniquement du non-rejeu des chemins, pas de leur utilité finale ou d'un portage ciblé. Revue intégrale des assertions et besoins modernes encore requise avant une décision finale M32-007/050. Restent quatre divergences techniques #35 (lib.rs, m32_manual_chronology.rs, M32ChronologyPreview.tsx et m32ChronologyPreview.test.tsx) et quatre REVIEW #215.

Parent #444 CI #46171026336 SUCCESS HEAD de0b1e8becc5549145867f18599e47af855f9b3d et postmain #46172358003 SUCCESS exact main, job #141063383972, test #47 ok et Chromium fictif 114/114 deux fois. 38 dispositions antérieures qualifiées source-only + 42 candidates de non-rejeu = 80/84 dans ce sous-registre, 4 autres chemins à décider. M32-007 [ ] ; M32-050 [ ] ; M32-078 [ ] ; 21/83. #35/#215 DRAFT NON_ADMITTED. Tous STOP maintenus. Nouvelle CI exacte et postmain obligatoires.
