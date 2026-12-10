# M32-062 — plusieurs romans par Universe et isolation des Universes (fixtures)

10/12/2026 — #486 fusionnée, main 2b1d8ca6336350a19850d4823597683b69c3e5da, postmain #48400769299 SUCCESS push exact SHA, job #148649535687, étapes 55 et 36 SUCCESS ; #38 #7571568525 (M32-056 30e scoped qualifiée) ; revue #38 #7571602271.

## Critère et périmètre
Contraintes cross-novel dans même Universe, rejet cross-Universe avant modification, identités homonymes distinctes. Source et fixtures SQL/Rust jetables ou projections React fictives séparées. Pas d'UI montée, writer natif, persistance/restart ni recette opérateur. Les IDs bruts répétés sont démontrés seulement dans des projections synthétiques séparées, pas dans SQLite dont les clés primaires sont globales. Les homonymes de noms en SQLite sont distincts par identité.

## Sources au SHA exact
- src-tauri/src/m32_p2b_fixture_chronology_actor.rs : 9c2fa77968026ddd0ee1d3d32134eb4381db437a ; deux romans u1, sources r2/r4 et HEAD distincts, troisième ancre incomparable, u2 isolé, refus des liens/révisions étrangers, instantanés préservés.
- src-tauri/src/world_time_schema_tests.rs : 0b964445de7e414642954e5300d6fd4a97ba71ab ; noms identiques événement/personnage/autre monde, refus du type/monde étranger et FK.
- src-tauri/sql/m3_1_world_time_v7_candidate.sql : 248bfabe27d1c409d258d5d654e891e453886197 ; FK composites et contrôle de l'ascendance de révision, PK globales.
- fixtures/m32_p3h_two_novel_historical_contract_v1.json : a29e8aa3cf9a5e5d7a4a46a3d1786ca46ed52506 ; contrat fictif partagé.
- src/m32WorldOrderIsolation.test.tsx : b059d354e34c0a3fce21d7bdee64491e8cc1740d ; projections séparées avec IDs répétés, refus des mélanges et état inchangé.
- src/M32ChronologyPreview.tsx : 28ff0108d722aa45c895f4e90b1b7206189455f8 ; décodeur scoped.
- src/M32WorldOrderComparison.tsx : db2a1e47ef7081343da6e2301cd7ffe4670526b5 ; comparaison uniquement après validation du scope.

## Étape 55 — cinq cas Rust existants observés ok
- m32_p2b_fixture_chronology_actor::tests::p2n_two_novels_historical_sources_make_one_partial_world_order
- m32_p2b_fixture_chronology_actor::tests::p3h_shared_two_novel_golden_matches_ram_revision_owners_and_partial_order
- m32_p2b_fixture_chronology_actor::tests::p2b_actor_failed_relation_rolls_back_and_refuses_cycle_and_foreign_world
- world_time_schema_tests::event_links_require_event_kind_not_display_name
- world_time_schema_tests::foreign_keys_reject_cross_universe_calendar_anchor_and_precedence

## Étape 36 — trois cas Vitest nominatifs observés M32_NAMED_VITEST_CASE_PASS
src/m32WorldOrderIsolation.test.tsx :
- accepts homonymous anchors, precedence IDs and scene IDs in SEPARATE Universes
- refuses the other Universe selection before any partial proof or history leaks
- refuses injected foreign anchor, edge or novel scene even with identical local IDs

Logs https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/48400769299/job/148649535687 .
Aucun nouveau test fonctionnel. M32-082 reste ouverte (validation plus large IDs homogènes/runtime), M32-061/059/058 restent ouvertes.

## Décision proposée
M32-062_MULTI_NOVEL_UNIVERSE_FIXTURE_SCOPED ; SOURCE_AND_FIXTURE_ONLY ; SYNTHETIC_REPEATED_IDS_ONLY ; NO_RUNTIME_ADMISSION ; NEW_HEAD_CI_AND_POSTMAIN_REQUIRED. 30/74 main qualifié ; 31/73 seulement candidat. M3.2 IN_PROGRESS_NOT_ACCEPTED ; PRODUCT_FIRST_PARALLEL_SAFETY ; Writer/R1–R9 NOT_PROVEN ; P4 STOP ; G2B NOT_ACCEPTED ; G2C NOT_AUTHORIZED ; G3 STOP_UNAVAILABLE ; PENDING_EXTERNAL_ATTESTATION(21/3/2), prospective NOT_STARTED ; R2 STOP, R3 partiel, D3c conception, D3b-4/5, D3b-5 STOP ; main/WAL/SHM, live SQLite WAL-index et ABA NOT_PROVEN ; glib #160 OPEN_NOT_REMEDIATED. STOP v6/v7, M:\Fabulaxiom, Greenfield, backups, IPC writer, 007, Hello, recovery. #35/#215 DRAFT NON_ADMITTED. FUTURE_POSTMAIN_REQUIRED.
