# Ressources des deux serveurs CI et limites de l’audit Windows

**1er janvier 2027 · M32-091 ouverte · OPEN_NOT_ACCEPTED**

La [matrice des exigences](M3_2_REQUIREMENTS_TEST_EVIDENCE_MATRIX_20261111.json) demande des preuves sur le réseau, les ressources Windows, la fermeture, les descripteurs de fichiers, la compatibilité Tauri et la confidentialité des traces. Les parcours existants donnent des mesures partielles. Le [pilote précédent](https://github.com/LaurentCOLL1/Fabulaxiom/blob/4fc0ee1b7b9b1b5fe6b03d4b5bfef820a56b3d7b/tools/m32_browser_interaction.cjs#L362-L391) ne mesurait les ressources Windows que pour le serveur précompilé. Les deux modes mesuraient déjà le moteur de rendu.

## Dix exécutions distinctes du même pilote

Les neuf premières lignes viennent des observations conservées dans [HANDOFF_CURRENT.json](https://github.com/LaurentCOLL1/Fabulaxiom/blob/4fc0ee1b7b9b1b5fe6b03d4b5bfef820a56b3d7b/docs/continuity/HANDOFF_CURRENT.json). La dernière vient du journal de la postmain de #593. Le pilote de ces dix jobs a le même identifiant Git `36c6af9d0b8624ad3feebd06306baa031f0ec8a6`. Chaque job utilise son propre processus. On ne cumule donc pas les écarts entre jobs.

Le serveur précompilé présente **239, 236 et 236 handles dans les dix jobs**, après chargement des cas 1, 60 et 119. La colonne en octets donne la différence de mémoire privée entre 119 et 1. Pour Chromium, les colonnes donnent les écarts entre la réinitialisation et le relevé initial du cas 84, dans l’ordre **documents / nœuds / écouteurs JavaScript**.

| Exécution Windows, étape 44 | Serveur précompilé, octets | Chromium avec Vite | Chromium avec précompilation |
|---|---:|---:|---:|
| [#589 HEAD](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/53119763422/job/164492151326) | +397312 | +0 / +371 / +70 | +0 / +371 / +70 |
| [#589 postmain](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/53133446978/job/164534899024) | +1265664 | -2 / -2297 / -191 | -6 / -6921 / -802 |
| [#590 HEAD](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/53133935683/job/164536437538) | -262144 | +0 / +371 / +70 | +0 / +371 / +70 |
| [#590 postmain](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/53150830523/job/164589398510) | +499712 | +0 / +371 / +70 | +0 / +371 / +70 |
| [#591 HEAD](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/53151475424/job/164591422733) | +1019904 | +0 / +371 / +70 | +0 / +371 / +70 |
| [#591 postmain](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/53154361666/job/164600515716) | +458752 | +0 / +371 / +70 | +0 / +371 / +70 |
| [#592 HEAD](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/53155091709/job/164602801210) | +299008 | +0 / +371 / +70 | +0 / +371 / +70 |
| [#592 postmain](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/53158361547/job/164613011548) | +413696 | +0 / +371 / +70 | +0 / +371 / +70 |
| [#593 HEAD](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/53159340471/job/164616108519) | +454656 | +0 / +371 / +70 | +0 / +371 / +70 |
| [#593 postmain](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/53168580039/job/164645204568) | +278528 | -1 / +130 / -167 | +0 / +371 / +70 |

Dans 17 relevés sur 20, le nombre de documents est inchangé et les deux autres compteurs augmentent de 371 et 70. Dans les trois autres, le nombre de documents diminue. La variation de mémoire privée du serveur va de −262 144 à +1 265 664 octets. Ces chiffres ne permettent pas d’identifier un fichier ouvert, un objet conservé ou une fuite. Le [guide Chrome](https://developer.chrome.com/docs/devtools/memory-problems) précise que le navigateur choisit le moment où il récupère de la mémoire. Aucune collecte forcée, capture du tas ou inspection de texte n’a été effectuée. L’état réinitialisé peut différer de l’état initial.

## Ce qui a changé dans #594

Le [HEAD de #594](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/53169268929/job/164647413364) utilise un autre pilote. Il reste hors du tableau. À 16:59:46.1822069 UTC, l’étape 44 a produit `M32_091_VITE_HTTP_CLOSE_AND_EXIT_PASS`. Les deux modes ont passé les 119 mêmes parcours. Le serveur précompilé a donné 239/236/236 handles et 24358912/25526272/25120768 octets privés. L’étape 41 a confirmé la fermeture des descripteurs sur les chemins statiques exercés. La [postmain de #594](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/53202923528/job/164753957656) reste PENDING_UNQUALIFIED au relevé.

## Ce que le prochain HEAD et sa postmain doivent établir

- Le [pilote](../../tools/m32_browser_interaction.cjs) réutilise la même mesure Windows aux cas 1, 60 et 119, avant interaction. Il contrôle le canal du processus enfant, son état et la stabilité de son horodatage de démarrage. Il appelle Refresh avant la lecture et libère l’objet Process. [HandleCount](https://learn.microsoft.com/en-us/dotnet/api/system.diagnostics.process.handlecount) inclut plusieurs types de ressources. [PrivateMemorySize64](https://learn.microsoft.com/en-us/dotnet/api/system.diagnostics.process.privatememorysize64) mesure les octets privés du processus.
- Le [serveur Vite](../../tools/m32_ci_vite_server.mjs) compte chaque connexion, chaque réponse et leurs fermetures. [Node.js](https://nodejs.org/api/http.html#class-httpserverresponse) distingue la fin de transmission au système et la fermeture anticipée. Une réponse interrompue figure séparément. Le client peut notamment annuler un corps pendant les vérifications initiales. Aucun compteur ne démontre la réception côté client.
- À l’étape 44, exiger `M32_091_VITE_WIN32_RESOURCE_SAMPLES` et `M32_091_STATIC_WIN32_RESOURCE_SAMPLES` avec les trois positions exactes, ainsi que `M32_091_VITE_HTTP_TOTALS`. Vérifier sockets ouvertes = sockets fermées et réponses = réponses fermées = terminées + interrompues. Si le nombre d’interruptions est positif, le signaler et laisser leur cause indéterminée. La confirmation de fermeture reste obligatoire. Aucune nouvelle navigation, aucun seuil arbitraire, aucun identifiant de processus, chemin, URL ou contenu dans ces relevés.

## Ce qui empêche encore la clôture

| Périmètre | Conclusion |
|---|---|
| Réseau et confidentialité | L’audit porte sur les actions fictives et des compteurs bornés. CSP de l’application et racine partagée restent en STOP. |
| Mémoire et fichiers | Les deux serveurs, le moteur Chromium et les descripteurs des lectures statiques ont des périmètres différents. Les mesures ne couvrent pas les fichiers du produit ni tous ses processus. |
| Compatibilité Windows | [GetProcessInfos](https://learn.microsoft.com/en-us/microsoft-edge/webview2/reference/win32/icorewebview2environment8) regroupe les processus partageant le répertoire utilisateur et exclut Crashpad. [BrowserProcessExited](https://learn.microsoft.com/en-us/microsoft-edge/webview2/reference/winrt/microsoft_web_webview2_core/corewebview2environment) peut signaler une sortie normale ou un échec. [La nature de la sortie](https://learn.microsoft.com/en-us/microsoft-edge/webview2/reference/win32/icorewebview2browserprocessexitedeventargs) doit donc être distinguée. La fermeture d’un enfant Node ne fournit aucune de ces observations. |

Ces références définissent les limites de l’analyse. Aucune liaison Tauri, aucun IPC writer, aucune lecture de profil et aucune autorisation Windows. La postmain de #593 confirme la fermeture P2b après refus sur le fil en RAM. M32-025 et M32-030 restent ouvertes faute de continuité du dernier propriétaire et d’avis indépendant. Aucune récupération.
