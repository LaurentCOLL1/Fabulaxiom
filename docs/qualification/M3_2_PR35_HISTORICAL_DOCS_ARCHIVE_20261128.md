# PR #35 — conservation de 26 documents historiques sans replay

28/11/2026 — SOURCE_ONLY_CANDIDATE_UNQUALIFIED ; ARCHIVE_AT_OLD_SHA_NO_REPLAY ; NO_RUNTIME_ADMISSION. Parent main `0578020c8b0eac4459fe8939b80032dc02017322` ; PR #35 HEAD `41ce7b915e76d22785d53d7fffe288d113dd0bf5`. Arbres récursifs non tronqués : 26/26 SHA historiques concordants, 26/26 chemins absents de main. Consultation de l'ouverture et de la fin de chacun des 26 textes au HEAD historique ; revue de périmètre et de statut seulement, pas audit intégral de chaque assertion.

| Chemin | Blob historique | Décision candidate |
| --- | --- | --- |
| `docs/qualification/M3_2_ACTIVATION_MARKER_INVENTORY.md` | `b5529fc9bdcec01478600e699ef0b547e7f8d560` | ARCHIVE_AT_OLD_SHA_NO_REPLAY |
| `docs/qualification/M3_2_APPEND_ONLY_SUPERSESSION_DESIGN.md` | `28a93cb252bdef2b8aba68d3ec369dceccdd83b2` | ARCHIVE_AT_OLD_SHA_NO_REPLAY |
| `docs/qualification/M3_2_DIRECT_READONLY_CUSTODY.md` | `a82b76e5e55c57d3462ebfc081c0ece786a94b79` | ARCHIVE_AT_OLD_SHA_NO_REPLAY |
| `docs/qualification/M3_2_EXTERNAL_ATTESTATION_RESOLUTION_MATRIX.md` | `673fd153df11b479f7bb4893fc8b54c7826f1464` | ARCHIVE_AT_OLD_SHA_NO_REPLAY |
| `docs/qualification/M3_2_INDEPENDENT_AUTHORITY_GATE.md` | `0d5793f2250a2a9b8f2e23ed3c6a50b15177c99c` | ARCHIVE_AT_OLD_SHA_NO_REPLAY |
| `docs/qualification/M3_2_ISOLATED_IPC_PREFLIGHT.md` | `2b2bd2bbc9f20687f7a0a65242f4cdec1aff2457` | ARCHIVE_AT_OLD_SHA_NO_REPLAY |
| `docs/qualification/M3_2_ISOLATED_V7_PHYSICAL_READONLY.md` | `1211d66dd69e2d1bb703c434434e50d02703dbe5` | ARCHIVE_AT_OLD_SHA_NO_REPLAY |
| `docs/qualification/M3_2_M31_SEMANTIC_HARDENING.md` | `31f01f45dcdfe4dc72c90ee36ea854dbe2c96f4c` | ARCHIVE_AT_OLD_SHA_NO_REPLAY |
| `docs/qualification/M3_2_M31_SEMANTIC_READONLY_GATE.md` | `ee96c6a4abb91985aaa7069747ea1a7fc7e4d240` | ARCHIVE_AT_OLD_SHA_NO_REPLAY |
| `docs/qualification/M3_2_MANUAL_CHRONOLOGY_STAGE1.md` | `2d35b688093bfd75032dfae7082a3ea353857d7f` | ARCHIVE_AT_OLD_SHA_NO_REPLAY |
| `docs/qualification/M3_2_MANUAL_CHRONOLOGY_UX_CONTRACT.md` | `7372b2c332821faab238dfc4ed113aff963feece` | ARCHIVE_AT_OLD_SHA_NO_REPLAY |
| `docs/qualification/M3_2_MULTIROOT_READONLY_GATE.md` | `a1a515312d40f415ca014888246d820c6ec40aa5` | ARCHIVE_AT_OLD_SHA_NO_REPLAY |
| `docs/qualification/M3_2_POST_RESTART_GATE.md` | `0be718bc9e004daf0abba6e6591cc65e958d00c4` | ARCHIVE_AT_OLD_SHA_NO_REPLAY |
| `docs/qualification/M3_2_PROVENANCE_CLAIM_TRIAGE.md` | `9380c98f9bbbd2147e1db0c2fbe9d6c72c425337` | ARCHIVE_AT_OLD_SHA_NO_REPLAY |
| `docs/qualification/M3_2_READONLY_CHRONOLOGY_BATCH_COHERENCE.md` | `4238b941a6157a924082813d0c2549aee1bd8b36` | ARCHIVE_AT_OLD_SHA_NO_REPLAY |
| `docs/qualification/M3_2_READONLY_CHRONOLOGY_COMPARISON.md` | `619cc24ea5ad6f899745b30524b9996242faa6cd` | ARCHIVE_AT_OLD_SHA_NO_REPLAY |
| `docs/qualification/M3_2_READONLY_CHRONOLOGY_COMPARISON_BATCH.md` | `9eb25d602bc9751bfd57a090a638aaffb4f2f367` | ARCHIVE_AT_OLD_SHA_NO_REPLAY |
| `docs/qualification/M3_2_READONLY_CHRONOLOGY_NAVIGATION.md` | `02115fe271c6849cdffa60dd8db039927a10e62b` | ARCHIVE_AT_OLD_SHA_NO_REPLAY |
| `docs/qualification/M3_2_READONLY_CHRONOLOGY_PAGINATION.md` | `9786816bb428abfc703b939f8c2b33bdbc7266f2` | ARCHIVE_AT_OLD_SHA_NO_REPLAY |
| `docs/qualification/M3_2_READONLY_CHRONOLOGY_PRESENTATION.md` | `809e1772e4b212565f11af1ecec7d9bfdb989cac` | ARCHIVE_AT_OLD_SHA_NO_REPLAY |
| `docs/qualification/M3_2_READONLY_CHRONOLOGY_PROJECTION.md` | `0650d66851135030a961e506eb1c8cc9c5ebb737` | ARCHIVE_AT_OLD_SHA_NO_REPLAY |
| `docs/qualification/M3_2_READONLY_CHRONOLOGY_SELECTION_REVIEW.md` | `fe8849a7a4a30d6718d69294f1f34b167db422d8` | ARCHIVE_AT_OLD_SHA_NO_REPLAY |
| `docs/qualification/M3_2_READONLY_CHRONOLOGY_WITNESS.md` | `62740aed0cc1d959cd1a3abc0ef111f827c3f95e` | ARCHIVE_AT_OLD_SHA_NO_REPLAY |
| `docs/qualification/M3_2_READONLY_CHRONOLOGY_WITNESS_CONSULTATION.md` | `6ad6585df74e64f59077a8941ad74eb266d7266a` | ARCHIVE_AT_OLD_SHA_NO_REPLAY |
| `docs/qualification/M3_2_READONLY_CHRONOLOGY_WITNESS_PRESENTATION.md` | `d92c6d9f03b92a77613023bed8ff58c2296ecfa1` | ARCHIVE_AT_OLD_SHA_NO_REPLAY |
| `docs/qualification/M3_2_READONLY_HANDOFF_REFERENCE.md` | `a0215b0a5b47fabe3d1b7f2871b71f3a4fb02b7c` | ARCHIVE_AT_OLD_SHA_NO_REPLAY |

