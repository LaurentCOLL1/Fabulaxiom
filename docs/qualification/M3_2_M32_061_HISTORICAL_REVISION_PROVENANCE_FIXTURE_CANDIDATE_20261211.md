# M32-061 — provenance de révision historique (sources et fixtures)

11/12/2026 — #491 MERGED ; postmain #48858300990 SUCCESS push exact 599ff554071495b98d690eca315486c2b40309e0 job #150241989626 ; étape 55 SUCCESS ; #38 #7632776859 ; revue #38 #7632801568.

## Portée vérifiée
La fixture RAM à deux romans résout la révision historique via scène, chapitre et roman, vérifie le HEAD courant distinct, conserve les références d'ancres et refuse les sources étrangères. r4 demeure la référence historique du deuxième roman alors que r5 est HEAD. La fixture facts distincte atteste une citation inchangée après changement du HEAD ; elle ne prouve pas une édition de scène suivie d'un rafraîchissement intégré de l'événement. Pas de montage UI, restart, writer natif, runtime ni recette opérateur. M32-064/068/079/083 restent ouvertes.

## Sources exactes
- src-tauri/src/m32_manual_chronology.rs : c5542fed19b338752563f144a9484a34f9f79688
- src-tauri/src/m32_p2b_fixture_chronology_actor.rs : 9c2fa77968026ddd0ee1d3d32134eb4381db437a
- src-tauri/src/world_time_schema_tests.rs : 0b964445de7e414642954e5300d6fd4a97ba71ab
- src-tauri/src/facts.rs : dd9eb4ce6312010f150eead9f61e34c82a08f81c

## Cas nominatifs existants observés — étape 55
- m32_manual_chronology::tests::historical_revision_reference_is_not_current_head_and_obeys_scope
- m32_p2b_fixture_chronology_actor::tests::p2n_two_novels_historical_sources_make_one_partial_world_order
- m32_p2b_fixture_chronology_actor::tests::p3h_shared_two_novel_golden_matches_ram_revision_owners_and_partial_order
- world_time_schema_tests::original_revision_ownership_is_independent_of_current_head
- facts::tests::cited_historical_revision_read_is_exact_even_after_head_change

Logs https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/48858300990/job/150241989626. Aucun nouveau test fonctionnel.

## Décision proposée
M32-061_HISTORICAL_REVISION_PROVENANCE_FIXTURE_SCOPED ; SOURCE_AND_FIXTURE_ONLY ; SEPARATE_FACTS_HEAD_CHANGE_ONLY ; NO_RUNTIME_ADMISSION ; NEW_HEAD_CI_AND_POSTMAIN_REQUIRED. 35/69 main qualifié, 36/68 candidat. M3.2 IN_PROGRESS_NOT_ACCEPTED ; PRODUCT_FIRST_PARALLEL_SAFETY ; Writer/R1–R9 NOT_PROVEN ; P4 STOP ; G2B NOT_ACCEPTED ; G2C NOT_AUTHORIZED ; G3 STOP_UNAVAILABLE ; PENDING_EXTERNAL_ATTESTATION(21/3/2), prospective NOT_STARTED ; R2 STOP, R3 partiel, D3c conception, D3b-4/5, D3b-5 STOP ; main/WAL/SHM, live SQLite WAL-index et ABA NOT_PROVEN ; glib #160 OPEN_NOT_REMEDIATED. STOP v6/v7, M:\Fabulaxiom, Greenfield, backups, IPC writer, 007, Hello, recovery. #35/#215 DRAFT NON_ADMITTED. FUTURE_POSTMAIN_REQUIRED.
