# M32-039 — Quel refus Windows établit un conflit de partage ?

**2 janvier 2027 · M32-039, M32-025 et M32-030 ouvertes. G2B NOT_ACCEPTED.**

Le contrôle Windows de l’étape 75 distinguait mal deux situations. Une ouverture refusée pour accès insuffisant et une ouverture refusée pour incompatibilité de partage produisaient toutes les deux le texte attendu. L’ancien résultat ne permet donc pas d’attribuer avec certitude le refus à la présence du premier handle dans les deux ordres d’ouverture.

## Relecture des résultats antérieurs

Heures UTC du 1er janvier 2027. Les liens visent les deux jobs Windows terminés. Les horaires identifient les lignes des cas nommés, sans prétendre dater les appels natifs.

| Cas existant de l’étape 75 | [Postmain #596](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/53210806677/job/164778971921) | [HEAD #597](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/53211673235/job/164781711773) | Portée du PASS |
|---|---|---|---|
| test_read_lease_blocks_write_open | 22:50:09.4051416 | 22:59:51.9341347 | Code 32 vérifié pour la tentative d’ouverture en écriture. |
| test_existing_writer_blocks_read_lease | 22:50:08.5552083 | 22:59:51.3782354 | Refus observé. Code exact et retour de fermeture du handle d’écriture non exigés. |
| test_read_lease_complete_toy_audit | 22:50:09.4727490 | 22:59:51.9753633 | Audit séparé de la fixture fictive. Aucun concurrent maintenu par ce cas. |

L’[ancienne assertion](https://github.com/LaurentCOLL1/Fabulaxiom/blob/301c4103f3039ed35f06b6f1aadf5b28e4877096/tools/test_m3_2_g3_win_read_lease_toy.py#L39-L64) acceptait la sous-chaîne « read lease refused ». Le [gestionnaire de la fixture](https://github.com/LaurentCOLL1/Fabulaxiom/blob/301c4103f3039ed35f06b6f1aadf5b28e4877096/tools/m3_2_g3_win_read_lease_toy.py#L93-L121) inclut déjà le code de l’erreur native dans son message. La [documentation ctypes](https://docs.python.org/3/library/ctypes.html#ctypes.get_last_error) décrit la copie de cette erreur avec use_last_error. Le gestionnaire reste inchangé.

## Critère pour le nouveau HEAD puis sa postmain

D’après [CreateFileW](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew), les conditions de partage valent pendant la détention du handle et doivent être compatibles avec les accès déjà accordés. [ERROR_SHARING_VIOLATION vaut 32](https://learn.microsoft.com/en-us/windows/win32/debug/system-error-codes--0-499-). [CloseHandle](https://learn.microsoft.com/en-us/windows/win32/api/handleapi/nf-handleapi-closehandle) renvoie une valeur non nulle en cas de réussite.

1. Lecture d’abord. Le handle autorise le partage en lecture uniquement. L’ouverture en écriture doit échouer avec le code 32. Après la sortie réussie du gestionnaire, attendre M32_039_READ_FIRST_WRITE_REFUSED_32_LEASE_CLOSED_PASS.
2. Écriture d’abord. Le handle initial autorise le partage en lecture et en écriture. C’est la demande de lecture suivante qui refuse de partager l’écriture déjà accordée. Exiger le message complet avec le code 32 et la fermeture réussie du premier handle avant M32_039_WRITE_FIRST_LEASE_REFUSED_32_WRITER_CLOSED_PASS.

Vérifier les deux cas nommés, les deux marqueurs et la réussite de l’étape sur chaque SHA. Les deux marqueurs sont attendus, non acquis à ce relevé. Aucun nouveau scénario. Aucun accès à une source extérieure. Le refus du journal chaud de M32-022 reste distinct et inchangé.

## Limite de la preuve

Dans la [fenêtre A/B de #597](M3_2_M32_OPEN_REVIEW_20270101.md), un accès peut intervenir avant la prise du handle ou après sa fermeture. La fixture compare deux ouvertures du même fichier dans le même processus. Elle ne prouve ni la continuité avec le précédent propriétaire, ni l’identité du fichier rouvert par chemin, ni la garde des ancêtres et des fichiers associés. Une autre primitive, [LockFileEx](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-lockfileex), laisse les vues mappées hors de sa garantie de verrouillage de plage. Cette limite ne doit pas être attribuée par analogie au mode de partage de CreateFileW.

Pour M32-039, il manque une exclusion continue liée à la source authentifiée. Pour M32-025, il manque la continuité entre générations. Pour M32-030, ces deux refus ne fournissent ni la preuve positive d’admission ni l’avis indépendant. Maintenir les STOP et la conception seule de D3c.