## Motifs et limites

- 10 documents d'autorité, provenance et préflight : activation marker (17), direct custody (16), external attestation matrix (33), independent authority (13), isolated IPC (10), physical readonly (18), M31 semantic hardening (15), M31 semantic gate (14), multiroot (12), post-restart (11). Plus provenance claim triage (19) : 11 références historiques. Les textes contiennent des restrictions explicites et parfois des résultats opérateur rapportés à leur date ; aucune nouvelle attestation et aucun rétablissement de procédure. Maintenir 21/3/2 et refus opérateur.
- 3 documents de conception/service : append-only supersession (20), manual chronology Stage1, manual chronology UX contract. Conserver les références anciennes sans rétablir les plans de writer, sans inférer une équivalence avec l'atelier actuel.
- 12 documents de prototypes Python en mémoire : projection (21), présentation (22), pagination (23), navigation (24), comparaison (25), witness (26), witness presentation (27), witness consultation (28), selection review (29), comparison batch (30), batch coherence (31), handoff (32). Les anciens résultats restent datés ; notamment failure #38635376121 (29/30) et correction de l'attente de refus Stage28 ne sont pas effacées. Aucun de ces textes ne qualifie le runtime actuel ni les scripts historiques.
- Conserver les 26 blobs au HEAD historique, sans copier ni supprimer de fichier. L'absence de main n'est pas une preuve d'inutilité. Une future exigence précise peut nécessiter un examen intégral ou un portage documentaire ciblé sur main moderne. Les 40 fichiers Python, 2 Rust absents et 4 divergents techniques restent à décider ; les 21 anciens noms d'étapes CI restent à concilier. Aucune clôture de la PR #35 ou #215.

Parent #443 CI #46164864107 SUCCESS HEAD a9ade5553201fdd1ac2042959c7ec251b9b42818 et postmain #46166276075 SUCCESS exact main, job #141044400698 ; test #46 ok, Chromium fictif 114/114 deux fois. Douze dispositions antérieures qualifiées source-only + 26 candidates documentaires = 38/84 dans ce sous-registre, 46 autres à décider. M32-007 [ ] ; M32-050 [ ] ; M32-078 [ ] ; 21/83. #35/#215 DRAFT NON_ADMITTED. Tous STOP maintenus. Nouvelle CI exacte et postmain obligatoires.
