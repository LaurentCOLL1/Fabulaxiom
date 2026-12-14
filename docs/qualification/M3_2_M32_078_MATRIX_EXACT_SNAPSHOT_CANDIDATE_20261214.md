# M32-078 — Audit de la matrice des preuves sur #504

**14 décembre 2026 · Candidat documentaire · OPEN_NOT_ACCEPTED**

Parent [#504](https://github.com/LaurentCOLL1/Fabulaxiom/pull/504), SHA `bb0e331a080897d9fcf912bee414348bf69733fa`. La [CI Windows indépendante #49197119773](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/49197119773/job/151345652019#step:32:1) est terminée avec succès sur ce SHA. L’étape 31 vérifie la checklist et l’étape 32 la matrice de 104 exigences. Les 42 contrôles de traçabilité existants ont aussi réussi localement sur les fichiers Git de ce parent.

| Fichier vérifié au SHA du parent | Blob Git |
| --- | --- |
| [M3_2_COMPLETION_MASTER_CHECKLIST_20261109.md](https://github.com/LaurentCOLL1/Fabulaxiom/blob/bb0e331a080897d9fcf912bee414348bf69733fa/docs/continuity/M3_2_COMPLETION_MASTER_CHECKLIST_20261109.md) | `5cb9e201beab0202439f7f7b9552cd1d76f06531` |
| [M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json](https://github.com/LaurentCOLL1/Fabulaxiom/blob/bb0e331a080897d9fcf912bee414348bf69733fa/docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json) | `14a58d74f6093adf4f67e1ce506841aa9a059697` |
| [M3_2_M32_078_ACCEPTED_PROOF_GAPS_20261122.json](https://github.com/LaurentCOLL1/Fabulaxiom/blob/bb0e331a080897d9fcf912bee414348bf69733fa/docs/qualification/M3_2_M32_078_ACCEPTED_PROOF_GAPS_20261122.json) | `6c491ec49edf8254367b5164483c7063ecb346cd` |

Les trois fichiers concordent sur 104 identifiants uniques. Les critères de la checklist et les 18 cibles de vérification distinctes ont été rapprochés avec l’arbre Git du parent. Chaque ligne précise une attente et une cible.

- **41 lignes qualifiées dans la checklist de #504.** Toutes ont un SHA, une date, un run, un job, une étape, un lien vers le journal et une portée. La provenance reste attachée au commit de chaque preuve, avec 18 observations principales de type push et 23 de type pull request.
- **63 lignes ouvertes dans la checklist de #504.** Chacune figure dans le registre des écarts. La preuve attendue et la cible concordent avec la matrice. Les champs d’exécution acceptée restent vides et les étapes partielles historiques restent distinctes des preuves acceptées.
- **M32-054** a été qualifiée ensuite sur le SHA de #504. La checklist à 42/62 est en revue dans [#505](https://github.com/LaurentCOLL1/Fabulaxiom/pull/505). [Preuve dans le journal #38](https://github.com/LaurentCOLL1/Fabulaxiom/issues/38#issuecomment-7687216433).

Le contrôle confirme la correspondance des documents de #504 et l’existence des références enregistrées. Il ne rejoue pas les campagnes précédentes. Avant de proposer la clôture documentaire de M32-078, réconcilier la matrice et le registre avec le prochain parent qualifié, puis vérifier les contrôles existants au HEAD exact et sur la CI indépendante du push. M3.2 reste `IN_PROGRESS_NOT_ACCEPTED`. Tous les STOP restent actifs.
