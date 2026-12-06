**06/12/2026 — qualification observée du registre, clôture candidate uniquement.** M32-050_TERMINAL_REGISTRY_CI_SCOPED ; CI #47602424953 HEAD 4b84baa53bc65fd7b9ca06bbe2f0a6b525859fc1, job #145933436543 étape 33 PASS ; SHA256 4e490e7202e2f8b93e15abab4e5cfea05329cb0d6d5a3ce7a21422b53a70e303 ; #38 #7451181992. JSON registre inchangé ; nouvelle CI exacte et postmain indépendante requises ; aucun rejeu, aucune fusion historique, aucune équivalence ou admission runtime.

# M32-050 — dossier de décision de sortie candidat (06/12/2026)

CANDIDATE_NOT_CLOSED ; SOURCE_ONLY_CANDIDATE_UNQUALIFIED ; NO_SEMANTIC_EQUIVALENCE ; NO_RUNTIME_ADMISSION.
Objectif unique : réconcilier la PR historique #35 sans fusion en bloc. 21/83 reste le compteur réel ; 22/82 uniquement après décision et preuves qualifiées. Aucune clôture M32-007/078, aucun changement de gate. Parent #476 MERGED, SHA 53090348315f256cbe85853566ee158e5a6befb5, CI #47587943140 PASS HEAD exact 6dcab82881eb2a359b5d5b89494689172f0d32c1 job #145887319760 98 SUCCESS, 803 frontend, Chromium 119/119 x2, six tests nominatifs step94 PASS ; postmain #47600609688 désormais SUCCESS SHA exact 53090348315f256cbe85853566ee158e5a6befb5, job #145927716256 97 SUCCESS / 1 SKIP PR-only, step94 six PASS, 803 frontend, Chromium 119/119 x2 ; #38 #7450489015. #38 #7450322749.

## 84 chemins et 20 paires : décision de non-rejeu, pas abandon des besoins

Le registre JSON associé réconcilie les 84 chemins avec le blob historique et le blob exact du parent, ou son absence. Arbres non tronqués : #35 197 entrées, parent 693, 84/84 blobs historiques conformes, 5 identiques / 11 divergents / 68 absents (26 docs, 40 Python, 2 Rust). Les décisions ci-dessous concernent le destin des implémentations historiques, pas la réalisation intégrale du produit. Garder les références au SHA ancien, ne pas merger #35, ne pas réactiver les CLI ou IPC. Le besoin résiduel reste attaché à une exigence ouverte, pas assimilé à un PASS. Le choix de reporter le comparateur groupé autonome est une décision candidate de périmètre, pas une suppression de fonctionnalité ni une acceptation utilisateur nouvelle.

