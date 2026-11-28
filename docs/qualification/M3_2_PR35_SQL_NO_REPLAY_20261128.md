# PR #35 — disposition SQL source-only

28/11/2026 — SOURCE_ONLY_CANDIDATE_UNQUALIFIED ; KEEP_CURRENT_NO_REPLAY ; NO_RUNTIME_ADMISSION ; NO_SQL_EXECUTION. Parent main `f06fcb2cbce05955b59c791cf763cc2a84c2bcd3`, #440 CI #46128070391 et postmain #46145278732 SUCCESS exacts. PR #35 HEAD `41ce7b915e76d22785d53d7fffe288d113dd0bf5`.

Les cinq blobs SQL identiques de l'inventaire 84 chemins restent conservés sans replay. Pour `src-tauri/sql/m3_2_chronology_decisions_candidate.sql`, ancien blob `fbd2a6244e6356a68e4fa707a7395fcbafe0449e` et actuel `786dc766769467ab6bf3243971855da31ff0dfbd` : 108 lignes non vides hors commentaires strictement identiques ; remplacer uniquement le commentaire de portée fixture actuel par son ancienne ligne reconstitue exactement le texte historique lu sur GitHub. Les commentaires actuels renforcent la restriction à des fixtures jetables, jamais opérateur. Nouveau garde candidat de reconstruction Git SHA-1 (lecture texte uniquement), aucun ancien SQL exécuté ou restauré. Décision proposée pour ces six chemins : conserver main sans reprise. Aucune parité comportementale globale ni migration autorisée.

M32-007 [ ] ; M32-050 [ ] ; M32-078 [ ] ; 21/83. Les 78 autres chemins #35 restent à décider selon leurs dossiers et preuves ; #35/#215 DRAFT NON_ADMITTED. Tous STOP maintenus. Nouvelle CI exacte et postmain obligatoires.
