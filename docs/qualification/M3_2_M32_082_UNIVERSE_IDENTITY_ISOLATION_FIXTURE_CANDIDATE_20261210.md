# M32-082 — isolation des Universes et identités (fixtures)

10/12/2026 — #488 MERGED ; postmain #48577406698 SUCCESS push exact c177da478772da65415aff40ba2f57d4fc802e74 job #149261539488 ; étapes 55 et 36 SUCCESS ; #38 #7594300261 (M32-080 32e qualifiée) ; revue #38 #7594328880.

## Périmètre
Refus des foreign keys inter-Universe, anciennes révisions étrangères, sélection d'un autre Universe, injection étrangère même avec identifiants locaux identiques et doublons internes. Homonymes et IDs bruts répétés uniquement en projections synthétiques séparées. Pas de preuve de répétition des clés SQLite, montage UI, persistance/restart, writer natif, runtime ou recette opérateur. M32-061/079/083 restent ouvertes.

## Sources exactes
- src-tauri/src/m32_manual_chronology.rs : c5542fed19b338752563f144a9484a34f9f79688
- src-tauri/src/world_time_schema_tests.rs : 0b964445de7e414642954e5300d6fd4a97ba71ab
- src-tauri/src/m32_p2b_fixture_chronology_actor.rs : 9c2fa77968026ddd0ee1d3d32134eb4381db437a
- src/m32WorldOrderIsolation.test.tsx : b059d354e34c0a3fce21d7bdee64491e8cc1740d

## Étape 55 : cinq cas Rust existants observés ok
- m32_manual_chronology::tests::historical_revision_reference_is_not_current_head_and_obeys_scope
- m32_p2b_fixture_chronology_actor::tests::p2n_two_novels_historical_sources_make_one_partial_world_order
- m32_p2b_fixture_chronology_actor::tests::p3h_shared_two_novel_golden_matches_ram_revision_owners_and_partial_order
- world_time_schema_tests::foreign_keys_reject_cross_universe_calendar_anchor_and_precedence
- world_time_schema_tests::precedence_evidence_must_refer_to_historical_revision_in_same_universe

## Étape 36 : quatre cas Vitest existants observés M32_NAMED_VITEST_CASE_PASS
src/m32WorldOrderIsolation.test.tsx :
- accepts homonymous anchors, precedence IDs and scene IDs in SEPARATE Universes
- refuses the other Universe selection before any partial proof or history leaks
- refuses injected foreign anchor, edge or novel scene even with identical local IDs
- refuses same-Universe duplicate identities instead of accepting homonyms as aliases

Logs https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/48577406698/job/149261539488. Observations historiques P3bn, suite et named cases conservées sans promotion rétroactive. Aucun nouveau test fonctionnel.

## Décision proposée
M32-082_UNIVERSE_IDENTITY_ISOLATION_FIXTURE_SCOPED ; SOURCE_AND_FIXTURE_ONLY ; SYNTHETIC_REPEATED_IDS_ONLY ; NO_RUNTIME_ADMISSION ; NEW_HEAD_CI_AND_POSTMAIN_REQUIRED. 32/72 main qualifié, 33/71 candidat. M3.2 IN_PROGRESS_NOT_ACCEPTED ; PRODUCT_FIRST_PARALLEL_SAFETY ; Writer/R1–R9 NOT_PROVEN ; P4 STOP ; G2B NOT_ACCEPTED ; G2C NOT_AUTHORIZED ; G3 STOP_UNAVAILABLE ; PENDING_EXTERNAL_ATTESTATION(21/3/2), prospective NOT_STARTED ; R2 STOP, R3 partiel, D3c conception, D3b-4/5, D3b-5 STOP ; main/WAL/SHM, live SQLite WAL-index et ABA NOT_PROVEN ; glib #160 OPEN_NOT_REMEDIATED. STOP v6/v7, M:\Fabulaxiom, Greenfield, backups, IPC writer, 007, Hello, recovery. #35/#215 DRAFT NON_ADMITTED. FUTURE_POSTMAIN_REQUIRED.
