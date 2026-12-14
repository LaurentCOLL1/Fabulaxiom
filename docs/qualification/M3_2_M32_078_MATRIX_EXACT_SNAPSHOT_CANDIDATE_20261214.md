# Qualification documentaire M32-078 sur #506

DOCUMENTARY_MATRIX_SNAPSHOT_ONLY · 2026-12-14 SHA=ff74ca32b8e558c83687a3aace94396fb25fc5c9 RUN=#49327830486 JOB=#151788445912 · STEP=31 SUCCESS (24 contrôles) · STEP=32 SUCCESS (42 contrôles) · #38 #7707178900 · NO_RUNTIME_ADMISSION. Les 104 critères, leurs cibles et les écarts concordent sur l’instantané de #506 (43/61). Les preuves de chaque exigence gardent leur provenance propre. Les contrôles Windows ont validé deux fois le même arbre, sur le HEAD de la PR puis sur le push indépendant. La présente décision porte le décompte des qualifications à 44 sur 104. Les 60 autres lignes gardent leur écart ouvert. [CI de la PR](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/49312278756/job/151732749082#step:32:1) · [CI indépendante](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/49327830486/job/151788445912#step:32:1) · [Journal #38](https://github.com/LaurentCOLL1/Fabulaxiom/issues/38#issuecomment-7707178900)

# M32-078 — Matrice après la qualification de M32-086

**14 décembre 2026 · Candidat documentaire · OPEN_NOT_ACCEPTED**

La postmain indépendante de #505 a validé les étapes 31 et 32 sur la checklist publiée à 42/62. L’étape 44 a établi la preuve M32-086. La présente branche reporte cette seule clôture. [CI Windows](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/49213271663/job/151397724704#step:44:1) · [Journal #38](https://github.com/LaurentCOLL1/Fabulaxiom/issues/38#issuecomment-7702717878)

La checklist, la matrice et le registre de la branche concordent sur 104 identifiants, 43 qualifications et 61 écarts. Les lignes qualifiées renvoient à 20 observations principales de type push et à 23 de type pull request. Les écarts comprennent 7 preuves de portée limitée à produire, 39 exigences liées aux preuves R1/G2 et 15 dont l’exécution réelle reste à autoriser. La CI du HEAD de cette branche et la postmain sur le futur commit fusionné restent requises pour M32-078.

Les 67 contrôles existants de checklist, de traçabilité et de rapprochement ciblé ont réussi localement. Les 19 fichiers cibles existent dans l’arbre. Les blobs de cette réconciliation sont `66b1b77f4b46a7727e6cc97fddd944edf8053c08` (checklist), `4fe0452ba15a2cdbbcab7c13de909b9e196ecdfd` (matrice) et `ad27a3b26575fb9f2b89a51685103f1195bac699` (registre).

## Relevé historique sur #505

**14 décembre 2026 · Candidat documentaire · OPEN_NOT_ACCEPTED**

Parent [#505](https://github.com/LaurentCOLL1/Fabulaxiom/pull/505), SHA `4cb1b6045c39832f7541f187b8126e025d48b721`. La [CI Windows de la PR](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/49210311732/job/151388252058#step:32:1) a réussi sur son HEAD exact, avec un arbre Git identique à celui du parent fusionné. Les étapes 31 et 32 ont validé la checklist et la matrice. La [CI indépendante du parent fusionné](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/49213271663/job/151397724704) était en cours au [relevé de fusion](https://github.com/LaurentCOLL1/Fabulaxiom/issues/38#issuecomment-7687714932).

| Fichier vérifié au SHA du parent | Blob Git |
| --- | --- |
| [M3_2_COMPLETION_MASTER_CHECKLIST_20261109.md](https://github.com/LaurentCOLL1/Fabulaxiom/blob/4cb1b6045c39832f7541f187b8126e025d48b721/docs/continuity/M3_2_COMPLETION_MASTER_CHECKLIST_20261109.md) | `38151abd8100fecfe6470af526b1c5212c766064` |
| [M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json](https://github.com/LaurentCOLL1/Fabulaxiom/blob/4cb1b6045c39832f7541f187b8126e025d48b721/docs/qualification/M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json) | `02d2aaa8eb8231d2fdb659b92de7f83c4b8ae49c` |
| [M3_2_M32_078_ACCEPTED_PROOF_GAPS_20261122.json](https://github.com/LaurentCOLL1/Fabulaxiom/blob/4cb1b6045c39832f7541f187b8126e025d48b721/docs/qualification/M3_2_M32_078_ACCEPTED_PROOF_GAPS_20261122.json) | `895f1a2f455cd6b2a57a1acbd56a85a3a629f5db` |

Les trois fichiers concordent sur **104 identifiants uniques**, avec **42 preuves qualifiées et 62 écarts ouverts**. Les 104 critères concordent et les 19 cibles distinctes existent dans l’arbre Git. Les 42 contrôles de traçabilité existants ont réussi localement sur ces fichiers.

- Chaque ligne qualifiée contient le SHA d’origine de sa preuve, la date, le run, le job, l’étape, les liens vers les journaux, le périmètre et le résultat. La provenance demeure attachée à son exécution d’origine. 19 enregistrements principaux sont issus de push et 23 de pull requests.
- Chaque ligne ouverte précise le contrôle restant, la cible et la condition applicable. Les champs d’exécution acceptée restent vides. Les 62 écarts se répartissent en 7 preuves de portée limitée à produire, 39 exigences liées à des preuves R1/G2 indépendantes et 16 exigences dont l’exécution réelle reste à autoriser.
- M32-054 figure dans les 42 preuves qualifiées. M32-086 reste parmi les 62 lignes ouvertes jusqu’à l’observation des deux résultats Chromium dans la CI indépendante de #505.

La candidature concerne la tenue de la matrice. Après le succès de la postmain de #505, rapprocher la checklist et le registre avec la qualification M32-086 si elle est attestée. Présenter M32-078 dans la PR suivante avec les preuves exactes et vérifier les contrôles existants au nouveau HEAD puis sur le push indépendant. M3.2 reste `IN_PROGRESS_NOT_ACCEPTED`. Tous les STOP restent actifs.

## Audit précédent sur #504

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
