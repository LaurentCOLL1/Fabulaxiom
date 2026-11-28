# PR #35 — dispositions README, build et CI

28/11/2026 — SOURCE_ONLY_CANDIDATE_UNQUALIFIED ; KEEP_CURRENT_NO_REPLAY ; NO_RUNTIME_ADMISSION. Parent main `c0e3b3ca0b54195c61e3db2a8da87a97f5e05f0d` ; PR #35 HEAD `41ce7b915e76d22785d53d7fffe288d113dd0bf5`. Arbres récursifs non tronqués et textes lus aux deux SHA.

| Chemin | Blob historique | Blob parent main |
| --- | --- | --- |
| README.md | e0191b8f01d84fc97db40f1d5eb5031f0364d06d | 9e3408aeb459170a006a60e94721fabcb1595f3b |
| src-tauri/build.rs | 32adde45c871d1c31639d1debc0fe779c0c69881 | d860e1e6a7cac333c3cc0bc9cb67faf286b07d69 |
| src-tauri/Cargo.toml | 9c0c286062dbf3c881b7d76d1a1ea45d85385766 | 50a36053f4772bd11769d2cd13a5b8b633038a78 |
| .github/workflows/m0-ci.yml | e12bf78e22ba6eb71ed7678a0ddf4ad54fa35e27 | c35a8f076b2770e676f63da48e9a93b6cc495b81 |

README historique décrit Stage32 et PR #35 comme chantier M3.2 ; main conserve des checkpoints ultérieurs, notamment #225, et les autorités datées de continuité. Ne pas restaurer l'ancien README ; ne pas prétendre que le README courant est le dernier checkpoint.

build.rs historique conditionne un manifeste IPC à CARGO_FEATURE_M32_ISOLATED_PREFLIGHT avec m32_isolated_preflight_status ; main utilise tauri_build::build() et Cargo.toml ne déclare plus m32-isolated-preflight. Le réintroduire rétablirait une surface historique non admise. Cargo actuel conserve default=[], m31-isolated-preview et deux features non-default m32-synthetic-preview / m32-g3-owned-ram-toy ; aucune équivalence des ACL ni admission du runtime déduite. Les dépendances directes déclarées sont inchangées entre les deux Cargo.toml. Ne pas modifier le build, les features ou les locks.

Workflow : 39 noms d'étapes historiques, 88 actuels, 18 noms communs, 21 historiques absents sous leur nom exact (20 suites Python et une étape Rust m32-isolated-preflight). Le nombre de noms n'est ni le nombre de tests ni une preuve d'équivalence. Le workflow actuel maintient les gardes source-only, Chromium fictif, CI Rust verrouillée, contrôles des deux prompts et séparation runtime. Rejouer l'ancien workflow supprimerait des gardes modernes et référencerait des suites absentes. Les 21 anciennes étapes restent des éléments à concilier avec les dossiers correspondants ; aucun ancien test exécuté, aucune parité de couverture revendiquée.

Décision candidate pour ces quatre fichiers : conserver main sans replay ; aucun changement README/build/Cargo/CI réalisé. Les anciens blobs restent accessibles par SHA. Parent #442 CI #46161676998 SUCCESS HEAD 160222a703961ae656a1f261c8ae96cf08b33021 et postmain #46162790596 SUCCESS exact main, job #141033644069, test #45 ok, Chromium 114/114 deux fois. Huit dispositions antérieures qualifiées source-only + quatre candidates = 12/84 dans ce sous-registre, 72 autres à décider. M32-007 [ ] ; M32-050 [ ] ; M32-078 [ ] ; 21/83. #35/#215 DRAFT NON_ADMITTED. Tous STOP maintenus. Nouvelle CI exacte et postmain obligatoires.
