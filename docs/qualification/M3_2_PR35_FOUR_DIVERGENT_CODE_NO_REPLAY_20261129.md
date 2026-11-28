# PR #35 — quatre dernières divergences de code et tests

29/11/2026 — SOURCE_ONLY_CANDIDATE_UNQUALIFIED ; KEEP_CURRENT_NO_BULK_REPLAY ; NO_SEMANTIC_EQUIVALENCE ; NO_RUNTIME_ADMISSION. Parent main `17ca4185fab1787df736d92c41b7154122c66495` ; PR #35 HEAD `41ce7b915e76d22785d53d7fffe288d113dd0bf5`. Arbres récursifs non tronqués et textes comparés aux deux SHA.

| Chemin | Blob historique | Blob parent main |
| --- | --- | --- |
| src-tauri/src/lib.rs | 22cd1cdcbc5ecd9ae08bfa5e926ea56834c6a343 | 25796459e334f040f7e8ec8e677636f37f6dc947 |
| src-tauri/src/m32_manual_chronology.rs | f75e4bc7787b60ac345cbe137355f4888243829c | c5542fed19b338752563f144a9484a34f9f79688 |
| src/M32ChronologyPreview.tsx | d7b6e5972a4730f487d346ae4e8116a9f7d84bca | f57a48f26b4460d9f0aefec23b1880e722a3d860 |
| src/m32ChronologyPreview.test.tsx | bdc8e0b5ec3d22a784a864e81c82895915d2bc08 | c6aa039d3e8ad0db556dc1a7f53417d82f4c3193 |

- lib.rs : l'ancien feature m32-isolated-preflight et sa commande ont été remplacés par m32-synthetic-preview, debug-only, sans invoke_handler dans ce chemin, avec validation identité/URL/fenêtre. Le module manuel reste #[cfg(test)], les témoins modernes R1–R4/Greenfield CI et le service writer non câblé ne doivent pas être écrasés. Garder main ; aucune preuve d'ACL effective, de writer ou d'acceptation opérateur déduite.
- Service Rust : avant le module tests, 459 lignes non vides et hors commentaires // dans chaque version (trim), même multiensemble mais ordre distinct. 29 blocs nommés extraits lexicalement par ouverture fn/struct en colonne 0 jusqu'à l'accolade fermante en colonne 0 : 29/29 blocs concordants après trim/exclusion des commentaires // ; ActivePrecedence déplacé. Comparaison textuelle bornée (ni AST, ni preuve SQL/runtime). 23 annotations #[test] anciennes contre 35 actuelles ; fixtures et noms différents. Garder les ports modernes test-only RAM et leurs gardes, ne pas réimporter les tests en bloc. Pas de parité des assertions déduite.
- Preview React : ancien tri localeCompare remplacé par tri scalaire d'identités et refus surrogates isolés, enum own-property, limites 512/2048/2048, validation d'ancres actives, doublons et cycles de précédences humaines ; données fictives uniquement et composant non monté. Garder les protections modernes, aucune réactivation de la projection ancienne.
- Tests React : 4 anciens noms it/test conservés sur 21 actuels ; les 85 lignes historiques non vides (trim) forment une sous-séquence ordonnée du fichier moderne. 17 cas nommés supplémentaires (calendriers/précision, statuts, cycles, identités, limites, immutabilité, absence de contrôles d'écriture). Ce rapprochement textuel n'est pas une nouvelle exécution des anciens tests ni une preuve de parité totale.

Décision candidate KEEP_CURRENT_NO_BULK_REPLAY pour les quatre chemins ; aucun changement des quatre fichiers, aucun portage supplémentaire. 80 dispositions antérieures qualifiées dans leur périmètre + 4 candidates = 84/84 chemins avec disposition de non-rejeu/conservation. Cela ne clôture PAS M32-050 : revue des besoins fonctionnels/écarts de couverture des 20 paires historiques, décisions de portage ciblé ou refus explicite par besoin et preuves modernes encore requises. M32-007 [ ] (quatre REVIEW #215 et autres décisions de réconciliation), M32-050 [ ], M32-078 [ ]. Les deux PR historiques restent DRAFT NON_ADMITTED. Aucun test historique exécuté, aucun fichier opérateur ouvert.

Parent #445 CI #46175629795 SUCCESS HEAD 3252b479e3c2eee1bb8315ec3ee090a095ebefd1 ; postmain #46200023852 SUCCESS SHA exact main, job #141149898126 ; test #48 ok et Chromium fictif 114/114 deux fois. 21/83. Tous STOP maintenus. Nouvelle CI exacte et postmain obligatoires.
