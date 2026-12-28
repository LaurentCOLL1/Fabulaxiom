# M32-038 — Décision de préparer une référence prospective

**28 décembre 2026 · Candidature documentaire · SCOPED_CLOSURE_CANDIDATE**

L’opérateur a choisi de préparer une nouvelle référence pour l’avenir et a adopté le protocole de contrôle en solo. La décision est consignée. La référence elle-même reste `NOT_STARTED`. L’exécution de chaque opération dépend toujours de son propre accord. La signature de risque G5 reste à obtenir.

## Ce qui établit la décision

1. [Choix de la voie B dans #36](https://github.com/LaurentCOLL1/Fabulaxiom/issues/36#issuecomment-6194062563). La préparation d’une référence future est distincte de l’authentification des cinq témoins historiques manquants.
2. [Accord consigné sur #39](https://github.com/LaurentCOLL1/Fabulaxiom/pull/39#issuecomment-6202167296). La portée est l’intégration de la politique documentaire. Ce compte rendu de conversation ne constitue ni une signature indépendante ni une autorisation Windows.
3. [Relevé de coordination #38](https://github.com/LaurentCOLL1/Fabulaxiom/issues/38#issuecomment-6202332112). La politique restait conditionnée à la réconciliation par #37, dont la CI était alors en cours. Les contrôles terminaux ci-dessous lèvent cette seule incertitude. Le parent de #37 est exactement le squash de #39.
4. [Mise à jour des préambules par #41](https://github.com/LaurentCOLL1/Fabulaxiom/pull/41/files). Les documents distinguent l’état initial de proposition et la décision adoptée. Les deux fichiers sur [main après #572](https://github.com/LaurentCOLL1/Fabulaxiom/commit/fef2dbc68a80ab351a10ed23a42c8f10671b89fa) ont les mêmes identifiants Git que dans #41.

| Document de référence | Identifiant du contenu |
|---|---|
| [Décision prospective](https://github.com/LaurentCOLL1/Fabulaxiom/blob/fef2dbc68a80ab351a10ed23a42c8f10671b89fa/docs/qualification/M3_2_PROSPECTIVE_TRUST_BASELINE_DECISION.md) | `e0db478e50384e17caf25ff4106315868dfb45c1` |
| [Contrôles de l’opérateur unique](https://github.com/LaurentCOLL1/Fabulaxiom/blob/fef2dbc68a80ab351a10ed23a42c8f10671b89fa/docs/qualification/M3_2_SOLO_OPERATOR_COMPENSATING_CONTROLS.md) | `b97045bf9b144b1dd1946ad373ded5350bfb2ca0` |

La politique `SOLO_OPERATOR_COMPENSATING_CONTROLS` vaut uniquement pour la préparation prospective. Le statut retenu est `APPROVED_POLICY_ONLY`. La fiche de revue humaine reste `AWAITING_INDEPENDENT_REVIEW`. Le dossier [#36](https://github.com/LaurentCOLL1/Fabulaxiom/issues/36) reste ouvert, avec `PENDING_EXTERNAL_ATTESTATION(21/3/2)`.

## Vérification des fusions documentaires

Les six exécutions Windows sont terminées en succès à la tentative 1. Les lignes HEAD correspondent à l’événement pull_request et les lignes main au push indépendant après fusion. Chaque lien désigne le job vérifié. La CI confirme les versions intégrées. Le choix de l’opérateur provient des relevés ci-dessus.

| PR | Révision | SHA exact | CI Windows | Étapes réussies |
|---|---|---|---|---|
| [#39](https://github.com/LaurentCOLL1/Fabulaxiom/pull/39) | HEAD | `e9a1f0c64b47faca7b2b533482e99f20052b59a5` | [#38799012304](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/38799012304/job/116642843691) | 23/23 |
| [#39](https://github.com/LaurentCOLL1/Fabulaxiom/pull/39) | main | `86d1773ff32e710b719ed0ec35fb7a734de3cd75` | [#38806464803](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/38806464803/job/116668497758) | 23/23 |
| [#37](https://github.com/LaurentCOLL1/Fabulaxiom/pull/37) | HEAD | `a34495d583cc1e5b2d2463b49081c5df296959a3` | [#38806963562](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/38806963562/job/116670187052) | 23/23 |
| [#37](https://github.com/LaurentCOLL1/Fabulaxiom/pull/37) | main | `7470731669189d4b29cbcceb83bc646dac70e58b` | [#38807800706](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/38807800706/job/116673077471) | 23/23 |
| [#41](https://github.com/LaurentCOLL1/Fabulaxiom/pull/41) | HEAD | `0d7d1a8e470d65f681c4b63eadc88763babf086b` | [#38818174164](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/38818174164/job/116707959495) | 24/24 |
| [#41](https://github.com/LaurentCOLL1/Fabulaxiom/pull/41) | main | `bf9a423639ed35231928c3ec7631d348ee151fea` | [#38818932508](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/38818932508/job/116710453494) | 24/24 |

## Revue des 37 exigences ouvertes sur le parent

La seule candidature retenue est M32-038. Les 36 autres exigences sont réparties une fois chacune selon la preuve qui leur manque. Les numéros ci-dessous reprennent les suffixes de la [checklist au SHA du parent](https://github.com/LaurentCOLL1/Fabulaxiom/blob/fef2dbc68a80ab351a10ed23a42c8f10671b89fa/docs/continuity/M3_2_COMPLETION_MASTER_CHECKLIST_20261109.md).

| Exigences | Nombre | Condition encore à satisfaire |
|---|---:|---|
| 008 | 1 | Accord spécifique pour une opération Windows précisément décrite. |
| 025–027, 030–031, 097 | 6 | Provenance durable de la fermeture, interruptions internes, décision sur la récupération, dossier contradictoire et admission explicite du writer. |
| 032–036 | 5 | Cinq attestations indépendantes antérieures. Une nouvelle référence ne peut pas les produire. |
| 039–048, 085, 087, 098 | 13 | Identité et quiescence de la source, accords séparés, chaîne de conservation, restauration, préservation des originaux et décisions G2 à G6. |
| 067–068, 077, 088–091, 099 | 8 | Intégration autorisée, recette réelle et preuve de stabilité hors laboratoire. 077 reste suspendue. La CI Chromium de #572 ne mesure pas le tas de l’application. |
| 100, 102–103 | 3 | PR d’implémentation finale qualifiée et fusionnée, puis normalisation séparée et acceptation explicite. Ce dossier ne remplit aucune de ces trois conditions. |

## Limites du relevé

[Journal #38 après #572](https://github.com/LaurentCOLL1/Fabulaxiom/issues/38#issuecomment-8154771455). Au relevé, 67 exigences sont qualifiées sur main et 37 ouvertes. La branche propose 68 cases cochées et 36 ouvertes, sous réserve de sa CI Windows exacte, de la fusion protégée et de sa propre postmain. M3.2 reste `IN_PROGRESS_NOT_ACCEPTED`.

G2B NOT_ACCEPTED, G2C NOT_AUTHORIZED, G3 STOP_UNAVAILABLE. Aucun accès opérateur, aucune création de référence, aucune admission de profil, aucune sauvegarde, migration ou récupération. Aucun changement de la stratégie PRODUCT_FIRST_PARALLEL_SAFETY.
