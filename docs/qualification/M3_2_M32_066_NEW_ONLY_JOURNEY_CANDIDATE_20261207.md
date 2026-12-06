# M32-066 — définition du parcours projet neuf (candidat documentaire)

07/12/2026 — SOURCE_ONLY, NO_OPERATOR_EXECUTION, NO_RUNTIME_ADMISSION. Parent d551c45e1962494ccc2c1a026fdd8fc0edd1e4d5, #480 CI #47658786155 et postmain #47711088699 PASS ; #38 #7466615665. M32-066 reste ouverte. Aucun ordre d'exécution.

## Identité
Conserver l'unique profil opérateur choisi com.fabulaxiom.greenfield.v1 ; aucun autre profil ni modification de stockage. NEW_ONLY désigne la provenance d'un nouveau projet/dataset explicitement autorisé, pas le seul identifiant du profil. EXISTING_PROFILE, données historiques ou racine ambiguë : refus, aucun import, migration 007, activation ou écriture automatique. Le garde source tools/test_m32_greenfield_profile_contract.py vérifie la séparation des identifiants et le plafond automatique v6, pas l'identité des fichiers Windows.

## Parcours cible après gates indépendants

| Étape | Action et résultat attendu | Refus |
| --- | --- | --- |
| 1 | Identifier un nouveau projet et son autorité NEW_ONLY distincte ; afficher profil, projet et session. | STOP si identité, provenance ou session non prouvées. |
| 2 | Créer/sélectionner Universe, Novel et Scene (chapitre parent), révision source immuable ; limiter les choix à l'univers courant. | Aucun ID étranger ni changement implicite de projet. |
| 3 | Définir un calendrier fictif par univers ; choisir exact, approximatif, relatif ou inconnu ; afficher précision. | Refus des champs incohérents, aucun ordre inventé. |
| 4 | Créer une ancre liée à la scène et sa révision ; déclarer précédence explicite ; afficher monde/narration/révélation indépendamment. | Refus cycles et liens inter-univers ; conserver l'état précédent. |
| 5 | Prévisualiser, confirmer, enregistrer uniquement via service admis et session/génération valide ; correction non destructive. | Aucun IPC writer ou SQL direct ; tant que non admis, lecture/fixture uniquement. |
| 6 | Fermer proprement ; retrouver les mêmes IDs, ancres, liens et révisions après réouverture ; sauvegarde vers destination neuve et restauration distinctement autorisée. | Aucun écrasement, bascule automatique, recovery silencieux ni reprise ambiguë. |
| 7 | Permettre le parcours manuel avec Ollama désactivé ; aucun modèle, embedding, cloud ou API payante obligatoire. | Aucun appel réseau nécessaire au parcours cible ; preuve hors ligne réelle distincte M32-086. |

## Preuves et limites
- M3_2_ROUTE_C_GREENFIELD_PRODUCT_PROFILE_20261026.md : profil distinct, parcours M1/M2 ; configuration source, pas de consentement actuel.
- M3_2_GREENFIELD_NEW_ONLY_DISPOSABLE_V7_CHRONOLOGY_PERSISTENCE_20261027.md : témoin Rust jetable, calendrier, ancres, précédence, révision, refus et réouverture ; pas de vraie navigation ou autorité Windows opérateur.
- M3_2_ROUTE_C_GREENFIELD_BACKUP_RESTORE_20261026.md : contre-exemple de bascule d'activation sur racine occupée ; ne pas assimiler conservation des octets à autorisation de restaurer.
- M32-049/051 et M32-069–076 : scopes source/fixture existants ; aucune preuve transférée vers 066, 067, 068, 085, 086, 089, 099.

Prochaine décision : relire la définition contre M32-066 ; distinguer définition et recette opérateur. CI exacte et postmain indépendante ; aucun nouveau test fonctionnel pour cette tranche. Toute vraie opération Windows reste soumise à un consentement distinct (M32-008) ; aucune commande proposée ici.

M3.2 IN_PROGRESS_NOT_ACCEPTED ; PRODUCT_FIRST_PARALLEL_SAFETY. Writer/R1–R9 NOT_PROVEN ; P4 STOP ; G2B NOT_ACCEPTED ; G2C NOT_AUTHORIZED ; G3 STOP_UNAVAILABLE ; PENDING_EXTERNAL_ATTESTATION(21/3/2), prospective NOT_STARTED ; R2 STOP, R3 partiel, D3c conception, D3b-4/5, D3b-5 STOP ; main/WAL/SHM, live SQLite WAL-index et ABA NOT_PROVEN ; glib #160 OPEN_NOT_REMEDIATED. STOP v6/v7, M:\Fabulaxiom, Greenfield, backups, IPC writer, 007, Hello, recovery.
