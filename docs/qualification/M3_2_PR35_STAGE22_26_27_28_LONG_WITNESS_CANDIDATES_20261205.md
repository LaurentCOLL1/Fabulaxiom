# Stage22/26/27/28 — sept frontières de témoins longs (05/12/2026)

SOURCE_ONLY_CANDIDATE_UNQUALIFIED ; NO_SEMANTIC_EQUIVALENCE ; NO_RUNTIME_ADMISSION.
Parent #474 MERGED CI #47510853786 PASS HEAD exact 8ecbd2e30afb5361c147bf417f6de297e1e99b98 job #145645543556 ; postmain #47534222414 PASS SHA exact 53f4b2606bce2901f8411b4bba5932daa7cbd69d job #145717946535 ; 95 SUCCESS / 1 SKIP PR-only, 790 frontend, Chromium 119/119 x2, 69 inventaire et 183 handoff agrégés, 7 témoins Stage20/21 PASS. #38 #7446332226, #7440143201 ; échecs #47493335194/#47370711799 conservés.

117 noms historiques recensés, non exécutés : Stage22 25 (44f30a03c4fe751513394e1a5f1ab0a1646590cc), Stage26 32 (11e93ed4e45f5da5f488bb01b21e8eb6e05b49f0), Stage27 30 (a7b64a754ee42b74c4e8bb0d65e83cb929cd0d8c), Stage28 30 (9b4c19e7c3a62d6f56566655ac489af26e31cc4e). #35 HEAD 41ce7b915e76d22785d53d7fffe288d113dd0bf5, lecture uniquement. Modern WorldOrder db2a1e47ef7081343da6e2301cd7ffe4670526b5 ; test parent b71b0386cb4237ddfdc34978e169518a6e5f9f93. Les oracles modernes exhaustifs et tests de départage Unicode/cycles sont conservés sans duplication systématique.

| Nouveau cas exact src/m32WorldOrderComparison.test.tsx | Besoin / distinction |
| --- | --- |
| P3 long witness retains all 72 links and 73 contiguous nodes | Stage26 longueur chaîne, Stage28 72 liens ; tous IDs, motifs et orientation |
| P3 long witness reverses relation without reversing authored links | Stage26/27/28 inverse exact sur chaîne longue |
| P3 long witness keeps the full 511 link boundary without a cursor | 512 ancres modernes, 511 liens ; pas de curseur ni pagination historique |
| P3 long witness renders all 72 ordered list items without pagination | Stage28 divergence : liste complète, pas pages de 64 ni numéros absolus de page |
| P3 long witness excludes anchor metadata but retains declared edge reasons | Stage26/27 métadonnées d'ancres absentes du témoin ; motifs explicites conservés, non DTO ID-only |
| P3 long witness refuses to bridge a revoked middle link | Rupture d'une longue chaîne, aucune inférence ni raccourci |
| P3 long witness rejects an unrelated malformed edge before showing a chain | Validation globale avant affichage d'une sous-chaîne valide |

Nouvelle étape CI nominative exige 7 PASS exacts, un fichier, zéro échec. 797 frontend attendus, Chromium 119/119 x2 attendu ; aucune exécution locale attestée. Ces 7 témoins ne signifient pas 117 dispositions résolues. Aucun changement de code produit ; pas de portage de curseur ni de sérialiseur, pas de gel runtime ni API batch, aucune parité. Stage22 narration distincte et absence de révélation inférée ; retrait mutatif absent. Poursuivre revue nominale Stage22/26/27/28 puis Stage30/31/32 et garanties #215.

104 tâches identifiées : 21 clôturées, 83 encore ouvertes ; 21/83. M32-075 [x] scoped qualifiée ; M32-007/050/078 [ ]. #35/#215 DRAFT NON_ADMITTED, quatre REVIEW non admises. M3.2 IN_PROGRESS_NOT_ACCEPTED ; PRODUCT_FIRST_PARALLEL_SAFETY.
STOP Writer/R1–R9 NOT_PROVEN ; P4 STOP ; G2B NOT_ACCEPTED ; G2C NOT_AUTHORIZED ; G3 STOP_UNAVAILABLE ; PENDING_EXTERNAL_ATTESTATION(21/3/2), prospective NOT_STARTED ; R2 STOP, R3 partiel, D3c conception, D3b-4/5, D3b-5 STOP ; main/WAL/SHM, live SQLite WAL-index et ABA NOT_PROVEN ; glib #160 OPEN_NOT_REMEDIATED. STOP v6/v7, M:\Fabulaxiom, Greenfield, backups, IPC writer, 007, Hello, recovery.
Nouvelle CI HEAD exacte et postmain indépendante requises.