| Stage | Décision proposée | Limite et responsabilité ouverte |
| --- | --- | --- |
| 11 | REFUSE_LEGACY_AUTHORITY_TOOL | G2/R1 identity/token/paths require current independently authorized protocol, not legacy CLI. M32-008, M32-009, M32-039, M32-040 |
| 12 | REFUSE_LEGACY_AUTHORITY_TOOL | Hash and multi-root observations are not independent source authority; preserve historical reference only. M32-032, M32-033, M32-034, M32-035, M32-036, M32-039 |
| 13 | REFUSE_LEGACY_AUTHORITY_TOOL | Git SHA does not confer authority, permission or attestation. M32-021, M32-039, M32-098 |
| 14 | REFUSE_LEGACY_AUTHORITY_TOOL | Historical archive semantics do not attest SQLite physical provenance. M32-021, M32-032, M32-036 |
| 16 | REFUSE_LEGACY_AUTHORITY_TOOL | Old 26-role custody does not prove a trusted chain or resolve five missing witnesses. M32-032, M32-033, M32-034, M32-035, M32-036, M32-043 |
| 18 | REFUSE_LEGACY_AUTHORITY_TOOL | Opening any operator database or sidecar is prohibited; native modern gate remains required. M32-039, M32-042, M32-044, M32-047 |
| 19 | REFUSE_LEGACY_AUTHORITY_TOOL | JSON declarations and a legacy file CLI cannot substitute for authenticated evidence. M32-021, M32-098 |
| 20 | KEEP_MODERN_AND_TRACK_GAPS | Stage20/21 28T/22D/0P modern scoped witnesses; no withdrawal mutation, no fabricated event IDs or correction reasons. Actual correction and history remain separately open. M32-055, M32-057, M32-061, M32-081, M32-099 |
| 21 | KEEP_MODERN_AND_TRACK_GAPS | Preserve raw declared dates, current/historical identities and isolated graph; no historical snapshot API or exact DTO parity. M32-054, M32-059, M32-061, M32-079, M32-082, M32-083 |
| 22 | KEEP_MODERN_AND_TRACK_GAPS | Modern three independent views and scalar ID presentation; retain history and no editing. Actual integration, old batch API and correction motives not established. M32-055, M32-067, M32-081, M32-083, M32-099 |
| 23 | KEEP_MODERN_AND_TRACK_GAPS | Keep bounded numerical pagination, 512 ceiling and full graph validation; no old opaque cursor, token or variable width. Revisit only if actual usability requires it. M32-067, M32-099 |
| 24 | KEEP_MODERN_AND_TRACK_GAPS | Modern literal NFC label matching, exact identities, status/date filters and full graph validation. Do not copy Python casefold/cursors or infer provenance; full operational navigation still open. M32-061, M32-067, M32-082, M32-099 |
| 25 | KEEP_MODERN_AND_TRACK_GAPS | Explicit current endpoint selection and whole-world graph; presentation filters are not access authority. Old Python endpoint restriction and serializer not ported. M32-058, M32-060, M32-080, M32-099 |
| 26 | KEEP_MODERN_AND_TRACK_GAPS | Shortest authored witness, scalar edge tie-break, no total order. 72/511 links proven in #475; #476 six invalid identity cases source CI PASS, postmain pending. Preserve 512 ceiling and reasons. M32-058, M32-060, M32-080, M32-099 |
| 27 | KEEP_MODERN_AND_TRACK_GAPS | Render complete ordered chain, omit anchor metadata, retain authored link reasons; no ID-only serialization, runtime freezing or historic cursor. M32-067, M32-080, M32-099 |
| 28 | KEEP_MODERN_AND_TRACK_GAPS | Full bounded witness replaces legacy paged witness and context fingerprint. UI integration and ergonomics remain open. M32-067, M32-099 |
| 29 | KEEP_MODERN_AND_TRACK_GAPS | Modern explicit selection locators and graph-stable witness, no stale cursor or inferred ordering; preserve partial evidence and actual UI work. M32-067, M32-082, M32-099 |
| 30 | DEFER_DISTINCT_READONLY_BATCH_NEED | Do not port historical 1–16 pairs DTO. Modern 1–8 selected-pair impact preview is not an equivalent API; a standalone read-only explicit batch remains an open product decision with acceptance criteria below. M32-067, M32-099 |
| 31 | DEFER_DISTINCT_READONLY_BATCH_NEED | Old repeated/reversed-pair grouping and corrupted DTO checks are not equivalent to modern duplicate refusal. No relaxation of existing impact contracts; standalone coherence only if independently accepted. M32-058, M32-080, M32-099 |
| 32 | DEFER_DISTINCT_READONLY_BATCH_NEED | No legacy handoff serializer, cursor, or implied runtime/attestation. Read-only result transport and integration are separate future requirements. M32-067, M32-068, M32-088, M32-099 |

### Preuves déjà disponibles et frontières

