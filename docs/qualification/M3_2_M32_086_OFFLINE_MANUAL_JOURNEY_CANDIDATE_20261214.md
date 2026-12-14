# Qualification M32-086 sur #505

Le cas Chromium 112 exerce le carnet fictif déjà chargé, hors ligne, en modes Vite et précompilé. Les contrôles Windows constatent l’absence des processus Ollama au début et à la fin de chaque parcours. SYNTHETIC_OFFLINE_MANUAL_JOURNEY_ONLY · 2026-12-14 SHA=4cb1b6045c39832f7541f187b8126e025d48b721 RUN=#49213271663 JOB=#151397724704 · STEP=44 SUCCESS (119/119 × 2) · #38 #7702717878 · SOURCE_AND_FIXTURE_ONLY · NO_RUNTIME_ADMISSION. [Journal Windows](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/49213271663/job/151397724704#step:44:1) · [Décision #38](https://github.com/LaurentCOLL1/Fabulaxiom/issues/38#issuecomment-7702717878)

# M32-086 — Parcours manuel hors ligne dans l’atelier fictif

La [CI indépendante de #504](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/49197119773/job/151345652019) a réussi sur le SHA exact du parent. M32-054 est qualifiée sur sources et données fictives. [Qualification dans le journal #38](https://github.com/LaurentCOLL1/Fabulaxiom/issues/38#issuecomment-7687216433).

M32-086 reste ouverte. Son contrôle Windows doit confirmer le cas 112 et le marqueur `M32_086_OFFLINE_MANUAL_JOURNEY_PASS` en modes Vite et précompilé. La qualification requiert ensuite une CI indépendante du push sur main.

**14 décembre 2026 · Candidat sur branche · OPEN_NOT_ACCEPTED**

La préparation précédente a été reportée sur le parent [#504](https://github.com/LaurentCOLL1/Fabulaxiom/pull/504), SHA `bb0e331a080897d9fcf912bee414348bf69733fa`. Le pilote `9281d7196d4f61d270dcecc09b213ba7dcfa5451` reprend le parcours hors ligne du cas 112 ainsi que le filtre des champs introduit par #504. Les 119 cas existants sont conservés.

Le cas 112 a réussi localement dans Chromium avec le carnet issu de #504. Le réseau était coupé avant l’ouverture de l’atelier et le résultat couvre la création, la correction et la consultation des versions fictives. Le contexte est revenu en ligne à la fin. Les observations des processus Ollama restent à exécuter sur Windows.

La [postmain indépendante #49197119773](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/49197119773/job/151345652019) de #504 était en cours au relevé [#38](https://github.com/LaurentCOLL1/Fabulaxiom/issues/38#issuecomment-7685356392). Après son succès et la vérification des preuves M32-054, préparer la PR de M32-086 à partir de ce parent. CI Windows du nouveau HEAD et postmain indépendante requises pour M32-086. Vérifier le cas 112 et le marqueur `M32_086_OFFLINE_MANUAL_JOURNEY_PASS` en modes Vite et précompilé. M3.2 reste `IN_PROGRESS_NOT_ACCEPTED`.

## Historique de la préparation sur #503

**14 décembre 2026 · Candidat sur branche · OPEN_NOT_ACCEPTED**

Parent vérifié [#503](https://github.com/LaurentCOLL1/Fabulaxiom/pull/503) sur `79d9854840a3278d9db93a83db8440d0c038e50c`. La [postmain Windows #49170606512](https://github.com/LaurentCOLL1/Fabulaxiom/actions/runs/49170606512/job/151260287167) confirme le parent. Elle ne contient pas la modification ci-dessous.

## Parcours vérifié

Le cas Chromium existant `112-m32070-manual-calendar-dated-event-correction` est conservé. Le pilote comprend toujours 119 cas par mode. Le cas 111 de M32-075 conserve son contrôle de consultation au clavier.

1. Le laboratoire de démonstration est déjà chargé. Le navigateur passe hors ligne avant d’ouvrir le carnet.
2. L’auteur crée un calendrier fictif et une ancre exacte. Une révision manquante entraîne un refus. Le choix explicite de la source permet de créer puis de corriger un événement.
3. Les deux versions et leur source restent consultables. Un second événement reçoit une date approximative. Le passage à un autre univers laisse la liste vide.
4. Durant le parcours, le pilote refuse toute requête observée, toute nouvelle connexion WebSocket et tout rejet par la directive CSP `connect-src`. Il vérifie l’état hors ligne au début et à la fin, puis rétablit le contexte pour le cas suivant.

## Limites de la preuve

Le cas 112 extrait du pilote est passé localement sur un composant isolé dans Chromium, avec les deux univers fictifs et les révisions du laboratoire. Le navigateur est revenu en ligne. Le contrôle des processus Windows n’a pas été exécuté localement.

Uniquement sur le runner Windows hébergé par GitHub, le pilote vérifie avant et après le parcours l’absence des processus nommés `ollama`, `ollama app` et `ollama_llama_server`. Il ne lance ni ne ferme Ollama. Ces deux observations ne prouvent pas l’absence continue de tout moteur. Le marqueur `M32_086_OFFLINE_MANUAL_JOURNEY_PASS` requiert ces deux observations et la réussite du parcours dans le mode indiqué.

Pilote candidat `5bee2cb1d4a944d33f89c9524d3dd2e21778342f` sur la base de #503. Avant toute qualification, intégrer les modifications de la PR #504 si elle est fusionnée, vérifier le nouveau blob du pilote et actualiser la continuité. Contrôler le cas 112 et le marqueur dans les deux modes, Vite et précompilé, sur la CI Windows du HEAD exact puis sur la postmain indépendante. Le SHA du parent ne vaut pas preuve du candidat.

Aucun démarrage à froid de l’application, aucune recette opérateur, aucun accès Tauri, SQLite ou writer. Le statut de M3.2 reste `IN_PROGRESS_NOT_ACCEPTED`. Tous les STOP restent actifs.
