# M32-059 — quatre modes temporels (sources et fixtures)

11/12/2026 — #490 MERGED ; postmain #48670685670 SUCCESS push exact 1364531c793fcf9d0061308f37119405018e878a job #149595594602 ; étapes 55 et 36 SUCCESS ; #38 #7609764969 ; revue #38 #7609792360.

## Portée vérifiée
Dates exactes en calendrier fictif, fenêtre approximative ouverte avec précision textuelle, relatif et inconnu ; rejets des dates ambiguës ou incohérentes et calendriers étrangers ; aucune conversion grégorienne ni ordre automatique. Source list_anchors restitue les champs exact_label, window_start_text, window_end_text, precision_text sans coercition. La fixture atteste une borne ouverte et précision, pas une recette UI complète à deux bornes. Pas de mapping intercalendrier, montage UI, restart, writer natif, runtime ni recette opérateur. M32-060/079/083 restent ouvertes.

## Sources exactes
- src-tauri/src/m32_manual_chronology.rs : c5542fed19b338752563f144a9484a34f9f79688
- src-tauri/src/world_time_schema_tests.rs : 0b964445de7e414642954e5300d6fd4a97ba71ab
- src/m32WorldOrderIsolation.test.tsx : b059d354e34c0a3fce21d7bdee64491e8cc1740d

## Cas nominatifs existants observés
Étape 55 :
- m32_manual_chronology::tests::author_explicitly_creates_all_four_time_kinds_without_conversion
- m32_manual_chronology::tests::strict_guards_refuse_foreign_universe_and_ambiguous_dates
- world_time_schema_tests::fictitious_dates_are_never_converted_to_gregorian_or_total_order

Étape 36 : src/m32WorldOrderIsolation.test.tsx :: does not infer chronology from four time kinds, cross-novel narration or source revision

Logs https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/48670685670/job/149595594602. Aucun nouveau test fonctionnel.

## Décision proposée
M32-059_FOUR_TIME_KINDS_FIXTURE_SCOPED ; SOURCE_AND_FIXTURE_ONLY ; OPEN_APPROXIMATE_WINDOW_ONLY ; NO_RUNTIME_ADMISSION ; NEW_HEAD_CI_AND_POSTMAIN_REQUIRED. 34/70 main qualifié, 35/69 candidat. M3.2 IN_PROGRESS_NOT_ACCEPTED ; PRODUCT_FIRST_PARALLEL_SAFETY ; Writer/R1–R9 NOT_PROVEN ; P4 STOP ; G2B NOT_ACCEPTED ; G2C NOT_AUTHORIZED ; G3 STOP_UNAVAILABLE ; PENDING_EXTERNAL_ATTESTATION(21/3/2), prospective NOT_STARTED ; R2 STOP, R3 partiel, D3c conception, D3b-4/5, D3b-5 STOP ; main/WAL/SHM, live SQLite WAL-index et ABA NOT_PROVEN ; glib #160 OPEN_NOT_REMEDIATED. STOP v6/v7, M:\Fabulaxiom, Greenfield, backups, IPC writer, 007, Hello, recovery. #35/#215 DRAFT NON_ADMITTED. FUTURE_POSTMAIN_REQUIRED.
