# M32-079 — Quatre temporalités, deux univers et plusieurs romans

Le 12 décembre 2026, la [postmain indépendante de #494](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/48926174988/job/150477098430) a réussi sur `4910cbd85d9fe4be1e1d0bf2bf0fd07e3ed68e3a`. Le [journal de la revue](https://github.com/LaurentCOLL1/Fabulaxiom/issues/38#issuecomment-7648882951) distingue les cas nommés des résultats de suite.

## Ce que les exemples établissent

| Critère | Constat | Preuve |
|---|---|---|
| Quatre temporalités | Dans chaque univers, A porte une date exacte, B une approximation, C une relation temporelle et D une date inconnue. Les deux romans restent distincts. | Vitest, étape 36. Atelier, cas 49 et 50 relus. |
| Calendriers sans correspondance | Changer le calendrier et inverser la narration ne crée aucune relation entre A et D. Une relation déclarée reste valable. Les libellés de deux calendriers distincts restent attachés à leur version. | Vitest, étape 36. Rust, étape 55. Atelier, cas 65 relu. |
| Événement sans date | Une ancre dont la date est inconnue reste distincte d’un événement sans ancre. Aucun libellé de date n’est inventé. | Code des cas 45 et 66 et résultat global de la suite à l’étape 35. |
| Anciennes scènes | Le service conserve les références de révisions historiques, distinctes du HEAD des scènes des deux romans. Les essais Chromium montrent la sélection explicite de références. | Rust et Chromium, étapes 55 et 44. |

## Résultats individuels sur le commit fusionné

[Étape 36, Vitest](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/48926174988/job/150477098430#step:36:1) — deux résultats nominatifs retenus dans `src/m32WorldOrderIsolation.test.tsx`.

- `accepts homonymous anchors, precedence IDs and scene IDs in SEPARATE Universes`
- `does not infer chronology from four time kinds, cross-novel narration or source revision`

[Étape 55, Rust](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/48926174988/job/150477098430#step:55:1) — quatre résultats « ok ».

- `m32_manual_chronology::tests::author_explicitly_creates_all_four_time_kinds_without_conversion`
- `m32_manual_chronology::tests::historical_revision_reference_is_not_current_head_and_obeys_scope`
- `m32_p2b_fixture_chronology_actor::tests::p3h_shared_two_novel_golden_matches_ram_revision_owners_and_partial_order`
- `world_time_schema_tests::fictitious_dates_are_never_converted_to_gregorian_or_total_order`

[Étape 44, Chromium](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/48926174988/job/150477098430#step:44:1) — trois cas observés deux fois chacun.

- `33-explicit-historical-scene-revision-select-and-create`
- `37-second-novel-historical-revision-selected-without-world-order`
- `86-p3f-two-invented-novels-immutable-revision-witness`

## Résultat de suite et inspection des sources

L’[étape 35](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/48926174988/job/150477098430#step:35:1) rapporte 813 tests réussis sur 813 et une suite réussie de 67 tests pour `src/m32FictionalEventManualWorkshop.test.tsx`. Le fichier contient 67 déclarations statiques. Les cas 45, 49, 50, 65 et 66 ont été relus. Le journal ne donne pas de verdict individuel pour ces cinq cas.

- [src-tauri/src/m32_manual_chronology.rs](https://github.com/LaurentCOLL1/Fabulaxiom/blob/4910cbd85d9fe4be1e1d0bf2bf0fd07e3ed68e3a/src-tauri/src/m32_manual_chronology.rs) — `4bf9c930d3bbd606abd3e2bad166b35742a5cbdf`
- [src-tauri/src/m32_p2b_fixture_chronology_actor.rs](https://github.com/LaurentCOLL1/Fabulaxiom/blob/4910cbd85d9fe4be1e1d0bf2bf0fd07e3ed68e3a/src-tauri/src/m32_p2b_fixture_chronology_actor.rs) — `9c2fa77968026ddd0ee1d3d32134eb4381db437a`
- [src-tauri/src/world_time_schema_tests.rs](https://github.com/LaurentCOLL1/Fabulaxiom/blob/4910cbd85d9fe4be1e1d0bf2bf0fd07e3ed68e3a/src-tauri/src/world_time_schema_tests.rs) — `0b964445de7e414642954e5300d6fd4a97ba71ab`
- [src/m32FictionalEventManualWorkshop.test.tsx](https://github.com/LaurentCOLL1/Fabulaxiom/blob/4910cbd85d9fe4be1e1d0bf2bf0fd07e3ed68e3a/src/m32FictionalEventManualWorkshop.test.tsx) — `0b5fba8787cf98ec719b21a9e2487ac756693185`
- [src/m32WorldOrderIsolation.test.tsx](https://github.com/LaurentCOLL1/Fabulaxiom/blob/4910cbd85d9fe4be1e1d0bf2bf0fd07e3ed68e3a/src/m32WorldOrderIsolation.test.tsx) — `b059d354e34c0a3fce21d7bdee64491e8cc1740d`
- [tools/m32_browser_interaction.cjs](https://github.com/LaurentCOLL1/Fabulaxiom/blob/4910cbd85d9fe4be1e1d0bf2bf0fd07e3ed68e3a/tools/m32_browser_interaction.cjs) — `e1a6c2b3af582032de3dfdadeaa9eb877bb98f60`

## Décision proposée

M32-079_TWO_UNIVERSES_FOUR_KINDS_FIXTURE_SCOPED. L’évaluation réunit plusieurs fixtures fictives distinctes. Elle ne démontre ni l’édition de correspondances entre calendriers, ni un parcours intégré, ni la réouverture, ni l’ordre de révélation au lecteur. M32-060/064/068/078/083 restent ouvertes. Aucune admission du writer, du profil opérateur ou de données réelles.

37/67 qualifiées sur main et 38/66 sur la branche candidate. Une CI sur le nouveau HEAD et une postmain indépendante restent nécessaires. M3.2 IN_PROGRESS_NOT_ACCEPTED. PRODUCT_FIRST_PARALLEL_SAFETY. Tous les STOP sont maintenus.
