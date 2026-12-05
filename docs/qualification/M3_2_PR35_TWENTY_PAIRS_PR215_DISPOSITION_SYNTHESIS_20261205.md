# PR #35 / #215 — synthèse des vingt paires et décisions de non-rejeu (05/12/2026)

SOURCE_ONLY_CANDIDATE_UNQUALIFIED ; NO_SEMANTIC_EQUIVALENCE ; NO_RUNTIME_ADMISSION.
Parent #473 MERGED CI #47504337671 PASS HEAD exact 5eb910cf595e7ff842533c8f9b8aa011c164c067 ; postmain #47508251010 PASS exact main d5c8e134f558ceb810080b1c4d90583d143cf567, Windows #145637365367, 95 SUCCESS / 1 SKIP PR-only, étapes 25/28/31/32/33/90/91/92 PASS, 790 frontend, Chromium 119/119 x2, 7 témoins nominatifs PASS, 69 inventaire et 183 handoff agrégés. #38 #7436613861. Échecs #47493335194/#47370711799 conservés.

## Inventaire de synthèse — 20 paires, 40 fichiers, aucune exécution historique
HEAD #35 41ce7b915e76d22785d53d7fffe288d113dd0bf5. Les suffixes ci-dessous désignent tools/m3_2_<suffixe>.py et tools/test_m3_2_<suffixe>.py, tous absents selon l'audit 84 chemins. Synthèse des rapports existants, pas une nouvelle comparaison exhaustive d'assertions. Les 84 dispositions source-only ne constituent pas une preuve d'équivalence.

| Stage | Suffixe | Orientation candidate | Limite / preuve restante |
| --- | --- | --- | --- |
| 11 | operator_readonly_gate | NO_REPLAY_AUTHORITY | Identité et token historiques, aucune autorité actuelle |
| 12 | multiroot_readonly | NO_REPLAY_AUTHORITY | Manifeste multi-root et hash sans attestation indépendante |
| 13 | independent_authority_gate | NO_REPLAY_AUTHORITY | SHA Git ≠ signature/permission |
| 14 | m31_semantic_readonly | NO_REPLAY_AUTHORITY | Archives M3.1, aucune preuve physique SQLite |
| 16 | direct_custody_readonly | NO_REPLAY_AUTHORITY | 26 rôles historiques, chaîne de confiance non prouvée |
| 18 | isolated_v7_physical_readonly | NO_REPLAY_AUTHORITY | Ancien ouvreur SQLite interdit, aucune ouverture opérateur |
| 19 | provenance_triage | NO_REPLAY_AUTHORITY | CLI de déclarations JSON, pas attestation externe |
| 20 | supersession_reference | KEEP_MODERN_SCOPED | Avec Stage21 : 28 T/22 D/0 P qualifiés documentaire #473, retrait mutatif absent |
| 21 | chronology_projection_reference | KEEP_MODERN_SCOPED | Avec Stage20 : isolement mono-univers, filiation IDs sans invention de motifs |
| 22 | chronology_presentation_reference | REVIEW_MODERN_PRESENTATION | Ordres séparés, présentation historique/DTO et insertion non équivalents ; assertions restantes |
| 23 | chronology_pagination_reference | KEEP_MODERN_BOUNDED | Borne 512, pages numériques sans curseur ; autres assertions à examiner |
| 24 | chronology_navigation_reference | KEEP_MODERN_SCOPED | 50 dispositions ; 2 P initiaux couverts fictifs #464 ; pas parité Unicode/cursor |
| 25 | chronology_comparison_reference | KEEP_MODERN_SCOPED | 26 dispositions 16 T/10 D ; filtre de présentation sans autorité |
| 26 | chronology_witness_reference | REVIEW_WITNESS | BFS tie-break ancien par ordre source, moderne par ID ; comparaison nominale restante |
| 27 | chronology_witness_presentation_reference | REVIEW_WITNESS | DTO ID-only et numérotation des liens distincts ; revue ciblée |
| 28 | chronology_witness_consultation_reference | REVIEW_WITNESS | Recalcul avant pagination, curseurs liés au contexte non reproduits |
| 29 | chronology_selection_review_reference | KEEP_MODERN_SCOPED | 34 dispositions ; 3 P initiaux couverts par localisateurs fictifs #461 |
| 30 | chronology_comparison_batch_reference | REVIEW_BATCH | 1–16 paires explicites, refus global d'une paire invalide, pas d'ordre total |
| 31 | chronology_batch_coherence_reference | REVIEW_BATCH | Inversion et répétitions de paires, pas de composantes inférées |
| 32 | chronology_readonly_handoff_reference | REVIEW_BATCH | Projection ID-only, aucune UI opérateur ni attestation |

