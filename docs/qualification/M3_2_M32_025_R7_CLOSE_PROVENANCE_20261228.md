# R7 — Que sait le successeur de la fermeture précédente ?

**28 décembre 2026 · M32-025, M32-026 et M32-027 · OPEN_NOT_ACCEPTED**

La fermeture finale réussit localement dans le cas occupé. Aucun successeur ne la vérifie. Dans les deux cas de crash, le parent refuse systématiquement la reprise. Ces observations suffisent pour documenter un refus sur données jetables. Elles laissent le dernier propriétaire et sa fin de session inconnus pour un profil réel.

## Ce que chaque témoin établit

| Situation | Observation vérifiée | Limite pour le successeur |
|---|---|---|
| [Fermeture occupée](https://github.com/LaurentCOLL1/Fabulaxiom/blob/60baf5830e3fe5009fe4a1e7b8112bb763d7c62b/src-tauri/src/m32_sqlite_vfs_preopen_tests.rs#L1375-L1400) | La première fermeture retourne `SQLITE_BUSY`. Le compteur de fermetures réussies vaut zéro. L’unique appel de refus précède la libération de la requête préparée. La seconde fermeture réussit, le compteur passe à un, puis le mutex est libéré. | Après cette seconde fermeture, le test ne rejoue aucune décision de reprise. Le commentaire final ne constitue pas une assertion. |
| [Transaction validée](https://github.com/LaurentCOLL1/Fabulaxiom/blob/60baf5830e3fe5009fe4a1e7b8112bb763d7c62b/src-tauri/src/m32_sqlite_vfs_preopen_tests.rs#L1344-L1357) | Le parent conserve un handle. Après la fin forcée du fils, il reçoit `WAIT_ABANDONED`. | L’abandon est observable dans cette configuration. Il ne révèle pas le contenu du WAL. |
| [Transaction en cours](https://github.com/LaurentCOLL1/Fabulaxiom/blob/60baf5830e3fe5009fe4a1e7b8112bb763d7c62b/src-tauri/src/m32_sqlite_vfs_preopen_tests.rs#L1359-L1373) | Le fils détient le dernier handle. Après sa disparition, le parent crée un nouveau mutex et reçoit `WAIT_OBJECT_0`. | L’acquisition réussit malgré une interruption avant fermeture. |
| [Libération contrôlée du mutex P1](https://github.com/LaurentCOLL1/Fabulaxiom/blob/60baf5830e3fe5009fe4a1e7b8112bb763d7c62b/src-tauri/src/m32_p1_integrated_prefix_tests.rs#L538-L580) | Après `drop(first)`, le successeur recrée le mutex, reçoit lui aussi `WAIT_OBJECT_0` et obtient `R7PredecessorUnknown`. R2 refuse séparément. | Le même résultat d’attente apparaît dans deux historiques différents. P1 ne ferme aucune base SQLite. |
| [Arrêt de l’acteur P2b](https://github.com/LaurentCOLL1/Fabulaxiom/blob/60baf5830e3fe5009fe4a1e7b8112bb763d7c62b/src-tauri/src/m32_p2b_fixture_chronology_actor.rs#L1006-L1083) | La file saturée sans fil de travail produit un reçu en attente. Le test envoie lui-même la confirmation. D’autres branches utilisent l’acteur en RAM et constatent la déconnexion des clients. | [Le superviseur](https://github.com/LaurentCOLL1/Fabulaxiom/blob/60baf5830e3fe5009fe4a1e7b8112bb763d7c62b/src-tauri/src/m32_p2b_fixture_chronology_actor.rs#L526-L560) attend la fin du fil. [Le reçu et Drop](https://github.com/LaurentCOLL1/Fabulaxiom/blob/60baf5830e3fe5009fe4a1e7b8112bb763d7c62b/src-tauri/src/m32_p2b_fixture_chronology_actor.rs#L600-L648) ne fournissent aucun résultat de fermeture SQLite sur fichier. |

Dans les deux [scénarios de crash](https://github.com/LaurentCOLL1/Fabulaxiom/blob/60baf5830e3fe5009fe4a1e7b8112bb763d7c62b/src-tauri/src/m32_sqlite_vfs_preopen_tests.rs#L1276-L1342), le fils termine son insertion en autocommit ou laisse une transaction ouverte, constate le WAL et une correspondance d’identité, puis s’arrête brutalement. Le parent vérifie le code de sortie, l’identité du fichier principal et une longueur de WAL positive. Il ne rouvre pas SQLite, ne décode pas les transactions et n’authentifie pas le SHM. La conservation du handle et l’état transactionnel changent ensemble. On ne peut donc pas déduire le second du résultat d’attente.

La [fonction de refus D3b](https://github.com/LaurentCOLL1/Fabulaxiom/blob/60baf5830e3fe5009fe4a1e7b8112bb763d7c62b/src-tauri/src/m32_sqlite_vfs_preopen_tests.rs#L1252-L1258) ignore son argument. Son unique réponse est `RecoveryRequiredNotAuthorized`. Le [refus P1](https://github.com/LaurentCOLL1/Fabulaxiom/blob/60baf5830e3fe5009fe4a1e7b8112bb763d7c62b/src-tauri/src/m32_p1_integrated_prefix_tests.rs#L243-L245) est également fixé par le code. Les succès Windows confirment les observations et l’application de ces refus. Aucun des deux chemins ne reconnaît un transfert légitime.

## Conséquences pour la décision avant ouverture

- **M32-025** — Une fermeture occupée reste en `CLOSING`. Une réussite locale atteint au plus `CLOSE_OBSERVED_NOT_ATTESTED` dans le [modèle D3c](https://github.com/LaurentCOLL1/Fabulaxiom/blob/60baf5830e3fe5009fe4a1e7b8112bb763d7c62b/docs/qualification/M3_2_V7_P1_D3C_R7_RESTART_PROVENANCE_DESIGN_20261029.md). Un checkpoint, même réussi, ne désigne pas le dernier détenteur. Faute de provenance vérifiable, le successeur reste en `UNKNOWN_PREDECESSOR` et la seule décision conservatoire est `RECOVERY_REQUIRED_NOT_AUTHORIZED`. Ces états décrivent la conception, sans transition d’exécution ajoutée.
- **M32-026** — Les deux interruptions précèdent la fermeture. La [matrice historique](https://github.com/LaurentCOLL1/Fabulaxiom/blob/60baf5830e3fe5009fe4a1e7b8112bb763d7c62b/docs/qualification/M3_2_V7_P1_D3B5_BOUNDED_DISPOSABLE_CRASH_PHASE_MATRIX_20261029.md) distingue les bornes avant et après COMMIT, checkpoint PASSIVE et fermeture. Ces bornes ne couvrent pas les interruptions internes à xOpen, xShm, une opération transactionnelle, la fermeture ou la récupération. Aucun résultat de cette matrice n’est transféré à ce relevé.
- **M32-027** — La [décision d’architecture proposée](https://github.com/LaurentCOLL1/Fabulaxiom/blob/60baf5830e3fe5009fe4a1e7b8112bb763d7c62b/docs/qualification/M3_2_V7_P1_R7_SQLITE_NATIVE_RECOVERY_VS_PROFILE_ADMISSION_DECISION_20261029.md) sépare la cohérence transactionnelle de SQLite du droit d’ouvrir un profil. La provenance de la source et une autorisation spécifique restent nécessaires avant toute récupération. Aucune réouverture, aucun marqueur durable et aucune récupération ne sont proposés ici.

**Contre-exemple pour la revue indépendante M32-030.** A ferme correctement sa session. B prend ensuite possession du même profil et s’interrompt. C retrouve une preuve authentique de la fermeture de A. Cette preuve reste exacte pour A tout en étant périmée pour C. Pour justifier un transfert, il faudrait pouvoir identifier indépendamment la dernière génération, la relier au propriétaire, à l’espace de noms et aux fichiers concernés, et exclure une prise de possession intermédiaire ou un rejeu. Le demandeur ne peut pas produire lui-même la seule preuve qui le valide. Aucune de ces garanties n’est établie. La revue indépendante et la décision M32-031 restent ouvertes.

## Traces vérifiées

Les cinq noms ci-dessous sont un sous-ensemble des 44 cas du [dossier R1 à R8](M3_2_M32_030_R1_R8_EVIDENCE_REVIEW_20261228.md). Étape 55, une ligne `test … ... ok` par nom et par job, le 28/12/2026 en UTC. Aucun scénario supplémentaire.

- [#568 postmain · 52205264551 · job 161436188793](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/52205264551/job/161436188793) — push `f256d3747bfa70183ccba55d0700bcc0e78b2d6d`, SUCCESS.
- [#569 HEAD · 52205943770 · job 161438367818](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/52205943770/job/161438367818) — pull_request `0ff87093025ec38e72dc39ec496333a4603d2813`, SUCCESS.

| Cas | Nom Rust complet | #568 UTC | #569 UTC |
|---|---|---|---|
| Fermeture occupée | `m32_sqlite_vfs_preopen_tests::d3b_p1_disposable_crash_refusal::m32_d3b_busy_close_does_not_attest_restart_even_after_final_close` | 02:02:29.0230616 | 02:08:13.7509885 |
| Transaction validée | `m32_sqlite_vfs_preopen_tests::d3b_p1_disposable_crash_refusal::m32_d3b_committed_wal_abandoned_mutex_refuses_unattested_reopen` | 02:02:29.0919158 | 02:08:13.8121698 |
| Transaction en cours | `m32_sqlite_vfs_preopen_tests::d3b_p1_disposable_crash_refusal::m32_d3b_pending_wal_vanished_mutex_still_refuses_unattested_reopen` | 02:02:29.1474629 | 02:08:13.8691159 |
| Mutex recréé | `m32_p1_integrated_prefix_tests::m32_p1_prefix_unclaimed_or_destroyed_mutex_never_attests_previous_owner` | 02:02:22.2801761 | 02:08:06.7862406 |
| Arrêt en RAM | `m32_p2b_fixture_chronology_actor::tests::p2b_actor_shutdown_and_drop_revoke_cloned_clients` | 02:02:22.4383668 | 02:08:06.9607564 |

Les liens de code pointent sur le [squash #569](https://github.com/LaurentCOLL1/Fabulaxiom/commit/60baf5830e3fe5009fe4a1e7b8112bb763d7c62b), arbre identique au HEAD. La [postmain indépendante](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/52219866296) reste PENDING_UNQUALIFIED au [relevé #38](https://github.com/LaurentCOLL1/Fabulaxiom/issues/38#issuecomment-8138373288).

D3c reste documentaire. D3b-4/5 et D3b-5 STOP. Aucune admission de #35 ou #215. Writer et R1–R9 NOT_PROVEN. Aucun accès opérateur ni changement d’exécution.
