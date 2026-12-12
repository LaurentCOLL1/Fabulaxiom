# M32-060 — Comparer deux dates de calendriers fictifs

## Décision proposée le 12 décembre 2026

La candidature porte sur le rapport déclaré par l’auteur entre **deux dates exactes de calendriers distincts du même univers**, dans une vue fictive en mémoire. Sans déclaration, la réponse reste `Indeterminate`. Aucun calcul ne transforme une date d’un calendrier en date d’un autre calendrier.

## Preuve sur main après #496

Le [job Windows #150607879633](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/48966665451/job/150607879633#step:55:1) du push #48966665451 a réussi le 12 décembre sur `1fa67afcf77d520a43541e901b83f316974786bd`. Le journal de l’étape 55, « Rust tests from lockfile », contient le résultat nommé suivant.

```text
test m32_p2_fixture_chronology_service::tests::p2_preopened_fixture_service_preserves_historical_source_and_partial_order ... ok
```

Le [fichier Rust relu à ce SHA](https://github.com/LaurentCOLL1/Fabulaxiom/blob/1fa67afcf77d520a43541e901b83f316974786bd/src-tauri/src/m32_p2_fixture_chronology_service.rs) correspond au blob `64225c7ac227c10b4ab00c4ab4488bad3a570979`. Le [journal #38](https://github.com/LaurentCOLL1/Fabulaxiom/issues/38#issuecomment-7650754425) consigne la revue. Les observations ci-dessous proviennent des assertions de ce cas unique.

| Situation dans la fixture | Résultat observé |
|---|---|
| Même libellé de date pour a1 et a3, calendriers cal2 et cal1 | Ordre indéterminé avant toute déclaration |
| L’auteur déclare a1 après a3 | La lecture directe donne Greater et la lecture inverse Less |
| Nouvelle déclaration en sens inverse avec égalité | Refus et conservation du rapport initial |
| Autre date a4 du calendrier cal1 | Aucun rapport déduit entre a1 et a4 |
| Date non exacte, calendriers identiques ou sélection absente dans l’autre univers | Déclaration refusée |
| Nouvelle vue après la déclaration | Ancres et précédences inchangées, rapport de nouveau indéterminé |

## Limites

`AuthorCalendarMap` conserve le rapport en mémoire pour la durée de la vue. L’unité de comparaison est la date identifiée par univers, calendrier et libellé exact. La lecture inverse restitue le même rapport. La preuve ne couvre ni une conversion générale, ni une interface de saisie, ni la persistance, ni l’admission opérateur ou writer.

La CI Windows de la candidature et la postmain indépendante de son éventuelle fusion restent requises. M3.2 reste IN_PROGRESS_NOT_ACCEPTED. Tous les STOP sont maintenus.
