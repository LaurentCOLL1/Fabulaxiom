# Ouverture refusée et fin de session dans les ateliers d’écriture

**1er janvier 2027 · M32-025, M32-027 et M32-030 · OPEN_NOT_ACCEPTED**

**Conclusion pour Fabulaxiom.** Une validation peut échouer alors qu’une connexion existe déjà mais qu’aucun acteur n’a démarré. Le propriétaire qui refuse la connexion peut encore vérifier sa fermeture. La preuve s’arrête à cette connexion. Ni l’absence d’un verrou ni un dernier enregistrement valide ne permettent d’identifier la dernière session d’un profil.

## Ce que les autres projets permettent de départager

| Projet et source consultée | Observation vérifiable | Conséquence pour la revue |
|---|---|---|
| novelWriter · [incident 1977 et réponse de maintenance](https://github.com/saga-soft/novelWriter/issues/1977#issuecomment-2227368938) · [ouverture](https://github.com/saga-soft/novelWriter/blob/af63c67f904ca974997ec709b6885fe0a01e2c5a/novelwriter/core/project.py#L406-L441) | Une ouverture annulée lors du contrôle de version laissait un verrou. Le code examiné appelle désormais la fonction de verrouillage après les validations. | Distinguer une tentative refusée d’une session effectivement démarrée. Fabulaxiom ne reprend pas ce fichier de verrouillage et ne retarde pas une éventuelle exclusion physique. |
| novelWriter · [statistiques de session](https://github.com/saga-soft/novelWriter/blob/af63c67f904ca974997ec709b6885fe0a01e2c5a/novelwriter/core/sessions.py#L69-L100) · [contenu du verrou](https://github.com/saga-soft/novelWriter/blob/af63c67f904ca974997ec709b6885fe0a01e2c5a/novelwriter/core/storage.py#L414-L438) | Le journal peut omettre une session de moins de cinq minutes selon les variations des compteurs. Le verrou indique hôte, système, noyau et heure. | Un journal d’activité d’auteur peut être exact tout en omettant un propriétaire. L’utiliser comme preuve de continuité conduirait à une conclusion injustifiée. |
| Easy Writing · [préparation et validation](https://github.com/yilujian/easy-writing/blob/7e43a9fc0a80079ae46406efa5b6e0aa68c071c3/src-tauri/src/startup_recovery.rs#L79-L135) · [traitement au démarrage](https://github.com/yilujian/easy-writing/blob/7e43a9fc0a80079ae46406efa5b6e0aa68c071c3/src-tauri/src/startup_recovery.rs#L18-L59) | Le code Tauri vérifie une copie, recherche une table de chapitres et distingue les phases de remplacement au moyen de fichiers locaux. | Les phases décrivent une opération précise. Elles ne couvrent pas les sessions ordinaires qui la précèdent ou la suivent. Aucune reprise de cette procédure, aucun marqueur créé. |
| Manuscript · [export](https://github.com/DoktorDaveJoos/manuscript/blob/f50ffd5be50c60a5ead5ac53ec607163ab09d987/app/Services/BackupService.php#L66-L102) · [contrôle](https://github.com/DoktorDaveJoos/manuscript/blob/f50ffd5be50c60a5ead5ac53ec607163ab09d987/app/Services/BackupService.php#L600-L623) | L’export tient compte du WAL. Le contrôle utilise `quick_check` et recherche la table `books`. | Deux projets peuvent respecter la même structure. Un contrôle de structure ne départage pas deux origines. [SQLite](https://sqlite.org/pragma.html#pragma_integrity_check) indique que même `integrity_check` ne vérifie pas les violations de clés étrangères. Conserver les critères distincts de M32-044. |
| [LiteFS, position de réplication](https://docs.fly.io/litefs/position) | La position combine un numéro de transaction et une somme de contrôle du contenu. | Une session sans nouvelle transaction validée peut laisser la position inchangée. Une position de données ne suffit donc pas à établir l’identité du dernier propriétaire. |
| Scrivener · [consigne de l’éditeur](https://www.literatureandlatte.com/blog/syncing-scrivener-projects-to-the-cloud) · [témoignage utilisateur](https://www.reddit.com/r/scrivener/comments/1es4622/) | L’éditeur recommande la fermeture avant passage à un autre appareil. Le témoignage signale une confusion entre deux copies après une alerte. | Pour une future interface autorisée, indiquer ce qui est inconnu et si une copie a été créée. Un témoignage décrit une difficulté d’usage, sans diagnostiquer la cause. M32-077 reste suspendue. |
| [Vela, présentation sur Hugging Face](https://huggingface.co/spaces/Leon4gr45/Velo/blob/55847d9175b10d24c5070ad13b7905344f607432/README_EN.md) | La présentation annonce un atelier d’écriture hors ligne avec stockage local SQLite. | Cette déclaration seule ne renseigne ni sur la fermeture ni sur la provenance. Aucune preuve technique retenue pour R7. |

## Application au chemin de refus avant démarrage

Sur [le HEAD de #591](https://github.com/LaurentCOLL1/Fabulaxiom/blob/456b9b07ae0536bb7648bef748cd8ad0c380d741/src-tauri/src/m32_p2b_fixture_chronology_actor.rs#L564-L580), la validation pouvait rendre une erreur avant le transfert au fil de travail. Rust libérait alors la connexion en quittant la fonction. L’appelant ne connaissait pas le résultat de la fermeture. Le [cas des deux refus](https://github.com/LaurentCOLL1/Fabulaxiom/blob/456b9b07ae0536bb7648bef748cd8ad0c380d741/src-tauri/src/m32_p2b_fixture_chronology_actor.rs#L1037-L1049) vérifiait seulement une erreur générique.

Le changement candidat concerne seulement l’[acteur fictif P2b](../../src-tauri/src/m32_p2b_fixture_chronology_actor.rs). Il ne crée aucune connexion. La vérification du nom de fichier de la base principale précède maintenant la validation du schéma sur la connexion déjà fournie. Un nom vide ne suffit pas à authentifier une origine. Les données restent celles du constructeur fictif.

| Résultat local | Interprétation admissible |
|---|---|
| Validation refusée, autocommit actif, aucune transaction sur les schémas, fermeture explicite réussie | `RejectedAfterClose` avec le motif d’origine. Aucun client publié. |
| État transactionnel indisponible ou transaction en cours | Fermeture quand même tentée. Aucun reçu de fermeture propre. |
| Échec de fermeture explicite | `CloseFailed` a priorité. Une libération ultérieure par Rust ne transforme pas cet échec en succès. |
| Acteur déjà démarré | La même vérification locale précède le résultat de fin. La fin du fil et l’absence de résultat incertain restent nécessaires. |

[Autocommit](https://www.sqlite.org/c3ref/get_autocommit.html) permet de voir un `BEGIN` différé. [L’état transactionnel](https://www.sqlite.org/c3ref/txn_state.html) interrogé sans nom de schéma couvre le niveau maximal sur la connexion. [SQLite peut annuler une transaction à la destruction](https://sqlite.org/c3ref/close.html). Vérifier uniquement le succès de la fermeture masquerait donc une transaction inachevée. Ces observations ne couvrent ni la perte du processus ni un échec de création du fil.

## Preuves internes et limites de transfert

| Étape des deux jobs Windows | [#590 postmain](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/53150830523/job/164589398510) | [#591 HEAD](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/53151475424/job/164591422733) | Portée avant modification |
|---|---|---|---|
| 55 · `p2b_actor_rejects_unqualified_v6_and_query_only` | 14:26:39.2938974 UTC | 14:33:57.4142093 UTC | Deux refus fictifs, résultat de fermeture non observé. |
| 55 · `p2b_actor_shutdown_and_drop_revoke_cloned_clients` | 14:26:39.3322350 UTC | 14:33:57.5376418 UTC | Acteur démarré, refus de considérer un résultat incertain comme une fermeture propre. |
| 85 · [contrôle de profil et de filiation fictifs](https://github.com/LaurentCOLL1/Fabulaxiom/blob/456b9b07ae0536bb7648bef748cd8ad0c380d741/src-tauri/src/m32_preopened_query_only_toy.rs#L838) | 14:29:38.4740069 UTC | 14:37:31.4993294 UTC | Intégrité et appartenance traitées séparément en mémoire. |

Sur #591 HEAD uniquement, l’étape 55 confirme les assertions de [P3b](https://github.com/LaurentCOLL1/Fabulaxiom/blob/456b9b07ae0536bb7648bef748cd8ad0c380d741/src-tauri/src/m32_p2b_fixture_chronology_actor.rs#L1209-L1214) à 14:33:57.5437140 UTC et de [R4](https://github.com/LaurentCOLL1/Fabulaxiom/blob/456b9b07ae0536bb7648bef748cd8ad0c380d741/src-tauri/src/m32_r4_wal_shm_disposable_tests.rs#L169-L202) à 14:34:04.0098355 UTC. La version et l’identifiant correspondent à [SQLite 3.53.2](https://www.sqlite.org/releaselog/3_53_2.html). Le réglage FULL est vérifié sur R4 WAL uniquement. La postmain de #591 reste à qualifier au relevé.

**Décision à conserver.** Vérifier les deux cas P2b modifiés sur le nouveau HEAD et sa postmain. Les branches d’échec non provoquées restent des constats de lecture du code. Pour M32-025, le successeur n’a toujours pas de preuve durable du dernier propriétaire. Pour M32-027, aucune source n’est admise à la récupération. Pour M32-030, cette comparaison ne vaut pas avis indépendant. D3c reste en conception. Aucune opération sur profil, aucune sauvegarde ou restauration, aucun accès opérateur ni IPC.
