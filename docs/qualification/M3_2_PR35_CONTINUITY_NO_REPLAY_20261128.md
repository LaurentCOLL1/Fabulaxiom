# PR #35 — décisions de conservation de STATE/NEXT

28/11/2026 — SOURCE_ONLY_CANDIDATE_UNQUALIFIED ; KEEP_CURRENT_NO_REPLAY ; NO_RUNTIME_ADMISSION. Parent main `4af608fdb027375738d60a1ae9814c7eab57b4d6` ; PR #35 HEAD `41ce7b915e76d22785d53d7fffe288d113dd0bf5`. Arbres récursifs non tronqués et textes lus aux deux SHA.

| Chemin | Blob historique #35 | Blob parent main |
| --- | --- | --- |
| docs/continuity/NEXT.md | b24b245b02c423f26f1a2315de0a6110a724eca0 | d3ac1ab64b5f4957c6ed18d83074ffa8b2271dc1 |
| docs/continuity/STATE.md | 0d05054b5bb5d7e7bbcffab846d09285f3272067 | 7c40a36d3e55f59a75a469da0fea2ebb43cea2e3 |

Les anciens textes datent du Stage33 du 15/10, citent Stage32 CI #38671745786 44/44 et demandent des preuves indépendantes pour cinq rôles historiques. Ils contiennent également la constatation datée main.protected=false ; le ruleset Protect main #24895490 est désormais ACTIVE, strict=true, bypass=[] au 28/11. Rejouer ces fichiers effacerait les checkpoints modernes et réintroduirait des informations datées hors contexte. Les blobs anciens restent accessibles par SHA, sans réécriture historique. Les restrictions 21/3/2 et refus writer/opérateur restent dans les documents courants. Conservation de main sans replay ; aucune équivalence intégrale.

Parent #441 CI #46149744188 et postmain #46159396915 SUCCESS exacts ; job #141023085974, tests #43/#44 ok et Chromium fictif 114/114 deux fois. Six décisions SQL source-only + deux décisions documentaires candidates = huit chemins sur 84 dans ce sous-registre, 76 autres à décider. M32-007 [ ] ; M32-050 [ ] ; M32-078 [ ] ; 21/83. #35/#215 DRAFT NON_ADMITTED. Tous STOP maintenus. Nouvelle CI exacte et postmain obligatoires.