Partition de synthèse : 7 autorité/provenance, 2 projection/supersession, 5 présentation/navigation/comparaison (22/23/24/25/29), 6 témoins/lots (26/27/28/30/31/32). 20/20 décrites, 0/20 portées, 0/20 admises, aucune décision finale d'abandon ni clôture d'exigence. Priorité utile : Stage22/26/27/28 (présentation et témoins) puis Stage30/31/32 (lots), en groupant les assertions compatibles et sans importer les anciens modules.

Sources de synthèse : M3_2_PR35_TWENTY_PYTHON_PAIRS_SCOPE_20261122.md ; M3_2_PR35_STAGE11_18_AUTHORITY_SOURCES_READONLY_SCOPE_20261122.md ; M3_2_PR35_STAGE19_20_22_SOURCE_SCOPE_20261122.md ; M3_2_PR35_STAGE26_27_28_WITNESS_SOURCE_AUDIT_20261122.md ; M3_2_PR35_STAGE30_31_32_BATCH_HANDOFF_SOURCE_REVIEW_20261122.md ; M3_2_PR35_STAGE23_BOUNDED_PAGINATION_DECISION_20261129.md ; M3_2_PR35_STAGE24_29_PARTIAL_NEEDS_QUALIFICATION_20261204.md ; M3_2_PR35_STAGE25_CONSOLIDATION_20261202.md ; M3_2_PR35_STAGE20_21_RESIDUAL_PR215_GROUPED_QUALIFICATION_20261205.md.

## #215 — garde handoff : comparaison partielle sur blobs exacts
Ancien HEAD 8203b7323877edc87ffabaad1694c52d2523023d, tools/test_m32_handoff_contract.py blob 9bffaf07a0855d91572ee0722f6577257b524cd4 ; moderne blob 1938a78747b28f3d770cc3a6aac478e9763d62ee. Relecture source des gardes anciens/modernes ; 183 tests modernes agrégés PASS #473 postmain, pas de preuve nominative de chaque assertion historique.

| Ancien garde | Rapprochement moderne | Limite conservée |
| --- | --- | --- |
| 146 | test_13, test_135/136, test_146 D3c | Absence writer, cfg(test), interdiction runtime ; ancienne matrice de littéraux et index non certifiée |
| 147 | test_135/136, test_13 | Refus admission et contexte non autorisé ; ancienne décision same-SID/Ollama spécifique non démontrée |
| 148 | test_181 | Acteur RAM préouvert et non monté ; ni session SID réelle ni broker Ollama attestés |
| 149 | test_148 | D2/D3a/b Windows test-only ; ancienne chaîne SHA/compteurs et custody intégrale non équivalentes |
| 150 | test_147, test_146 | Recovery et admission distinctes, D3c non autorisé ; détail mutex volatil et prédécesseur non certifié |
| 151 | test_148, test_151/152 | Fixture D3a, refus de promotion R2/R3 ; aucune custody WAL/SHM réelle prouvée |
| 152 | test_148/149, test_147 | D3b noms et phases, refus de réouverture ; aucune recovery ou crash exhaustif |

Trois orientations KEEP_CURRENT_SOURCE_ONLY_CANDIDATE de #473 conservées, quatrième REVIEW_HANDOFF_GUARDS ; quatre REVIEW non admises. Les anciennes clés et compteurs ne sont pas ressuscités, aucun test ancien n'est exécuté. Revue des assertions précises restantes requise avant décision finale.

M32-007 [ ] ; M32-050 [ ] ; M32-078 [ ] ; M32-075 [x] scoped qualifiée ; 104 tâches identifiées : 21 clôturées, 83 encore ouvertes ; 21/83. #35/#215 DRAFT NON_ADMITTED. M3.2 IN_PROGRESS_NOT_ACCEPTED ; PRODUCT_FIRST_PARALLEL_SAFETY.
STOP Writer/R1–R9 NOT_PROVEN ; P4 STOP ; G2B NOT_ACCEPTED ; G2C NOT_AUTHORIZED ; G3 STOP_UNAVAILABLE ; PENDING_EXTERNAL_ATTESTATION(21/3/2), prospective NOT_STARTED ; R2 STOP, R3 partiel, D3c conception, D3b-4/5, D3b-5 STOP ; main/WAL/SHM, live SQLite WAL-index et ABA NOT_PROVEN ; glib #160 OPEN_NOT_REMEDIATED. STOP v6/v7, M:\Fabulaxiom, Greenfield, backups, IPC writer, 007, Hello, recovery.
Nouvelle CI HEAD exacte et postmain indépendante requises pour cette synthèse documentaire.