- 84/84 dispositions de chemin source-only qualifiées avant #446, voir M3_2_PR35_STAGE23_BOUNDED_PAGINATION_DECISION_20261129.md et les rapports SQL/build/continuity/docs/absent-code/four-divergent-code. Réaudit exact du parent ci-dessus.
- Stage20/21 : 28 T / 22 D / 0 P documentaire qualifiée par #473 ; pas de parité ou de retrait mutatif.
- Stage24/25/29 : 110 historiques, 50 T / 55 D / 5 P initiaux ; cinq P couverts par témoins modernes qualifiés, rapport M3_2_PR35_STAGE24_29_PARTIAL_NEEDS_QUALIFICATION_20261204.md. Ne pas modifier rétroactivement les comptes.
- Stage22/26/27/28 : 117 dispositions nominales dans le rapport #476, 60T/56D/1P ; step94 apporte six témoins au dernier P, 61T/56D/0P couvert dans le périmètre moderne par source CI et postmain #476 exactes.
- Stage30/31/32 : 41/37/34 assertions lues (112), références de #35 et revue du 22/11, APIs modernes d'impact création/réparation 1–8 paires et 24 tests existants ; contrat différent. Décision de non-portage des trois scripts et tests historiques, pas de prétendue couverture des 112 anciens tests. Le comparateur read-only autonome éventuel est une fonctionnalité distincte à instruire dans M32-067/099. Aucun ancien test exécuté.
- Autorité Stage11/12/13/14/16/18/19 : non-portage motivé par absence d'autorité et interdictions actuelles, non par équivalence. Les preuves manquantes et l'attestation restent ouvertes.

### Besoin distinct Stage30/31/32 : conditions si retenu
- Explicitly requested pairs only, request order maintained; no global or cross-pair inferred chronology.
- Fail closed for entire request if any invalid pair or foreign/stale historical identity; no partial success.
- Choose modern bound and repetition policy independently of historic Python API; do not change existing 1–8 impact API or duplicate refusal.
- Retain source IDs, authored witness orientation and motives, distinguish same/incomparable; no cursor or serialization unless product need established.
- No writer, IPC, SQLite, source access, persistence or attestation; separate approval for mounted/runtime integration.

### Conditions concrètes de la 22e clôture

1. Vérifier la postmain exacte #476 et compléter la preuve de #476 ; vérifier que le parent et les 84 classifications n'ont pas dérivé.
2. Examiner et valider ce registre, notamment la décision de non-portage Stage30/31/32 avec maintien de leurs besoins dans M32-067/099. Ne pas exiger une parité intégrale avec tous les prototypes, mais ne pas déclarer ces fonctionnalités livrées.
3. Faire évoluer les gardes de clôture de tools/test_m32_legacy_pr_reconciliation.py, tools/test_m32_completion_master_checklist.py, tools/test_m32_requirements_traceability.py et autres références éventuelles : conserver tous les tests négatifs historiques, remplacer les interdictions littérales de clôture uniquement par une condition stricte de preuve dédiée M32-050, sans permettre M32-007/078, une admission runtime ou un compteur arbitraire. Corriger la restriction de date novembre pour une date de preuve réelle en décembre. Vérifier la matrice et les preuves individuelles de la 22e clôture.
4. Mettre à jour checklist, matrice et continuités (22/82 uniquement sur candidat de clôture clairement identifié), CI Windows HEAD exact, diff/reviews/threads/Protect main strict bypass=[], guarded squash expected_head_sha, postmain indépendante. Jusqu'à ce dernier PASS, M32-050 n'est pas déclarée définitivement clôturée.

Le registre est préparatoire : il n'a pas encore passé sa CI, aucune case cochée, gardes conditionnels candidats : aucune clôture sans attestation de CI du registre, aucune ancienne assertion de sûreté supprimée. Les exigences de preuve restent inchangées. #35/#215 DRAFT NON_ADMITTED, quatre REVIEW #215 non admises. M32-007 [ ] ; M32-050 [ ] ; M32-078 [ ] ; M32-075 [x] scoped qualifiée ; 104 tâches identifiées : 21 clôturées, 83 encore ouvertes ; 21/83. M3.2 IN_PROGRESS_NOT_ACCEPTED ; PRODUCT_FIRST_PARALLEL_SAFETY.
STOP Writer/R1–R9 NOT_PROVEN ; P4 STOP ; G2B NOT_ACCEPTED ; G2C NOT_AUTHORIZED ; G3 STOP_UNAVAILABLE ; PENDING_EXTERNAL_ATTESTATION(21/3/2), prospective NOT_STARTED ; R2 STOP, R3 partiel, D3c conception, D3b-4/5, D3b-5 STOP ; main/WAL/SHM, live SQLite WAL-index et ABA NOT_PROVEN ; glib #160 OPEN_NOT_REMEDIATED. STOP v6/v7, M:\Fabulaxiom, Greenfield, backups, IPC writer, 007, Hello, recovery.
