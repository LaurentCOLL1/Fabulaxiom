# M32-053 — Création et lecture des calendriers fictifs par univers

Revue du 12/12/2026. La [PR #493](https://github.com/LaurentCOLL1/Fabulaxiom/pull/493) a été fusionnée sur `d21cc871eb5facdc9a88ec7d2e2e1f0da5a65ed3`. La [postmain indépendante du 11/12/2026](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/48878765002/job/150314420072#step:55:1) a réussi sur ce SHA. Le journal [#38](https://github.com/LaurentCOLL1/Fabulaxiom/issues/38#issuecomment-7639811106) consigne les quatre résultats nominatifs.

## Périmètre observé

Le service de test crée les calendriers avec le nom et la définition de l’auteur. La lecture filtre sur l’identifiant d’univers et trie par identifiant de calendrier pour l’affichage. Le second univers est d’abord vide. Deux calendriers « Marées » coexistent ensuite avec des définitions distinctes, deux lunes dans le premier univers et sept dans le second.

La création de l’ancre du premier univers échoue avec la référence étrangère `cal3`. Elle réussit avec `cal2` et restitue « Marée XII, seconde lune » sans conversion grégorienne. Les contrôles couvrent aussi les doublons, les dates exactes incomplètes et le refus interunivers au niveau du schéma.

## Sources vérifiées au commit fusionné

- `src-tauri/src/m32_manual_chronology.rs` — `4bf9c930d3bbd606abd3e2bad166b35742a5cbdf`
- `src-tauri/src/m32_p2_fixture_chronology_service.rs` — `2057aec06aa00267b0988ade8db1fee064daf1fd`
- `src-tauri/src/world_time_schema_tests.rs` — `0b964445de7e414642954e5300d6fd4a97ba71ab`

## Cas Rust observés avec le résultat « ok »

- `m32_manual_chronology::tests::author_explicitly_creates_all_four_time_kinds_without_conversion`
- `m32_manual_chronology::tests::strict_guards_refuse_foreign_universe_and_ambiguous_dates`
- `m32_p2_fixture_chronology_service::tests::p2_preopened_fixture_service_preserves_historical_source_and_partial_order`
- `world_time_schema_tests::foreign_keys_reject_cross_universe_calendar_anchor_and_precedence`

## Décision proposée

M32-053_CALENDAR_UNIVERSE_FIXTURE_SCOPED. La proposition porte sur les sources et les fixtures jetables en mémoire. Elle exclut la comparaison entre calendriers, la réouverture, l’interface montée et l’admission du writer ou du profil opérateur. M32-060/064/068/079/083 restent ouvertes.

Le décompte passe de 36/68 sur main à 37/67 sur la branche candidate. La qualification exige une CI réussie sur le nouveau HEAD et une postmain indépendante. M3.2 IN_PROGRESS_NOT_ACCEPTED. PRODUCT_FIRST_PARALLEL_SAFETY. Tous les STOP sont maintenus.
