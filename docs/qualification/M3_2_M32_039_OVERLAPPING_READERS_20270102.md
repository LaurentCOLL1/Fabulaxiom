# M32-039 — Jusqu’à quel instant le refus d’écriture est-il vérifiable ?

**2 janvier 2027 · OPEN_NOT_ACCEPTED · G2B NOT_ACCEPTED**

Sur le HEAD de #598, deux ordres d’ouverture produisent bien le conflit Windows attendu. Il reste à déterminer si la protection observée pendant la détention du premier handle peut être maintenue par un second lecteur qui détient déjà le même fichier. L’expérience reste limitée à deux lecteurs dans le même processus sur une fixture jetable.

## Ce que les journaux établissent

Le [job postmain #597](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/53274135831/job/164981471062) a réussi les douze cas de l’étape 75. Il ne contrôlait pas le code du refus dans les deux sens. Le [job du HEAD #598](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/53274551881/job/164982816241), au commit 7a5018e39a6d2854bc3952286c8939bb5700868f, confirme les observations suivantes le 2 janvier en UTC.

| Étape | Heure UTC | Observation et portée |
|---|---|---|
| 23 | 08:51:39.5176178 | test_06_same_file_id_can_have_different_bytes_under_share_all réussit. L’objet conserve son identité malgré une mutation fictive. |
| 23 | 08:51:39.5198967 | test_08_attribute_only_share_read_does_not_exclude_writer réussit. Un handle d’attributs seul n’assure pas l’exclusion attendue. |
| 75 | 09:02:45.0045922 | M32_039_WRITE_FIRST_LEASE_REFUSED_32_WRITER_CLOSED_PASS. Le lecteur est refusé avec le code 32. Le handle d’écriture est fermé. |
| 75 | 09:02:45.6802871 | M32_039_READ_FIRST_WRITE_REFUSED_32_LEASE_CLOSED_PASS. L’ouverture en écriture est refusée avec le code 32. Le handle de lecture est fermé. |
| 79 | 09:02:52.0628477 | test_transient_journal_is_not_observed_at_boundary réussit. L’égalité des observations aux deux extrémités ne suffit pas pour exclure un journal transitoire. |

Les étapes 23, 75 et 79 utilisent des objets distincts. Aucune session commune ne peut en être déduite. La [postmain de #598](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/53287512218/job/165024223297) reste PENDING_UNQUALIFIED au [relevé #38](https://github.com/LaurentCOLL1/Fabulaxiom/issues/38#issuecomment-8305220634).

## Modification des deux cas existants

Microsoft précise que [les conditions de partage restent attachées au handle ouvert](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew). Pour vérifier que deux handles ouverts représentent le même fichier, [FILE_ID_INFO](https://learn.microsoft.com/en-us/windows/win32/api/winbase/ns-winbase-file_id_info) associe numéro de volume et identifiant de 128 bits. Le cas réutilise le [lecteur d’identité du dépôt](https://github.com/LaurentCOLL1/Fabulaxiom/blob/7a5018e39a6d2854bc3952286c8939bb5700868f/tools/test_m32_g2b_fileid_writer_counterexample.py#L50-L95). Les deux lecteurs sont ouverts séparément. Une [duplication de handle](https://learn.microsoft.com/en-us/windows/win32/api/handleapi/nf-handleapi-duplicatehandle) partagerait le même objet d’ouverture.

| Phase de test_read_lease_blocks_write_open | Condition exigée |
|---|---|
| Lecteur A seul | Identifiant non nul. L’ouverture en écriture échoue avec le code 32. |
| Lecteurs A et B | Handles distincts et même paire volume–identifiant pendant le chevauchement. Même refus 32. |
| Lecteur B après fermeture de A | Identité de B inchangée et même refus 32. |
| Après fermeture de B | La même demande d’ouverture en écriture sur le chemin fictif doit réussir. Le handle est fermé sans écrire. |

Le cas inverse test_existing_writer_blocks_read_lease exige toujours le refus précis et la fermeture du handle d’écriture. La demande de lecture doit ensuite aboutir et le nouveau handle doit être refermé. Ces contrôles positifs évitent de compter un blocage persistant comme preuve suffisante. Ils ne permettent pas d’identifier à eux seuls tous les auteurs d’un éventuel conflit.

**Critère de lecture des futures CI.** À l’étape 75 du nouveau HEAD et de sa propre postmain, exiger les deux cas réussis, les deux marqueurs de #598 et les deux nouveaux marqueurs M32_039_OVERLAP_FILE_ID_32_32_32_WRITE_OPEN_AFTER_RELEASE_PASS et M32_039_READ_OPEN_AFTER_WRITER_RELEASE_PASS. Conserver les refus de M32-022. Aucune réussite future présumée.

## Décision pour M32-025, M32-030 et M32-039

La comparaison d’identité ne porte que sur les handles vivants. Après fermeture du dernier lecteur, le contrôle positif concerne le chemin de la fixture. La continuité d’identité au-delà de cette fermeture reste inconnue. Les trois tentatives d’ouverture sont ponctuelles. Elles ne couvrent ni un autre processus, ni les ancêtres et fichiers associés, ni une interruption ou un redémarrage. La [question de la dernière session](M3_2_M32_025_027_030_R7_SESSION_EVIDENCE_20270101.md) et la revue indépendante restent ouvertes. Aucune autorisation opérateur, aucune admission de source, aucune modification du runtime.
