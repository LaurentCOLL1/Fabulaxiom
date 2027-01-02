# M32-008 — Ce qui doit précéder un accord Windows

**02/01/2027 · OPEN_NOT_ACCEPTED · NO_OPERATOR_REQUEST**

Les deux accords du 25 octobre 2026 ont été utilisés une fois. Les comptes rendus de #38 distinguent bien les deux opérations. Les notices publiées ne permettent pas d'établir quelle durée avait été annoncée avant l'accord. L'absence de cette indication dans les pièces examinées ne permet pas de conclure qu'elle n'a jamais été communiquée. Aucune nouvelle commande n'est proposée.

## Ce que les pièces établissent

| Pièce | Accès annoncé et limite | Ce que rapporte #38 |
| --- | --- | --- |
| [G2-B0 au commit 93eba0ae4801e5a0a73121fef305dc9212e52761](https://github.com/LaurentCOLL1/Fabulaxiom/blob/93eba0ae4801e5a0a73121fef305dc9212e52761/docs/qualification/M3_2_G2B0_METADATA_ONLY_OPERATOR_REVIEW_20261024.md) | Noms et métadonnées des entrées immédiates. Aucune lecture du contenu du marqueur. | [6393215331](https://github.com/LaurentCOLL1/Fabulaxiom/issues/38#issuecomment-6393215331) · 04:01:03 UTC · Accord sur le bloc exact et résultat partiel déclaré. |
| [G2-B1 au commit a33600120f78f20477f4680737e87cb9fabf818b](https://github.com/LaurentCOLL1/Fabulaxiom/blob/a33600120f78f20477f4680737e87cb9fabf818b/docs/qualification/M3_2_G2B1_ACTIVATION_SELECTOR_REVIEW_20261025.md) | Lecture supplémentaire du contenu d'un marqueur, limitée à 256 octets. L'accord B0 ne la couvrait pas. | [6395247470](https://github.com/LaurentCOLL1/Fabulaxiom/issues/38#issuecomment-6395247470) · 08:10:54 UTC · Accord distinct et résultat partiel déclaré. |

Les deux notices décrivent une session sans élévation, le collage et la touche Entrée, l'absence de demande de mot de passe ou d'UAC, les limites réseau et disque et des motifs d'arrêt. B0 mentionne la journalisation système et B1 mentionne aussi la télémétrie et les dates d'accès. Les heures ci-dessus datent les comptes rendus. Elles ne datent ni l'accord ni le début ou la fin du script. Un délai technique, la durée de la CI ou un souvenir a posteriori ne peuvent établir la durée présentée avant accord.

Le contrôle de passation compare les notices complètes et chacun des deux blocs PowerShell publiés aux textes historiques. Il prend uniquement le texte entre les deux lignes de délimitation, en UTF-8 avec fins de ligne LF, dernière fin de ligne comprise. Les SHA-256 portent sur le code publié. Ils ne prouvent ni les octets exécutés ni l'heure du consentement.

| Bloc | Octets | SHA-256 |
| --- | ---: | --- |
| G2-B0 | 2870 | `9a9aed1f32e7e62ca8e9123f96ec3bd8c2e63ef9de70f5d313d7de8114220703` |
| G2-B1 | 4306 | `bdda7d1693370b2b6b8bd051c11b91df77409af8173b5eaba81f91434a334c2a` |

## Avant toute future demande réellement nécessaire

1. Vérifier que l'opération est permise par les décisions en vigueur. En présence d'un STOP, ne proposer aucune exécution.
2. Présenter en privé le script intégral, sa version, sa finalité et la limite exacte des données lues ou écrites. Expliquer les effets directs et indirects sur le disque, les journaux, les privilèges et l'UAC, ainsi que tout accès réseau. Préciser les données affichées et celles à masquer.
3. Donner une estimation de durée avec son unité **avant** de solliciter l'accord. Expliquer chaque interaction attendue, les conditions d'arrêt, la conduite à tenir en cas de dépassement et l'absence de relance automatique.
4. Si un élément manque, suspendre la demande. Recueillir ensuite un accord explicite distinct pour cette version du script et de la notice, sur cette seule opération. Tout changement de portée, de code ou d'effets impose une nouvelle revue. Une tentative, même interrompue, épuise l'accord.
5. Conserver séparément les références datées de la notice, de l'accord et du résultat expurgé dans cet ordre. Aucune donnée privée et aucun accord exécutable dans le dépôt. Pour une opération passée, seule une pièce contemporaine antérieure à l'accord peut combler une lacune de la notice.

Sur un hôte interactif, [PSReadLine](https://learn.microsoft.com/en-us/powershell/module/psreadline/about/about_psreadline?view=powershell-7.5#command-history) peut conserver un historique sur disque. Si la [journalisation PowerShell](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_logging_windows?view=powershell-7.5) est active, Windows peut enregistrer le contenu des blocs. Ces possibilités justifient l'avertissement. La configuration du poste et l'existence de traces locales n'ont pas été vérifiées.

Une invite de confirmation PowerShell ne remplace pas l'accord préalable. Microsoft décrit comment [la préférence de confirmation et le niveau d'impact](https://learn.microsoft.com/en-us/powershell/scripting/learn/deep-dives/everything-about-shouldprocess?view=powershell-7.5#confirmpreference) déterminent si une invite apparaît. Ce mécanisme ne relie pas une décision à la notice complète.

## Portée de la vérification

Les étapes Windows 17 et 18 analysent la syntaxe des propositions B0 et B1. L'étape 28 vérifie la passation. Aucune de ces étapes ne donne un accord opérateur. Les deux observations restent partielles. G2B NOT_ACCEPTED, G2C NOT_AUTHORIZED, G2D NOT_AUTHORIZED et G3 STOP_UNAVAILABLE. Aucun accès au poste, aucune récupération et aucune admission writer.
