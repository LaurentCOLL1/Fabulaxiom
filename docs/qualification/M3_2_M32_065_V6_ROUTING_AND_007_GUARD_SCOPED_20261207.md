# M32-065 — maintien du routage v6 et interdiction de migration automatique 007 (portée source et fixtures)

07/12/2026 — audit documentaire au main c746edcf6d1f38904567217458e7fcfdad573b2e, postmain #47897103067, Windows job #146902551215, steps 7/48/49/50/51/55/56/60 SUCCESS. #481 postmain journal #7497292537. Aucun accès à la machine opérateur.

## Critère
Aucune élévation automatique au premier démarrage ; code de version et routage de stockage auditables. La portée est la protection du comportement du code actuel, pas une nouvelle attestation du fichier v6 réel.

## Sources exactes relues au SHA
- src-tauri/src/database.rs blob c4f93f15fd10b2d95431bda2e80037ebc8ced063 : CURRENT_SCHEMA_VERSION=6, MAX_AUTOMATIC_MIGRATION_VERSION=6, tableau 001–006 ; apply_automatic_migration refuse >6 avant le SQL de la migration ; run_migrations refuse un registre v7 sans downgrade. database_path résout app_local_data_dir puis backup::resolve_active_database_path. open_database peut créer des répertoires et ouvrir en lecture/écriture : ne pas l'utiliser comme audit en lecture seule ni prétendre absence générale d'écriture.
- src-tauri/src/backup.rs blob 9206b5fa574875ad6d5684d2783e237ff02bcba3 : routage vers le fichier restauré désigné par le marqueur valide le plus récent, sinon fichier par défaut si aucun marqueur ; refus de marqueur sélectionné invalide ou fichier restauré manquant. Ce contrôle de chemins n'est pas preuve d'identité atomique Windows.
- src-tauri/src/world_time_file_migration_tests.rs blob 77ac0f320bfcdf1aa11e3acddd64f1c43fed0799 : répétitions seulement sur fichiers jetables ; préservation v6, copie candidate et refus de v7 automatique.
- tools/test_m3_1_v7_rollback_rehearsal.py blob 8b7b28d908cb85478ef6d5fa94b21f7842b448f0 ; docs/qualification/M3_1_PRE_V7_OPERATOR_GATE.md blob 2e4f7c3da727cbc5b6e1bda137da086dd02589b7 : historique v6 opérateur documenté, pas nouvelle attestation.

## Tests nominatifs observés dans les logs du job #146902551215
| Step | Cas exact | Conclusion |
| --- | --- | --- |
| 51 | test_forced_rollback_retains_full_v6_and_original_custody (test_m3_1_v7_rollback_rehearsal.RollbackFixtureTests.test_forced_rollback_retains_full_v6_and_original_custody) | ok |
| 55 | database::tests::automatic_startup_refuses_future_v7_migration_before_any_write | ok |
| 55 | database::tests::migrations_are_idempotent | ok |
| 55 | database::tests::startup_rejects_existing_v7_registry_even_before_v7_is_registered | ok |
| 55 | backup::tests::restore_activates_new_file_and_preserves_original_and_provenance | ok |
| 55 | world_time_file_migration_tests::controlled_readonly_launch_refuses_auto_v7_without_changing_disposable_files | ok |
| 55 | world_time_file_migration_tests::failed_copy_migration_rollback_keeps_v6_and_original_unchanged | ok |
| 55 | world_time_file_migration_tests::offline_copy_rehearsal_retains_original_v6_and_human_review | ok |

Logs : https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/47897103067/job/146902551215 . Le test de restauration vérifie la sélection de la nouvelle base, l'ancien fichier et les révisions ; la restauration a lieu exclusivement dans un dossier de fixture. Le test de refus 007 vérifie absence de table de migration simulée et registre à six lignes. Le test de rollback quatrième copie vérifie SHA identique et 14 tables conservées.

## Décision de portée
CANDIDATE_CLOSED_SCOPED uniquement pour le maintien du plafond v6, du routage restauré et du refus 007 automatique démontrés en source et fixtures. Toute modification ultérieure nécessite nouvelle qualification ; ce rapport ne prouve ni l'état actuel du fichier v6 opérateur ni l'identité des sidecars, absence d'écrivain ou provenance historique. Aucune sauvegarde, restauration, migration, ouverture réelle ou autorisation nouvelle. M32-045/048/064/085/089 restent ouvertes. M3.2 IN_PROGRESS_NOT_ACCEPTED, PRODUCT_FIRST_PARALLEL_SAFETY ; Writer/R1–R9 NOT_PROVEN ; P4 STOP ; G2B NOT_ACCEPTED ; G2C NOT_AUTHORIZED ; G3 STOP_UNAVAILABLE ; PENDING_EXTERNAL_ATTESTATION(21/3/2), prospective NOT_STARTED ; R2 STOP, R3 partiel, D3c conception, D3b-4/5, D3b-5 STOP ; main/WAL/SHM, live SQLite WAL-index et ABA NOT_PROVEN ; glib #160 OPEN_NOT_REMEDIATED. STOP v6/v7, M:\Fabulaxiom, Greenfield, backups, IPC writer, 007, Hello, recovery. Nouvelle CI HEAD exacte et postmain indépendante obligatoires.
