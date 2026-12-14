@AGENTS.md

# FocusFlow — Notes pour Claude

## Contexte du projet

Application web de productivité combinant un **timer Pomodoro** et un **lecteur multi-sources**
(catalogue de vidéos YouTube lofi/chill, playlists YouTube, Spotify Premium, streams/VOD Twitch).
Objectif : aide à la concentration, gratuit et public, déployé sur Vercel.

> ⚠️ Ce fichier décrit l'état **réel** du projet (bien au-delà du MVP initial). Le code fait foi ;
> mets ce document à jour quand l'architecture évolue.

## Analyse marché (résumé)

Concurrents proches : Lofidoro, Lofi Girl Extension, Pomofocus, Nesto, Foci, Lofizen.
Gap principal : aucune app ne combine proprement catalogue curated + Pomodoro solide + stats +
ambiances mixables dans une seule expérience bien maintenue.

## Stack technique

- **Framework :** Next.js **16** (App Router, Turbopack) + React **19** + TypeScript
- **Styles :** Tailwind CSS **v4** (tokens `foreground`/`background`/`card`, helper `cn()` dans `lib/utils`)
- **State :** Zustand **v5** + middleware `persist` (une clé `focusflow-*` par store)
- **Auth & sync :** Supabase (Google OAuth + tables `custom_videos`, `todos`, `user_playlists`,
  `profiles`, `work_sessions`, `projects`, `user_state`, `local_playlists`, + amis `public_profiles`/
  `friendships`/`friend_stats`, + `user_devices`/`device_events`/`status_feeds`, écrites par RPC). Tout passe par `lib/db.ts`/`lib/friends.ts`, **no-op si Supabase non
  configuré** (mode localStorage seul). ⚠️ Au **changement de compte** sur un navigateur, le localStorage
  est purgé avant merge (`resetLocalDataIfAccountChanged`) — sinon contamination entre comptes.
- **YouTube :** IFrame API (embed direct, aucune clé requise pour la lecture).
  - **Vraies playlists** (`PL/OL/UU/FL/LL/RDCLAK`) : `player.loadPlaylist({list, listType})` dans `onReady`
    + `setLoop(true)` (jamais `videoId`+`list` combinés dans le constructeur → sinon autoplay aléatoire).
  - **Mixes radio `RD…`** : personnalisés/non embarquables → résolus en liste de videoIds via la route
    `app/api/youtube/mix` (parse `ytInitialData`), puis joués via **file maison** (cf. ci-dessous).
  - **File maison** (mixes radio + **File FocusFlow**) : YouTube n'enchaîne pas de façon fiable une liste
    d'IDs arbitraires en embed → on gère la progression nous-mêmes (`onStateChange` ENDED → `loadVideoById`
    du suivant ; `queueRef`). Skip via cette file ou `nextVideo()`/`previousVideo()` (vraies playlists).
  - **« Calé sur la vidéo »** (vidéo simple seulement) : route `app/api/youtube/schedule` (chapitres
    `chapterRenderer`/`macroMarkersListItemRenderer`, sinon description, + `lengthSeconds` ; parse dans
    `lib/ytSchedule.ts`), annotation manuelle `schedule` de `data/videos.ts` prioritaire ; le minuteur est
    piloté par `currentTime` (`timerStore.videoSync`, pas pur `lib/videoSync.ts`, lu chaque seconde dans
    `/session`). Incompatible Flowtime, Dernier train, radio, playlists, file, Spotify, Twitch.
- **File FocusFlow :** liste ORDONNÉE de vidéos YouTube choisies par l'utilisateur (titres exacts,
  contrôle total), seule façon fiable d'avoir SES morceaux (les radios `RD…` étant personnalisées).
  `store/queueStore.ts` (+ `fetchVideoMeta` oEmbed), UI `components/QueuePanel.tsx` (onglet Bibliothèque),
  sélection via `sessionStore.selectQueue()` / flag `playQueue`. Lecture = file maison ci-dessus.
- **Lecture unifiée (`lib/playback/`) :** interface `PlayerAdapter` (load/play/pause/seek/next/
  previous/volume/shuffle/loop, file « À venir », `getSuggestions`, piste normalisée `Track`) et
  adaptateurs **YouTube** (file maison + pièges connus), **Spotify**, **Twitch** (live : pas de
  suivant ni de suggestions, lien « Ouvrir sur Twitch »). `useSessionMedia` résout la source,
  `components/session/SessionMedia.tsx` la rend, `UpNext.tsx` = panneau « À venir ». La page de
  session ne distingue plus les sources. **Lecture continue** (`continuation.ts`) : boucle ON =
  on reboucle ; OFF + minuteur actif = prolongation par des titres proches de TOUTE la playlist
  (YouTube : radios RD round-robin ; Spotify : `spotifySuggest.ts`, endpoints coupés fin 2024 →
  repli top titres des artistes / recherche). Tests : `npm test` (vitest, 33) et
  `npm run test:e2e` (Playwright, 13 ; lancer sur un build : `E2E_BASE_URL=http://localhost:3100`,
  le serveur de dev sature la mémoire). Les tests coupent le splash via `focusflow-splash=off`.
- **Rue de nuit (`lib/rue/`, `components/RueScene.tsx`) :** photos préparées par `scripts/rue/`
  (profondeur Depth Anything V2 Small, SAM, LaMa : tous Apache 2.0) en 4 plans + masques, servies
  depuis `public/rue/<id>/` ; manifeste `lib/rue/scenes.ts` (34 scènes, crédits : les 11 rues de nuit d'origine + 23 points de vue
  ajoutés le 2026-11-23, de jour et de nuit, Vietnam, Indonésie, Japon, États-Unis, Norvège ;
  **photos de jour** : `day: true` côté manifeste = pas de pluie, `"day": true` dans scene.json =
  pas d'enseignes ni de fenêtres animées). Rendu WebGL2 brut :
  maillage déplacé, pluie, néons, brume, bloom ; événements `pomodoroDone`/`goal`/`next`,
  `setScroll`/`setPaused`. Utilisée par la landing (en **boucle vidéo pré-rendue**, `RueLoop`), la **pause** de session et le **mode
  Spotify** (jamais sous une vidéo). Banc d'essai : `/lab/rue` (`?friends` = 8 amis simulés).
  **Fenêtres des amis** : `setFriendWindows([{windowId, state, flickerAt}])` (16 au plus, uniforms
  `uFriendWin`), fenêtres lues dans `ids.webp` (canal G) au quart de la résolution, profondeur lue
  dans les textures du moteur (`readPixels`, canal du plan visible) ; voir « Amis ».
  **« Ta rue »** (`components/FriendStreet.tsx`) : à la pause, si tu as des amis, une vraie façade
  (`public/rues-amis/facade/`, fenêtres annotées à la main) remplace la scène aléatoire
  (`components/PauseStreet.tsx`) ; ce n'est pas le moteur WebGL (calques CSS par fenêtre).
- **Spotify :** OAuth + Web Playback (Premium), helpers dans `lib/spotify.ts`
- **Twitch :** OAuth + embed live/VOD, helpers dans `lib/twitch.ts` (+ route `app/api/twitch/token`)
- **Audio :** sons de transition générés en **Web Audio API** (aucun fichier audio)
- **Notifications :** Web Notifications API
- **Coach IA (optionnel) :** route serveur `app/api/coach/route.ts` multi-fournisseur **Groq → Gemini → repli local**.
  Clés **uniquement côté serveur** (`GROQ_API_KEY` / `GEMINI_API_KEY`), jamais envoyées au client.
  Sans clé, le coach utilise le **planificateur heuristique local** (`lib/coach.ts`) — toujours gratuit.
- **Deploy :** Vercel (gratuit)

## Navigation (refonte ergonomie — Lot 2)

Navigation simplifiée à **4 destinations** (au lieu de 7 onglets) via une **nav persistante** :
**sidebar verticale** (desktop) + **barre d'onglets basse** (mobile) — `components/AppNav.tsx`,
pilotée par `store/navStore.ts` (`section` : accueil / ecouter / organisation / activite).
La section **Écouter** regroupe 6 sources (Radio · Catalogue · Découvrir · Ma bibliothèque · Spotify · Twitch)
derrière un **sous-sélecteur** (`MediaTab` dans `app/page.tsx`, `navStore.mediaSource`).
**Palette de commandes ⌘K / Ctrl+K** globale (`components/CommandPalette.tsx`, montée dans `layout.tsx`)
pour sauter à toute section/action au clavier. **Lancer en une phrase** (2026-11-24) : la palette comprend
« 50 min rapport lofi kyoto », un lien YouTube/Spotify/Twitch collé, « deep spotify », « comme hier »
(analyse `lib/quickLaunch.ts`, plan pur `lib/launchPlan.ts`, application `lib/launch.ts` →
`/session` direct, sans `/settings`). Bloc « Compris » (pastilles Durée/Tâche/Musique, Tab pour
corriger ; seul un choix explicite du média confirme une analyse peu sûre) ; ambiguïté = choix listés,
jamais de lancement silencieux ; fermer la palette annule un lancement en cours ; Spotify sans connexion =
message, jamais de vidéo de repli. `selectMedia()` (lib/launch.ts)
est partagé avec les routines et le « Go » du sprint. `app/page.tsx` dérive l'ancien `activeTab` de `navStore`
(blocs de contenu inchangés).

## Flux principal (routes)

`/` (accueil — 4 sections : **Aujourd'hui** (dashboard, défaut) / **Écouter** [Catalogue · Bibliothèque ·
Spotify · Twitch] / **Organisation** / **Activité**)
→ `/settings` (choix du preset Pomodoro + tâches Kanban + Coach + « enregistrer comme routine »)
→ `/session` (plein écran : lecteur + timer + tâches + post-its + respiration)
→ `/summary` (résumé + objectif + focus score + **réflexion/journal** + stats)
→ `/insights` (statistiques détaillées : focus par heure/jour, évolution du Focus Score, export CSV/JSON)
→ `/wrapped` (récap hebdo « Wrapped » + carte PNG partageable).
Routes API : `app/api/twitch/token`, `app/api/coach` (tâches **et** plans sprint),
`app/api/calendar/[token]` (flux ICS public, service role). Auth callbacks dans `app/auth/*`.

**Démarrer une session** depuis le dashboard renvoie au **Catalogue** (« Choisis ton ambiance ») pour
choisir le média, qui enchaîne sur `/settings`. Les **routines** appliquent leur média et vont direct à `/settings`.

## Fonctionnalités implémentées

**Cœur**
- Timer Pomodoro configurable (presets `classic` / `deep` / `custom` / **`flowtime`**, work / short-break /
  long-break, sessions avant pause longue)
- **Mode Flowtime** : chrono croissant sans limite, pause méritée = temps ÷ 5 (bornée 2–25 min) —
  `flowSeconds` / `finishFlow()` / `accumulateFlow()` dans `store/timerStore.ts`
- **Timer flottant** Picture-in-Picture (Document PiP, Chrome/Edge ; bouton masqué ailleurs) :
  mini-fenêtre toujours au premier plan avec pause / distraction / fin de flow — `components/PipTimer.tsx`
- **Téléphone télécommande** (lot 7) : bouton « Télécommande » (icône téléphone) dans la rangée de la
  session → panneau QR (SVG généré localement, `lib/remote/qr.ts`, sans dépendance) + code de 6 caractères,
  lien `/remote#c=<code>&k=<secret>`. Le téléphone doit être **autorisé sur l'ordinateur** (« Un téléphone
  veut se connecter. Autoriser ? »), après avoir comparé le **code de confirmation** à 4 chiffres affiché
  des deux côtés ; seules les commandes d'un appareil appairé, **signées par sa clé ECDSA**, sont appliquées. Le téléphone (sans compte, hors AuthGate) affiche le temps restant en sodium
  (depuis `endsAt`, corrigé du décalage d'horloge) et envoie Pause/Reprendre, Distraction, Suivant : mêmes
  chemins que les boutons, la touche D et la Media Session. « Téléphone connecté » si un message < 15 s.
  Promesse honnête : marche tant que l'écran du téléphone est allumé (Wake Lock demandé), pas de vibration,
  pas de Web Push. Fermer le panneau ne coupe rien ; « Déconnecter » ferme le canal.
- **Emporter la session sur le téléphone** (lot 7, même panneau, onglet « Continuer sur le téléphone » →
  `/handoff#c=…&k=…`) : rien ne part avant « Un téléphone demande la session. Autoriser ? » sur
  l'ordinateur ; l'ordinateur envoie alors l'état complet, figé (même restant si le téléphone redemande) (réglages, mode, `endsAt`, pomodoro, heure
  d'arrêt, tâches bornées, média : vidéo + position, file maison ids + piste en cours, radio, Spotify si
  le téléphone y est connecté, Twitch), le téléphone hydrate ses stores (`lib/remote/handoffApply.ts`,
  `closeActiveSession` d'abord sauf si c'est la même session) seulement après le « bye handed-off » de
  l'ordinateur ; il renvoie l'accusé (avec le nonce reçu dans le handoff) toutes les 1,5 s, 10 s au plus,
  sinon « Transfert incertain » ; puis ouvre `/session` avec
  « Toucher pour reprendre » (autoplay iOS ; la seconde est recalculée au toucher). À l'accusé,
  l'ordinateur crédite son partiel par le chemin de « Terminer » (`finishSession`) et s'arrête ;
  sans accusé il continue ; un accusé est refusé si le mode ou le nombre de pomodoros a changé depuis
  l'envoi. **Crédit unique** : le téléphone reçoit `cycleSeconds` = restant à l'envoi
  (Flowtime : tout est crédité sur l'ordinateur, le flow repart à zéro). Un code = un seul téléphone.
  La file reprise est une **file de session non persistée** (`queueStore.sessionItems`, effacée par
  toute sélection) : la File d'attente de l'utilisateur n'est jamais écrasée. Tâches de la session
  seulement ; une tâche déjà connue du téléphone ne prend que le statut.
  Session reprise sans compte : `/session` et `/summary` passent l'AuthGate dans cet onglet
  (`focusflow-handoff-guest`, sessionStorage, effacé à la connexion et dès qu'on quitte ces pages,
  `lib/remote/paths.ts`).
  **Realtime broadcast requis, aucune table** : canal `ff-remote-<SHA-256 tronqué de code+secret>`
  (Supabase Realtime en broadcast, clé anon, rien en base, pas de `lib/db.ts`). **Messages chiffrés et
  authentifiés en AES-GCM 256** (clé dérivée du secret par HKDF-SHA-256, sel = code, IV aléatoire de 96 bits,
  données associées « ff-remote v1 » ; altéré, d'une autre clé ou en clair = ignoré ; le relais ne lit
  rien), 160 Ko au plus (le handoff est réduit à l'envoi, `fitHandoff`), `lib/remote/crypto.ts`,
  `channel.ts`. **Identité du téléphone** : paire ECDSA P-256 par appareil (clé privée non extractible,
  IndexedDB `focusflow-remote`, régénérée si indisponible), id = empreinte SHA-256 de la clé publique
  (pas un jeton copiable), code de confirmation dérivé de la même empreinte ; commandes et accusé signés
  (`lib/remote/deviceKey.ts`). WebCrypto exige https (ou localhost) ; sans Supabase, bouton masqué en production,
  BroadcastChannel en dev ou build `NEXT_PUBLIC_LAB=1` (forçable par `focusflow-remote-transport=local`).
- **Le minuteur qui connaît ton agenda** (lot 4) : adresse iCal privée collée dans le profil
  (section « Agenda », `components/AgendaSettings.tsx`, Tester / Retirer). Au démarrage d'un pomodoro, une
  réunion « occupée » avant sa fin le **raccourcit par défaut** (marge 5 min), ligne visible sous le
  minuteur « Réunion d'équipe à 15:00. Fin à 14:55. » + « Garder 25 min » / « Ignorer la réunion » ;
  moins de 15 min devant : « Pas assez pour un pomodoro. » + Attendre / Démarrer quand même ; un cycle qui
  finit sur une réunion rallonge la pause jusqu'à sa fin, puis toast + notification « Réunion finie.
  Reprendre ? » (rien ne repart seul). L'heure d'arrêt et l'agenda se combinent (la plus proche gagne).
  Sans effet en Flowtime et calé sur la vidéo. `lib/agendaTimer.ts` (pur) branché dans `start`/
  `nextSession`/`refitAgenda` du `timerStore` ; événements en mémoire (`store/agendaStore.ts`, relus au
  démarrage de session puis toutes les 15 min, derniers connus gardés hors ligne) ; route
  `app/api/calendar/import` (POST). ⚠️ L'URL est un secret : uniquement dans `prefsStore` (local,
  jamais synchronisée), retirée des sauvegardes exportées (`lib/backup.ts`), effacée au changement de compte.
- **Appareils connectés + lien de statut + lien de lancement** (2026-12-14, pour les widgets iPhone).
  **Ce que ça voit : les navigateurs où FocusFlow est OUVERT avec le compte, pas tout accès au compte**
  (une connexion qui n'ouvre pas l'app n'apparaît pas). Le vrai mécanisme de protection est
  « Déconnecter tous les autres appareils ». Table `user_devices` (un navigateur = un id
  `focusflow-device-id`, libellé « Safari sur iPhone » tiré du user agent, `lib/device.ts` pur et testé),
  **écrite seulement par RPC SECURITY DEFINER** (`touch_device`, `set_device_session`,
  `forget_this_device`, `forget_other_devices` ; lecture own-row ; heures posées par le serveur ; une ligne
  tenue par une autre session Supabase encore ouverte n'est jamais réécrite). `last_seen` : battement
  depuis un onglet visible, 2 min au plus par navigateur (horodatage partagé `focusflow-device-beat-at`,
  dans l'intervalle de `PresenceProvider`). `/session` (`startSessionPresence`) publie la session et son
  `session_heartbeat` toutes les 60 s ; à la sortie ou au `pagehide`, effacement en `fetch keepalive`
  (`rpcKeepalive`), sauf si un autre onglet `/session` du navigateur reste ouvert (BroadcastChannel
  `ff-session-tabs`). Session « en cours » (`isSessionLive`, partagé route/profil) : battement < 3 min, ou
  téléphone verrouillé : fin connue du cycle (+ 3 min) crue tant que le battement a < 15 min, Flowtime
  borné à 15 min. **Realtime ne diffuse que `device_events`** (« new » à la création d'une ligne,
  « session » quand une session démarre vraiment), jamais les battements ; toasts dédupliqués par
  (appareil, début de session), dans l'onglet visible seulement (`focusflow-device-alerts`).
  « Déconnecter tous les autres appareils » = `signOut({scope:"others"})` puis `forget_other_devices`,
  que le serveur refuse tant qu'une autre session du compte existe ; un appareil dont le jeton d'accès
  vaut encore (1 h au plus) peut réapparaître (nouvel événement « new »). Profil : `DevicesSettings`,
  `StatusLinkSettings` (« Widget iPhone » : créer, copier, régénérer, retirer, « Dernière lecture il y a … »).
  **Jeton de statut tiré par la base** (`create_status_feed()`, `gen_random_bytes(32)` en base64url ; le
  client ne peut que lire et supprimer sa ligne). Route **`/api/status/<jeton>`** (GET, client service role
  au niveau du module, jeton validé par regex avant toute requête, inconnu = 404 sans détail, 30 lectures/min
  par IP, `Cache-Control: private, max-age=60`, `?tz=` validé, défaut Europe/Paris, CORS ouvert sans
  credentials, `last_read_at` mis à jour au plus 1 fois/min, `work_sessions` limité aux 500 derniers jours) :
  JSON pur de `lib/statusFeed.ts`, jamais tâches/journal/projets. Le jeton est dans l'URL : il figure dans
  les journaux d'accès de Vercel et dans les réglages du widget (d'où « Régénérer »).
  **`/go?routine=<id>`** et **`/go?last=1`** (`components/GoLauncher.tsx`, hors AuthGate et sans splash) :
  **rien de destructif à l'ouverture** (un lien peut venir de n'importe où). S'il y a une session active,
  des tâches faites ou des post-its, « Lancer <nom> ? » et seul ce geste clôt la session ; `/go` n'appelle
  jamais `clearDone` ni l'effacement des post-its (`launchFromQuick(..., { keepBoard: true })`). Avant de lire
  une routine locale : synchro du compte finie (`getSyncedUserId`) et `focusflow-data-owner` = compte
  connecté, sinon message. Sans Supabase : les deux sections du profil l'expliquent en une ligne.
- Lecteur multi-sources : YouTube vidéos + playlists, Spotify, Twitch live/VOD
- Catalogue curated par mood + **bibliothèque perso** (vidéos & playlists custom, synchro Supabase)
- Tâches **Kanban** (statuts todo/in-progress/done, priorité, estimation & compteur de pomodoros)
- Post-its déplaçables pendant la session
- Profil (Google OAuth + nom/avatar custom), thèmes dark/light
- Notifications + sons de transition (Web Audio)

**Stats, historique & insights**
- Stats jour / semaine, streak, meilleur jour, totaux, **heatmap 17 semaines** (`statsStore`)
- Historique de lecture + **top lectures** (`playHistoryStore`)
- **Dashboard analytique** `/insights` : focus par heure/jour, évolution du Focus Score, précision
  d'estimation, comparaison semaine vs S-1, **export CSV/JSON** (`lib/export.ts`)
- **Récap hebdo « Wrapped »** `/wrapped` : minutes/sessions vs S-1, meilleur jour, heure de pointe,
  top lecture, badges, humeur ; **carte 1080×1350 en Canvas 2D natif** téléchargeable en PNG —
  `lib/wrapped.ts`, `components/WrappedShareCard.tsx`, bannière du lundi via `store/wrappedStore.ts`

**Focus & bien-être (méthode Pomodoro)**
- ~~Mixeur d'ambiances (bruits de fond)~~ **supprimé le 2026-07-09** à la demande de l'utilisateur
  (feature jugée inutile) : `lib/soundscapes.ts`, `store/soundscapeStore.ts`, `SoundscapeMixer.tsx`
  effacés ; champ `soundscape` retiré du type `Routine`. Ne pas la re-proposer.
- **Respiration guidée** box-breathing 4-4-4-4 pendant les pauses — `components/BreathingExercise.tsx`
- **Objectif quotidien** configurable (minutes **ou** pomodoros) + anneau + célébration —
  `store/goalStore.ts`, `components/GoalRing.tsx`
- **Distractions + Focus Score** (marquer les interruptions ; raccourci `D`, `Espace` = pause) —
  `store/distractionStore.ts`. Panneau d'aide « ? » + flash visuel dans la session.

**Gamification**
- **Succès / Badges** dérivés des stats — `lib/achievements.ts`, `store/achievementsStore.ts`
- **Gamification 2.0** : XP & niveaux, **jardin de focus** hebdo, **défis hebdomadaires** —
  `lib/progression.ts`, `components/ProgressionPanel.tsx` (onglet Activité)
- **Toasts** partagés (montés dans `app/layout.tsx`) — `components/Toast.tsx`

**Amis**
- Présence, classement, chat (cf. journaux du 2026-07-23/24) + **encouragements** : bouton
  « Encourager » (ami en focus, ou en tête de conversation), 1 par ami toutes les 10 min ; c'est
  un message au corps réservé (`CHEER_BODY`) dans `friend_messages` (aucune migration),
  affiché comme un événement (compte comme un non-lu, voulu) ; à la réception : événement
  `focusflow:cheer` (toast par `PresenceProvider`) → vague de
  lumière dans la rue de la session. En tête de conversation : la semaine de l'ami (minutes,
  sessions, série, niveau, succès ; agrégats déjà partagés). Limite connue : l'anti-spam de
  10 min est côté client seulement (un vrai contrôle demanderait une policy ou une RPC SQL).
- **Fenêtres allumées** (lot 8) : à la pause de session et en mode Spotify, chaque ami a SA fenêtre
  dans la rue de nuit (hash FNV-1a scène + id, `lib/rue/friendWindows.ts`) : en ligne = allumée,
  en focus = plus vive, hors ligne = éteinte ; de focus à pause, grésillement de 1,2 s à 2,5 Hz
  (rien sous mouvement réduit). Liste discrète `FriendWindowsList` (prénom + `activity`, jamais de
  chiffres ; survol d'une ligne = la fenêtre pulse), survol d'une fenêtre = libellé
  (`FriendWindowsLayer`). Scènes de jour et téléphone (photo fixe) : la liste seule. No-op sans amis.
  Depuis le lot 8b, à la PAUSE c'est « Ta rue » qui s'affiche (ci-dessous) ; le lot 8 reste en mode Spotify.
- **Ta rue** (lot 8b) : écran de pause dédié quand tu as des amis. Photo de façade de nuit (CC0,
  `public/rues-amis/facade/`, bloc compact de 28 fenêtres, 4 colonnes x 7 étages, dans `windows.json`), chaque ami EST une fenêtre
  (hash, `lib/rue/friendStreet.ts`, ta fenêtre « Toi » d'abord, tamisée) avec une plaque à son
  prénom ; en ligne = lumière chaude (tungstène, lampe ou néon froid, rideau/store/rien selon l'ami),
  en focus = plus vive + lueur d'écran, hors ligne = verre sombre. Allumage : fondu, ou néon qui
  s'amorce en 3 battements sous 3 Hz ; rien sous mouvement réduit. Tout en CSS (`.ff-win` dans
  `globals.css`), aucun travail par image côté JS. Attribution sur les 28 fenêtres, stable par id
  quel que soit l'écran (24 amis au plus + « Toi » ; au-delà, les allumés d'abord). **Cadrage** :
  la photo n'est pas en cover, `framePause` (`lib/rue/friendStreet.ts`) cadre le BLOC des fenêtres
  dans la place libre à côté du texte de la pause, mesuré dans la page (`[data-pause-text]`) :
  à droite du texte sur bureau et paysage, au-dessus sur téléphone (sous le bouton Post-it) ; la
  photo couvre l'écran quand c'est possible, sinon bords fondus. Tous les amis sont donc visibles
  (testé en 1440x900, 1280x720, 390x844, 844x390). Le voile de lecture est dessiné par
  `FriendStreet`, calé sur le texte ; la liste est repliée par défaut (les plaques suffisent).
  Garde-fou : une fenêtre qui sortirait de la zone est masquée et l'ami marqué « hors cadre ».
  Calques affichés après le chargement de la photo ; néons décalés (jamais deux battements
  ensemble) ; halo en pseudo-élément animé en opacité. Accessibilité : résumé complet en sr-only,
  fenêtres focusables (bulle au focus). Survol/toucher = bulle (portail), pas sur un bouton. Mode Spotify : inchangé (rue + fenêtres du lot 8), pour ne pas
  charger l'écran de session (réplique de la landing). Banc d'essai : `/lab/amis`.

**Organisation (onglets « Aujourd'hui » & « Organisation »)**
- **Tableau de bord « Aujourd'hui »** (command center) — `components/TodayDashboard.tsx`
- **Routines de session** : capturer durées + ambiance + média + tâches, relancer en 1 clic —
  `store/routineStore.ts`, `lib/routines.ts`, `components/RoutineSaveModal.tsx` + `RoutinesManager.tsx`
- **Projets & deadlines** : budget de pomodoros, rythme/jour calculé, suivi ; le **projet actif**
  s'incrémente à chaque pomodoro terminé — `store/projectStore.ts`, `components/ProjectsSection.tsx`
- **Planning hebdo (time-blocking)** : blocs de focus par jour, prévu vs réalisé —
  `store/planStore.ts` (synchro Supabase `plan_blocks`), `components/WeekPlanner.tsx`
- **Synchro calendrier auto (export-only)** : abonnement `webcal://…/api/calendar/<token>` →
  les blocs apparaissent sur iPhone/Google Calendar avec rappel −10 min (VALARM). Nécessite
  login + `SUPABASE_SERVICE_ROLE_KEY` (serveur) ; sinon repli **téléchargement `.ics`** —
  `lib/ics.ts`, `components/CalendarSync.tsx`, table `calendar_feeds`
- **Mode Deadline/Sprint** : objectif + date limite → le coach (IA ou local `lib/sprint.ts`)
  génère blocs jour-par-jour (préfixés 🏃, donc poussés au calendrier) + tâches Kanban + mood
  musical ; bouton **« Go »** (dashboard) qui applique média du mood + preset et lance `/session` ;
  recalcul si blocs manqués — `store/sprintStore.ts`, `components/SprintWizard.tsx`
- **Journal & humeur** : réflexion post-session (😞→😄 + réussites/blocages), corrélation humeur ↔ focus —
  `store/journalStore.ts`, `components/JournalReflection.tsx` (résumé) + `JournalTimeline.tsx`

**Coach de planification**
- Objectif texte → tâches Pomodoro estimées, ajoutées au Kanban — `components/CoachModal.tsx`
- **Local** par défaut (`lib/coach.ts`, heuristique, gratuit/hors-ligne) ; **IA** si une clé serveur est
  configurée (`app/api/coach/route.ts` : Groq puis Gemini, sinon repli local).

## Roadmap (idées non implémentées)

Voir **`docs/FUTURE_FEATURES.md`**. **Déjà livré** : dashboard analytique (`/insights`), gamification 2.0,
coach (local + IA via free tier), Flowtime, timer PiP, Wrapped hebdo, synchro calendrier ICS, mode Sprint.
**Restant** : Focus Rooms temps réel (Supabase Realtime), intégrations Notion/Todoist, bloqueur de
distractions (PWA + extension), marketplace d'ambiances.
**Refusées par l'utilisateur (2026-06-10)** : Mode Strict / détection auto de distraction, PWA offline,
Focus Rooms (à réessayer ?), Smart Focus IA, capture rapide d'idées.

## Préférences utilisateur

- App **gratuite** pour tout le monde, pas de monétisation dans un premier temps
- **Open source** (GitHub) — optionnel mais recommandé
- Fonctionne **sans compte** (localStorage) ; Supabase ajoute la sync multi-appareils sans être obligatoire
- Priorité produit : **timer + lecteur ensemble** dans la même vue plein écran

## Équipe d'agents (`.claude/agents/`)

Des sous-agents spécialisés sont définis pour faire évoluer l'app. À invoquer selon la tâche
(voir le `description` de chacun) ; **toujours faire relire une feature par `code-reviewer`** avant de la
considérer terminée.

| Agent | Rôle |
|-------|------|
| `product-lead` (opus) | Cadrage produit, découpage roadmap, build-vs-skip (connaît les features refusées) |
| `frontend-engineer` | UI React/Tailwind, composants, animations, a11y |
| `backend-engineer` | Routes `app/api/*`, Supabase via `lib/db.ts`, OAuth, coach/sprint IA, ICS, secrets serveur |
| `state-architect` | Stores Zustand (`persist`/`partialize`/`migrate`) + logique pure `lib/` |
| `qa-tester` | Validation empirique : typecheck/lint/build + scénarios manuels |
| `code-reviewer` | Relecture read-only (correction, hydratation, local-first, secrets, conventions) |

Flux type d'une feature : `product-lead` (spec) → `state-architect`/`backend-engineer`/`frontend-engineer`
(implémentation) → `qa-tester` (validation) → `code-reviewer` (GO/NO-GO).

## Conventions de code

- Composants **`"use client"`** + Zustand `persist` ; lire un store persisté côté UI via le pattern
  `mounted` (`useEffect` au montage) pour éviter les mismatchs d'hydratation (cf. `StatsSection.tsx`).
- Écritures DB optionnelles : appeler les helpers de `lib/db.ts` (no-op sans Supabase), jamais Supabase
  en direct depuis un composant.
- Icônes **SVG inline** (pas d'images), styles via tokens Tailwind + `cn()`.
- Dates locales : helper `localToday()` / `localDate()` (format `YYYY-MM-DD`).

### Langage visuel (refonte 2026-08-22)

- **Deux surfaces, un même monde : la rue de nuit.** La **landing** (`LandingPage.tsx`) est
  sombre et cinématique (rue WebGL fixe, blancs/noirs écrits en dur, angles droits) : elle
  n'utilise **jamais** les tokens `foreground`/`background`. Le **site connecté** vit sur les
  tokens et suit le thème ; en **sombre**, son fond est **la rue du jour** (`AmbientBackdrop` :
  photo fixe `still.webp` voilée à 90 %, jamais le moteur WebGL, désactivable dans le profil,
  `prefs.streetBackdrop`). Plus de blobs « aurora ». Voir « La landing » en fin de fichier.
- **Palette de nuit** (`globals.css`) : `--focus` = cyan (l'accent unique de l'app), `--neon` =
  magenta (néons de la landing), `--sodium` = ambre des réverbères (minuteur de session),
  `--night` = fond. Utilitaires `text-focus`/`bg-sodium`/`bg-night`/`text-neon`. Les deux
  dernières lumières sont réservées aux MOMENTS (minuteur, titre), jamais au décor d'interface.
- **Un seul accent dans l'app** : token `--focus` (utilitaires `text-focus` / `bg-focus` /
  `border-focus`), défini clair et sombre dans `globals.css`. Tout le reste s'exprime en niveaux de
  `foreground`. Restent légitimes car **sémantiques** : couleurs de marque (Spotify/Twitch), couleur
  choisie par l'utilisateur (projets, routines), pastilles d'humeur, rouge destructif.
- **Échelle de rayons** : panneaux/tuiles `rounded-2xl`, cartes média `rounded-xl`, contrôles
  `rounded-lg`/`rounded-xl`. Ne pas mélanger.
- **Micro-labels** : `font-mono text-[10px] uppercase tracking-[0.14em] text-foreground/35` (unifié
  partout). Les **chiffres** sont en `font-mono tabular-nums`.
- **Sous-navigations** = contrôle segmenté avec indicateur qui glisse (`motion` `layoutId`) :
  `SubTabs`, `MediaTab`, rail `AppNav`. Un `layoutId` par instance (cf. `useId()` dans `SubTabs`).
- **Mouvement motivé uniquement** : cascade d'entrée (hiérarchie), barres/jauges qui poussent (le
  chiffre devient forme), pression tactile au clic. Toujours dégradé via `useReducedMotion()` ou
  `motion-safe:`. Pas d'animation en boucle décorative dans l'app (la landing, elle, est
  volontairement très animée).
- **Un seul moteur d'animation PAR SURFACE.** Le **site connecté** est en `motion/react` :
  ne pas y introduire GSAP. La **landing** est en **GSAP + ScrollTrigger** et n'importe
  jamais `motion/react`. La règle « un seul moteur de scroll par page » est donc
  respectée des deux côtés ; c'est juste que ce n'est pas le même moteur.
- **Position du pointeur : MotionValue dans l'app, `gsap.quickTo` sur la landing. Jamais un
  `useState`** (sinon re-render de l'arbre à chaque pixel parcouru).
- **Densité du dashboard : basse (3/10)** — voir l'en-tête de `TodayDashboard.tsx`. Avant d'ajouter
  une tuile, se demander laquelle retirer.
- **Zéro em-dash (`—`) dans les textes visibles** (et toujours zéro emoji) : virgule, point, ou
  passage à la ligne.

## Structure des fichiers clés

```
focusflow/
├── app/
│   ├── layout.tsx              # Layout global (thème, SupabaseProvider, AuthGate, ToastHost)
│   ├── page.tsx                # Accueil : onglets Aujourd'hui/Catalogue/Biblio/Spotify/Twitch/Activité/Organisation
│   ├── settings/page.tsx       # Preset Pomodoro + Kanban + Coach + enregistrer routine
│   ├── session/page.tsx        # Session plein écran (lecteur + timer + tâches + respiration + distractions)
│   ├── summary/page.tsx        # Résumé + objectif + focus score + réflexion/journal + stats
│   ├── insights/page.tsx       # Statistiques détaillées + export CSV/JSON
│   ├── wrapped/page.tsx        # Récap hebdo « Wrapped » + carte PNG
│   ├── auth/*                  # Callbacks OAuth (Google, Spotify, Twitch) — Spotify gère access_denied
│   └── api/{twitch/token,coach,calendar/[token]}/route.ts   # secrets côté serveur uniquement
├── components/
│   ├── TodayDashboard.tsx · ProjectsSection.tsx · WeekPlanner.tsx · RoutinesManager.tsx · RoutineSaveModal.tsx
│   ├── SprintWizard.tsx · CalendarSync.tsx · PipTimer.tsx · WrappedShareCard.tsx
│   ├── JournalReflection.tsx · JournalTimeline.tsx · CoachModal.tsx · ProgressionPanel.tsx
│   ├── BreathingExercise.tsx · GoalRing.tsx · Toast.tsx · StatsSection.tsx
│   ├── StickyNote.tsx · TodoStatusDropdown.tsx · ProfilePanel.tsx · SpotifyPlayer.tsx · TwitchPlayer.tsx · …
├── store/                      # Zustand : timer, session, sessionSummary, stats, playHistory, notes,
│   │                           #   profile, theme, spotify, twitch, playlist, goal,
│   │                           #   achievements, distraction, prefs, routine, project, plan, journal,
│   │                           #   sprint, wrapped
├── lib/                        # utils, supabase, db, sounds, achievements, spotify, twitch,
│   │                           #   coach, routines, export, progression, sprint, ics, wrapped
└── data/
    └── videos.ts               # Catalogue curated + helpers (moods, extraction d'ID YouTube)
```

## Variables d'environnement

Voir `.env.local.example`. Toutes **optionnelles** (l'app marche en localStorage seul, coach local) :
`NEXT_PUBLIC_SUPABASE_URL/ANON_KEY` (sync), `SUPABASE_SERVICE_ROLE_KEY` (flux calendrier ICS, serveur
uniquement), `NEXT_PUBLIC_SPOTIFY_*`, `NEXT_PUBLIC_TWITCH_*` + `TWITCH_CLIENT_SECRET`,
`GROQ_API_KEY` (coach IA gratuit, recommandé) / `GEMINI_API_KEY` (+ `GROQ_MODEL` / `GEMINI_MODEL` optionnels).
L'agenda (lot 4) ne demande **aucune** variable ni clé.
Le **lien de statut** (`/api/status/<jeton>`) réutilise `SUPABASE_SERVICE_ROLE_KEY` (serveur) ; sans elle, 503.

## Journal de session — 2026-06-10 (récap des ajouts)

Grosse session d'extension. Tout est **gratuit / local-first** (Zustand + `persist`), build vert à chaque étape.

1. **5 features Pomodoro** : mixeur d'ambiances Web Audio, respiration guidée, objectif quotidien
   (minutes/pomodoros), succès/badges, distractions + Focus Score. Système de **toasts** partagé.
2. **Gamification 2.0** : XP & niveaux, jardin de focus, défis hebdo (`lib/progression.ts`, `ProgressionPanel`).
3. **Dashboard analytique** `/insights` + **export CSV/JSON** (`lib/export.ts`).
4. **Refonte UX session** : contrôles regroupés (cluster d'icônes + pills), badge/flash de distraction,
   panneau d'aide « ? », raccourcis `D` (distraction) et `Espace` (pause).
5. **Coach de planification** : local heuristique (`lib/coach.ts`), puis **route serveur multi-fournisseur**
   `app/api/coach` (Groq → Gemini → repli local). Clés serveur uniquement. Gemini free tier souvent
   limité/0 en UE → **Groq recommandé** (gratuit, sans CB). Schéma JSON Gemini en MAJUSCULES (`OBJECT`…).
6. **UX Spotify** : capture de `access_denied` au callback (mode développement) → message clair
   « demande à l'admin de t'ajouter dans le Dashboard » au lieu d'un retour silencieux.
7. **5 grosses features d'organisation** : Tableau de bord « Aujourd'hui », Routines de session,
   Projets & deadlines, Planning hebdo (time-blocking), Journal & humeur. Nouveaux onglets
   **Aujourd'hui** (défaut) et **Organisation**. « Démarrer une session » passe par le Catalogue
   pour laisser choisir le média.

Détail des grosses features à venir et de ce qui reste : `docs/FUTURE_FEATURES.md`.

## Journal de session — 2026-06-10 (2e vague : 5 grosses features validées Oui/Non)

Propositions soumises une par une à l'utilisateur ; refusées : Mode Strict, PWA offline, Focus
Rooms, Smart Focus, capture rapide. Validées et livrées (build + lint verts à chaque étape) :

1. **Flowtime** (4e preset) : chrono croissant, « Pause méritée » = temps ÷ 5 borné 2–25 min.
   `timerStore` : `flowSeconds` / `flowMinutesTotal` / `flowBreakTotal`, actions `finishFlow()`
   (banque les minutes + lance la pause) et `accumulateFlow()` (sortie mi-flow). Stats/XP/projets
   crédités des minutes réelles.
2. **Timer flottant PiP** (`PipTimer.tsx`) : Document Picture-in-Picture (Chrome/Edge), portal
   React dans la fenêtre PiP + copie des stylesheets ; bouton masqué si API absente.
3. **Wrapped hebdo** : `/wrapped` (semaine passée/en cours), agrégats dans `lib/wrapped.ts`,
   carte PNG 1080×1350 dessinée en Canvas 2D natif (zéro dépendance). Bannière du lundi sur le
   dashboard tant que non vue (`wrappedStore.lastSeenWeekStart`).
4. **Synchro calendrier (export-only, voulu minimal par l'utilisateur)** : `plan_blocks` +
   `calendar_feeds` (token secret) dans Supabase, route publique `app/api/calendar/[token]`
   (client **service role**, params Next 16 = `Promise`), ICS avec VALARM −10 min et
   X-PUBLISHED-TTL 30 min. UI `CalendarSync.tsx` (modal webcal:// + instructions iPhone/Google,
   repli téléchargement .ics sans compte). `planStore.addBlock` retourne désormais l'id.
5. **Mode Deadline/Sprint** : `app/api/coach` accepte `{type:"sprint"}` → JSON
   `{days[], tasks[], mood}` validé/borné ; repli local `lib/sprint.ts` (répartition uniforme +
   mood par mots-clés). `SprintWizard.tsx` (Organisation) : formulaire → aperçu → valider
   (blocs 🏃 dans le planning → calendrier, tâches au Kanban). Carte sprint sur le dashboard avec
   **bouton « Go »** : vidéo aléatoire du catalogue dans le mood du coach + preset deep/classic
   selon la durée du bloc → `/session` direct. Recalcul des blocs manqués ; `sessionStore.addTodo`
   retourne l'id.

## Journal de session — 2026-06-29 (fix playlist YouTube + équipe d'agents)

1. **Fix lecture des playlists / mixes YouTube** (`app/session/page.tsx`) : le constructeur passait
   `videoId` **et** `list` simultanément → le player jouait la vidéo seed puis l'autoplay « vidéos
   liées » (aléatoire, hors playlist). Pour les **vraies playlists** (`PL/OL/UU/FL/LL/RDCLAK`) : corrigé
   via **`player.loadPlaylist({ list, listType:"playlist" })` dans `onReady`** + `setLoop(true)`.
2. **Mixes radio `RD…` (Lot 1, grosse MAJ)** : ces radios sont **personnalisées et non embarquables**
   (l'API IFrame renvoie des recommandations génériques ≠ les morceaux). Solution : nouvelle route
   serveur **`app/api/youtube/mix`** qui fetch la page watch et parse `ytInitialData`
   (`playlistPanelVideoRenderer.videoId`) → liste ordonnée de videoIds (≈25), sans clé API ni login.
   Côté session, résolution à chaque démarrage (state local `mixIds`, non persisté = frais) puis lecture
   comme **file contrôlable** via `loadPlaylist(idsArray)` + `setLoop(true)`. Repli : vidéo de départ en
   boucle + toast si la résolution échoue. Helpers `isRadioMix()` / `fetchMixVideoIds()` dans
   `store/playlistStore.ts` ; note honnête dans `AddPlaylistModal` (`app/page.tsx`).
3. **Skip de titres** : boutons précédent/suivant dans le cluster de contrôles de session (mode
   playlist), branchés sur `nextVideo()` / `previousVideo()`. Interface `YTPlayer` étendue
   (`nextVideo`, `previousVideo`, `loadPlaylist` forme objet **ou** tableau, `setLoop`).
4. **Équipe d'agents** créée dans `.claude/agents/` : `product-lead`, `frontend-engineer`,
   `backend-engineer`, `state-architect`, `qa-tester`, `code-reviewer` (cf. section « Équipe d'agents »).
   `AGENTS.md` enrichi avec le guide d'ingénierie + pièges du lecteur YouTube.

> **Plan grosse MAJ « ergonomie »** : **tous les lots livrés** ✅ — Lot 1 playlists robustes ;
> Lot 1bis File FocusFlow ; Lot 2 navigation (sidebar + bottom-nav + ⌘K, 7→4 sections) ; Lot 3 Now
> Playing (badge titre/source) ; Lot 4 insights enrichis (XP/niveau + humeur↔focus) ; Lot 5 onboarding ;
> Lot 6 suggestions intelligentes.

## Journal de session — 2026-06-29 (suite : File FocusFlow + Lot 2 navigation)

- **Mixes radio `RD…` (suite)** : `loadPlaylist([ids])` ET le playerVar `playlist` jouent la 1ʳᵉ vidéo
  puis repartent en autoplay aléatoire. **Fix définitif** : file maison (`onStateChange` ENDED →
  `loadVideoById`). ⚠️ Les radios `RD…` restent **personnalisées au compte** → on ne récupère que la
  version *publique* du mix (titres ≠ ceux du compte). C'est une limite YouTube (aucune API n'expose
  le contenu d'une radio perso).
- **File FocusFlow** (réponse au besoin « mes titres exacts ») : `queueStore` + `QueuePanel`
  (ajout par URL, reorder, skip, boucle) ; lecture 100% contrôlée. Voir section Stack/YouTube.
- **Lot 2 — refonte navigation** : `navStore` (4 sections) + `AppNav` (sidebar desktop / bottom-nav
  mobile) + `CommandPalette` ⌘K (global). 7 onglets → 4 destinations ; « Écouter » regroupe les sources.
  `app/page.tsx` dérive `activeTab` de `navStore` (contenu inchangé). Header allégé (titre de section
  + bouton ⌘K + profil/thème). Build + tsc verts, lint au niveau baseline.
- **Lot 3 — Now Playing** : badge réactif (titre + source/position) en haut de la session pour les
  sources YouTube (file/mix/playlist/vidéo), via `currentTrackIndex` synchronisé avec la file maison.
  Spotify/Twitch conservent leur UI propre (refactor MediaController complet **non fait** volontairement
  pour ne pas régresser la lecture média tout juste stabilisée).
- **Lot 4 — Insights** (`app/insights/page.tsx`) : ajout du **bandeau XP/niveau** (`lib/progression`)
  et de la section **Humeur ↔ focus** (journal × minutes). Le reste (estimation, heures, jours,
  Focus Score, semaine) existait déjà.
- **Lot 5 — Onboarding** : `components/Onboarding.tsx` (overlay 3 étapes ambiance→rythme→lancer),
  flag `prefs.onboarded`, monté dans `app/page.tsx` (après l'AuthGate).
- **Lot 6 — Suggestions** : `lib/suggestions.ts` (`topRepeatedVideo`) → carte « Reprendre ta session
  habituelle » dans `TodayDashboard` (1 clic relance la vidéo la plus jouée).

## Journal de session — 2026-07-21 (volume · shuffle/loop · Découvrir · splash)

1. **Volume auto-hide** (`app/session/page.tsx`) : panneau **vertical sous le bouton** (dropdown),
   toujours monté (transition CSS opacity/translate propre), auto-masqué après 2,5 s sans
   interaction (`armVolumeHide`), `tabIndex=-1` quand caché.
2. **Playlists PL… résolues en file maison** : nouvelle route `app/api/youtube/playlist`
   (parse `playlistVideoRenderer` → `{videos:[{id,title}]}`, ~100 premiers titres) ; helpers de
   parsing partagés extraits dans **`lib/ytParse.ts`** (mix/route.ts refactoré, renvoie aussi les
   `titles`). En session : playlist résolue → `buildManualQueue` (comme mixes/file), **repli
   lecteur natif** si la résolution échoue. « Now Playing » affiche le **titre réel** de la piste
   (states `trackTitles`/`currentTrackId`/`queueTotal` — pas de refs au render, règle
   `react-hooks/refs`). Modal **« Voir les titres »** sur les cartes playlist
   (`components/PlaylistTracksModal.tsx`) avec ajout par titre à la File (pas de reorder par
   playlist : l'ordre custom passe par la File FocusFlow, décision assumée).
3. **Shuffle + boucle** : `store/playbackPrefsStore.ts` (`focusflow-playback`, loop true par défaut).
   Boutons dans le cluster session (file maison uniquement, gate `mounted`). Shuffle Fisher-Yates
   togglable en cours de lecture (piste courante en tête, dé-shuffle → ordre d'origine).
   **Loop off** : fin de file → append d'un **mix RD du dernier titre** (dédupliqué) + toast
   « titres similaires » ; garde anti-double-avancement sur les ENDED redondants (`fetchingMoreRef`).
4. **Onglet « Découvrir »** (5ᵉ source de Écouter, `navStore.mediaSource="discover"` + ⌘K) :
   `components/DiscoverPanel.tsx` — sections « Parce que tu as écouté X » (mix RD du top média) et
   « Autour de tes thèmes » (nouvelle route `app/api/youtube/search`, parse `videoRenderer`, filtre
   < 10 min). Mots-clés extraits localement des titres écoutés (`lib/recommendations.ts`,
   stopwords FR/EN), affinés par le **coach IA si clé** (`app/api/coach` étendu `{type:"music"}`
   → `{queries:[{label,query}]}`). Cartes : Lire (→ ajoute en custom + `/settings`) / + File /
   + Bibliothèque. Vidéos déjà connues exclues.
5. **Splash d'arrivée** (`components/SplashIntro.tsx`, monté dans `layout.tsx`) : wordmark
   « FocusFlow » dessiné en canvas → texture du shader **Water** de
   **`@paper-design/shaders-react`** (WebGL, Apache 2.0, gratuit) — effet goutte d'eau/caustiques,
   ~2,8 s puis fondu ; skip clic/touche ; joué à **chaque chargement complet** (pas en nav SPA) ;
   repli statique si `prefers-reduced-motion` ou WebGL2 absent.

Relecture `code-reviewer` passée (fix du double avancement + bouton boucle masqué en repli natif).

### Correctifs même jour (retours utilisateur)

- **⚠️ La page `/playlist` ne sert PLUS les vidéos** (ytInitialData quasi vide côté serveur,
  constaté empiriquement 2026-07). Route `app/api/youtube/playlist` réécrite en 2 temps :
  **flux RSS** `feeds/videos.xml?playlist_id=…` (≤15 titres, donne une seed fiable) puis
  **page watch `?v=<seed>&list=…`** → `playlistPanelVideoRenderer` (≤200 titres). Le client passe
  `startVideoId` comme seed si connu. Les mixes RD marchent toujours via la page watch
  (mon test « cassé » utilisait un live comme seed — cas particulier).
- **« + Playlist » (extras)** : `SavedPlaylist.extraVideos` — titres recommandés ajoutés par
  l'utilisateur à une playlist (une playlist YouTube n'étant pas modifiable, ils sont **joués à la
  suite** des titres résolus en session). Actions `addExtraVideo`/`removeExtraVideo`
  (sync via `upsertPlaylist`). **⚠️ SQL requis** : `alter table user_playlists add column if not
  exists extra_videos jsonb default '[]'::jsonb;` — sans la colonne, l'upsert échoue (log) et la
  sync des playlists ne passe plus, le local reste OK.
- **Modal « Voir les titres »** enrichi : titres résolus (+ File), extras (retirables), section
  **« Recommandations liées »** (mix RD semé sur le 1er titre) avec + Playlist / + File.
- **Splash interactif** : Paper Shaders **remplacé par un shader WebGL2 maison** (zéro dépendance,
  `@paper-design/shaders-react` désinstallé) — vagues ambiantes lentes, **clic = onde de choc**
  (anneau amorti, 8 max) puis fondu après 750 ms ; auto-fondu après 3,5 s ; touche = skip.
  **La déformation suit la souris** (lerp) et le **curseur système est masqué** (`cursor-none`) :
  c'est l'ondulation de l'eau qui matérialise la position du pointeur.
  Repli statique conservé (reduced-motion / pas de WebGL2).
- **« Voir les titres » déplacé** : le bouton était dans l'overlay « Démarrer » de la carte
  playlist (`aspect-video` étroite) → clipé, et le clic retombait sur la carte = lancement de
  session. Il est maintenant un **bouton d'angle dédié en haut à droite** (icône liste, toujours
  visible, à côté du badge « Playlist »).

## Journal de session — 2026-07-23 (système d'amis + fix contamination comptes)

**Système d'amis** (online-only, drawer latéral droit façon launcher Riot/Fortnite) :
- **Drawer global** `components/FriendsDrawer.tsx` (monté dans `layout.tsx`) : languette bord droit +
  panneau qui glisse, **ouvert par défaut sur desktop** (effet au montage, `matchMedia ≥768px`), fermé
  sur mobile ; **masqué sur `/session`** (« sauf pendant la vidéo ») et si `!supabase`. Store
  `store/friendsDrawerStore.ts` (ouvrable aussi via CreateMenu, ⌘K, lien `?add=<code>`).
- **Contenu** `components/FriendsPanel.tsx` : leaderboard hebdo (moi + amis, tri minutes/pomodoros/série),
  bloc « en focus maintenant » (temps réel), demandes reçues, ajout par code, mon code + « copier le lien ».
- **Données** : 3 tables Supabase (`public_profiles` identité+code, `friendships` graphe, `friend_stats`
  agrégats partagés + statut focus). RLS **lecture croisée amis** via fonctions `is_friend`/`has_link`
  (SECURITY DEFINER, anti-récursion). Confidentialité stricte : les amis ne voient QUE des agrégats +
  « en focus » ; jamais le contenu/tâches/journal/projets (restés own-row).
- **RPC SECURITY DEFINER** (anti-énumération/usurpation) : `ensure_public_profile`, `send_friend_request`
  (code = capability, requester forcé serveur), **`accept_friend_request`** (⚠️ pas d'UPDATE direct sur
  `friendships` — sinon on pouvait forger une amitié « accepted » sans consentement et lire les stats de
  la victime, faille trouvée en revue). `invite_code` masqué au niveau **colonne** (grant SELECT partiel).
- **Présence** : `friend_stats.in_focus`/`focus_heartbeat` posés au montage de `/session` + heartbeat 60 s
  + cleanup ; ami « en focus » si heartbeat < 2 min (`isActivelyFocusing`). **Realtime** `postgres_changes`
  sur `friend_stats` (respecte la RLS) → leaderboard + présence en direct. `lib/friends.ts` (accès no-op
  sans Supabase), `store/friendsStore.ts` (publie mes agrégats via subscribe stats/succès, débounce ;
  `initFriends`/`teardownFriends` au login/logout dans `SupabaseProvider`).
- ⚠️ **SQL requis** : ré-exécuter `supabase/schema.sql` (bloc friends inclus) **et** activer Realtime sur
  `friend_stats` (le script tente `alter publication supabase_realtime add table friend_stats`, sinon
  Database > Replication à la main). Clés client = anon key + RLS uniquement.

**Fix contamination multi-comptes (bug signalé : mêmes stats/playlists entre 2 comptes)** :
Cause = le `localStorage` (stores `focusflow-*`) est partagé par tous les comptes du navigateur et n'était
jamais purgé au changement de compte → le merge au login (`Math.max`/union par id) **conservait** les
données du compte précédent. Fix dans `SupabaseProvider.tsx::resetLocalDataIfAccountChanged` : au login,
si un **autre** propriétaire (`focusflow-data-owner`) détenait le local, on **vide TOUS les stores
synchronisés** (stats, projets, vidéos custom, todos, playlists YouTube + locales, planning + les petits
via `resetPersonalStores`) **avant** le merge distant, et on coupe les subs amis. **1ʳᵉ connexion (pas de
propriétaire) → pas de purge** (les données anonymes rejoignent le compte, local-first voulu).
`lib/stateSync.ts` : logique de propriétaire retirée (centralisée dans le provider), expose `resetPersonalStores()`.

## Journal de session — 2026-07-23 (responsivité mobile complète)

Passe complète de responsivité tactile (viewport 375-430 px). Le hub/pages secondaires étaient déjà
largement responsives (grilles `grid-cols-2 sm:…`, bottom-nav `AppNav`, bottom-sheets AddToMenu/CreateMenu) ;
le chantier a porté sur la **session** (le seul écran cassé) et les **fonctionnalités tactiles**.

1. **Infra** : `export const viewport` avec **`viewportFit: "cover"`** (`app/layout.tsx`) — active les
   `env(safe-area-inset-*)` déjà codés (iPhone à encoche). Toast clampé `max-w-[min(24rem,calc(100vw-2rem))]`.
2. **Session mobile** (`app/session/page.tsx`, uniquement layout, zéro logique) : le **timer sort de son
   centrage absolu** sous `md` (passe en flux à droite de la top bar) ; les **contrôles migrent en barre
   fixe en bas** de l'écran (`fixed bottom-0 md:static`, `overflow-x-auto` des icônes, `pb-[max(...,safe-area)]`) —
   Pause/Tâches toujours atteignables au pouce ; volume s'ouvre **vers le haut** sur mobile ; panneaux
   tâches/aide en pleine largeur + scroll ; post-it/bandeau Twitch remontés au-dessus de la barre ; overlay
   de pause scrollable + tailles réduites.
3. **Tactile** (le seul vrai code) : **`StickyNote`** migré souris → **Pointer Events** (`setPointerCapture`,
   `touch-action:none`) → déplaçable au doigt, + clamp au viewport au montage (récupère les post-its « perdus »).
   Toutes les suppressions **hover-only** (`opacity-0 group-hover`) passées en **`sm:opacity-0 sm:group-hover`**
   (visibles par défaut sur mobile) : WeekPlanner, JournalTimeline, TaskPlanner, TodoList, backlog, cartes
   vidéo/playlist, settings kanban ; bouton ▶ des LocalPlaylistCard idem. **Palette ⌘K** accessible sur mobile
   (bouton loupe du header en icône seule). **TodoStatusDropdown** clampé au bord droit.
4. **Modals** : `max-h-[85vh] overflow-y-auto` sur AddVideo/AddPlaylist/CalendarSync ; **ProfilePanel** pleine
   largeur + scroll sous `sm` ; **kanban** (`TodoList`, settings) et grille date/heure du **SprintWizard**
   empilés en 1 colonne sur mobile ; entête **WeekPlanner** en `flex-col sm:flex-row` ; CoachModal liste `flex-1 min-h-0`.
5. **Finitions** : titres `text-2xl sm:text-3xl` ; grilles Succès/All-time de `StatsSection` en `grid-cols-2/1 sm:grid-cols-3`.

Pattern tactile-safe retenu : `sm:opacity-0 sm:group-hover:opacity-100` + Pointer Events (jamais `draggable`
HTML5 ni events souris seuls). `md:` partout = desktop strictement inchangé. tsc/build verts.

## Catalogue vidéos (refonte 2026-07-06)

Catalogue recentré sur **2 formats uniquement** : « Study With Me » scéniques (vue sur un beau
paysage) et **lofi/ambient sur paysages**, avec **dominante Asie** (préférence utilisateur forte) +
quelques touches Europe. ~55 vidéos dans `data/videos.ts`, **tous les IDs vérifiés via oEmbed**.
Piliers : Abao in Tokyo (16 SWM), study with japan (Osaka), Hatsu (Tokyo), Sean Study
(Shanghai/Canton/Londres), Abao Vision (drives lofi Kyoto/Fuji/Tokyo), + Corée (Jeju), Taïwan,
Hong Kong, Vietnam (Ha Long), Thaïlande, Singapour, Bali, Népal, Guilin. Quelques walks seulement
(Rambalac Gion/Atami, HK night walk). Moods réellement utilisés : `lofi` / `ambience` / `nature`
(les chips du catalogue sont dérivées des moods présents via `catalogueMoods` dans `app/page.tsx` ;
`jazz`/`synthwave`/`classical` restent dans le type pour les vidéos custom). `lib/sprint.ts` et
`Onboarding.tsx` ne pointent plus que vers des moods présents.
**Supprimés** : cafés/cheminées/cozy, jazz lounges, city pop/synthwave, NYC/Dubaï, sons purs (vagues).

## Journal de session — 2026-07-22 (refonte UX musique, lots 6-8 : AddToMenu, Découvrir, playlists locales)

Suite du plan « Refonte UX musique » (lots 6/6bis/7/8, fondations `localPlaylistStore`/`lib/playback.ts`
déjà livrées) :

1. **`components/AddToMenu.tsx`** (nouveau) : menu « ＋ » réutilisable partout dans le volet musique
   (Découvrir, recherche, titres de playlist) — Lire (optionnel) · File d'attente · Ma bibliothèque ·
   Ajouter à une playlist locale (avec coches « déjà ajouté ») · Nouvelle playlist… (nom inline, créer
   + ajouter en un geste). Popover desktop / bottom-sheet mobile, toasts systématiques. Lit lui-même
   `queueStore`/`sessionStore`/`localPlaylistStore` pour ses états.
2. **Découvrir refondu** (`DiscoverPanel.tsx`) : cartes avec actions **toujours visibles** (miniature
   cliquable + `[▶ Lire] [AddToMenu]` sous le titre, plus d'overlay hover-only) ; **recherche intégrée**
   en tête (`fetchSearchVideos`, debounce 400 ms) qui bascule le panneau en mode résultats ; état vide
   (aucun historique + pas de recherche) avec **chips de thèmes cliquables** (Lofi, Anime OST, Piano,
   Game OST, Study with me) qui remplissent la recherche.
3. **`PlaylistTracksModal.tsx`** : les 3 catégories de lignes (titres résolus, extras, recommandations
   liées) utilisent désormais `AddToMenu` ; les recos gardent l'entrée contextuelle « Cette playlist »
   (extras via `addExtraVideo`). `TrackRow` exporté.
4. **`QueuePanel.tsx`** : renommé « Ma file de lecture » → **« File d'attente »** (sous-texte : « Lue en
   session — remplacée quand tu lances une playlist. ») + bouton **« Sauvegarder en playlist »**
   (prompt inline → `createPlaylist` + `addTrack` par titre + toast).
5. **`components/LocalPlaylistModal.tsx`** (nouveau, clone structurel de `PlaylistTracksModal`) : nom
   éditable inline (crayon), bouton **▶ Lire** (`playLocalPlaylist`), titres avec ↑/↓/retirer, état vide
   pédagogique. Section « Recommandations pour cette playlist » ajoutée au lot 9 (cf. entrée suivante).
6. **Bibliothèque restructurée** (`app/page.tsx`) : ordre des onglets Écouter =
   **Catalogue | Découvrir | Ma bibliothèque | Spotify | Twitch** ; badge bibliothèque =
   `customVideos + playlists + localPlaylists`. 4 blocs toujours visibles : **File d'attente** ·
   **Mes playlists** (grille, carte « ＋ Nouvelle playlist » en tête + `LocalPlaylistCard` — mosaïque
   4 miniatures, ▶ au survol, menu ⋯ renommer/supprimer inline) · **Playlists YouTube** (renommée,
   ex-« Playlists ») · **Vidéos**. Chaque section a son propre bouton « Ajouter » et son propre état
   vide (fini le grand écran bloquant « bibliothèque vide »). `NewLocalPlaylistModal` (mini-modal nom
   seul) + `LocalPlaylistModal` montés en bas de page (`openLocalPlaylistId`).
7. **CommandPalette** : entrée « Créer une playlist » (ouvre Ma bibliothèque, où la carte de création
   est visible).

`npx tsc --noEmit` et `npm run build` verts.

## Journal de session — 2026-07-22 (suite : lots 1-5 & 9 — modals, splash, SYNC, IA globale, coach 2.0)

1. **Fix modals** : `.anim-section-in` passé de `both` à `backwards` (globals.css) — un fill-mode `both`
   conservait un `transform` permanent sur le wrapper de section → les overlays `fixed` descendants
   (SprintWizard, CalendarSync) s'ancraient sur la colonne centrale (fond « bizarre » avec bande claire).
   Les deux modals passent aussi par **`createPortal(document.body)`** + scrim `bg-black/70` harmonisé.
   ⚠️ Règle : tout nouveau modal DANS une section de `app/page.tsx` doit être portalé ou hoisté.
2. **Splash — vague de révélation** (`SplashIntro.tsx`) : canvas WebGL2 en `alpha:true`, phases
   `show → revealing → fading → done`. Clic = onde de choc puis (450 ms après) **révélation circulaire
   depuis le clic** (uniform `u_reveal`/`u_revealCenter`, bord ondulant par modulation angulaire,
   alpha prémultiplié → le site apparaît DANS le cercle), puis fondu court du résidu. Touche/idle 3,5 s
   = révélation depuis le centre. Replis conservés.
3. **SYNC MULTI-APPAREILS (gros morceau)** — cause racine des stats absentes sur un autre PC :
   `recordSession` n'appelait JAMAIS `upsertWorkSession` (table vide → merge login no-op). Corrigé.
   - `projectStore` synchronisé (nouvelle table `projects`, upsert dans add/update/logPomodoro).
   - **`lib/stateSync.ts`** : table KV **`user_state`** (jsonb par clé) pour routines / journal / goal /
     play_history / distractions / achievements / sprint. Merge par type au login (union par id pour les
     listes, max par date pour les compteurs, remote-wins pour les objets), puis `store.subscribe` →
     push debouncé 2 s. Flag `applying` anti-boucle. `notesStore`/`prefsStore` volontairement locaux.
   - **`supabase/schema.sql` réécrit COMPLET et idempotent** : corrige l'existant (table `profiles`
     absente !, colonnes `todos` manquantes → upserts qui échouaient en silence, `extra_videos`) +
     nouvelles tables `projects`, `user_state`, `local_playlists`, RLS partout. À ré-exécuter tel quel.
4. **Refonte IA globale** : `navStore` étendu (`orgTab`, `activityTab`, `pendingCreate`/`requestCreate`/
   `consumeCreate`) ; **`SubTabs`** générique ; **Organisation en sous-onglets** (Projets | Planning |
   Sprint | Routines | Journal — fini le scroll fourre-tout) ; **Activité = hub** (Aperçu | Statistiques |
   Wrapped — contenus extraits en `InsightsContent`/`WrappedContent`, routes /insights et /wrapped
   conservées en wrappers) ; **bouton global « ＋ Créer »** dans le header (`CreateMenu.tsx` : Session /
   Projet / Sprint / Bloc planning / Tâche / Routine — ouvre directement le bon formulaire via
   `pendingCreate`) ; CommandPalette enrichie (sous-onglets + créations).
5. **Playlists locales** : `store/localPlaylistStore.ts` (+ table `local_playlists`, merge updatedAt par
   id dans SupabaseProvider), lecture via `lib/playback.ts::playLocalPlaylist` (charge la File d'attente
   + `selectQueue()` — zéro changement dans `/session`).
6. **Coach musical 2.0** (`/api/coach` type "music") : prompt d'**interprétation** (univers anime/jeu/
   film, genres, artistes — généraliser, pas répéter), sortie `{label, query, reason?}` (max 5, reason
   ≤ 90 car. affichée + badge « ✦ IA » dans Découvrir), entrée enrichie `{titles, channels?, moods?,
   scope?: "playlist", playlistName?}`. `lib/recommendations.ts` : `fetchAiQueries(input, {force})` avec
   **cache sessionStorage 30 min** (quota), `buildLocalQueries` enrichi (dictionnaire d'univers regex +
   tokens des chaînes). **Recos par playlist** (PlaylistTracksModal + LocalPlaylistModal) : coach scope
   playlist → 2 recherches fusionnées, repli mix RD du 1er titre.
7. **Correctifs recherche/recos (retour utilisateur)** : la route `/api/youtube/search` accepte un
   param `min` (durée minimale en s, défaut 600) — la **recherche directe de Découvrir passe `min=0`**
   pour trouver des morceaux de 3-4 min (le filtre 10 min ne vaut que pour les recos). Les **ancres du
   repli local** de `buildLocalQueries` sont désormais **neutres** (« music mix », « playlist »…) au
   lieu de coller « lofi » à tous les thèmes — le lofi n'apparaît que via le dictionnaire d'univers ou
   le repli sans historique.

## Journal de session — 2026-07-24 (amis : présence « en ligne », rich presence, chat, cloche LoL)

Extension du système d'amis (toujours **online-only / anon key + RLS**, aucun secret client) :

1. **Présence « en ligne » globale** (distincte de « en focus ») : `components/PresenceProvider.tsx`
   (monté dans `layout.tsx`) publie un heartbeat `online`/`online_heartbeat` toutes les **45 s** tant
   que l'app est ouverte (n'importe quelle page) + `online:false` au `pagehide`/démontage. Un ami est
   « en ligne » si `online && heartbeat < 90 s` (`isOnline()` dans `lib/friends.ts`, focus ⇒ en ligne).
2. **Rich presence (ce qu'il fait / écoute)** : nouveau champ `friend_stats.activity` (texte **en clair,
   éphémère** — jamais persisté, jamais de contenu privé). Publié par `/session` :
   `« En focus · <titre écouté> »` / `« En pause »` / `« Flowtime · … »` / `« … · Spotify/Twitch »`,
   **effacé à la sortie** (`activity:null` dans le cleanup de présence). Affiché sous le nom de l'ami.
3. **Chat direct entre amis** : table `friend_messages` (RLS : lisible par les 2 interlocuteurs
   seulement ; **INSERT gated par `is_friend`** → on ne peut écrire qu'à un ami ; UPDATE `read_at` par le
   destinataire), **Realtime** dessus. `lib/friends.ts` (`fetchConversation`/`sendMessage`/
   `markConversationRead`/`fetchUnreadCounts`/`subscribeMessages`), `store/chatStore.ts` (1 conversation
   ouverte, `unread` par ami, `initChat`/`teardownChat` branchés dans `initFriends`/`teardownFriends`).
   UI `components/FriendChat.tsx` : fenêtre qui glisse par-dessus le panneau (bulles moi/lui, statut live,
   envoi Enter). Badge non-lus (bleu ciel) sur chaque ami + sur la languette.
4. **Cloche de demandes façon League of Legends** : `components/FriendRequests.tsx` (cloche + pastille
   rouge dans l'en-tête du drawer → popover Accepter/Refuser). L'ancien bloc inline « Demandes reçues »
   du panneau est **retiré** (tout passe par la cloche).
5. **Liste d'amis refondue (launcher)** : `FriendsPanel` groupe les amis **En focus → En ligne → Hors
   ligne**, chaque rangée **cliquable → ouvre le chat**, affiche l'activité en clair + le badge non-lus.
   En-tête du drawer : « N en ligne » + cloche.

> ⚠️ **SQL requis** : ré-exécuter `supabase/schema.sql` (ajoute les colonnes `online/online_heartbeat/
> activity` à `friend_stats` — `add column if not exists` — et la table `friend_messages` + RLS) **et**
> activer **Realtime sur `friend_messages`** (le script tente `alter publication supabase_realtime add
> table friend_messages`, sinon Database > Replication à la main).

### Correctifs même jour (retours utilisateur — UI amis)

- **ProfilePanel → modale CENTRÉE** (`createPortal(document.body)`, `z-[120]`) : avant, ouvert en
  dropdown `z-50` il passait **derrière** le tiroir Amis (`z-[60]`) et n'était plus cliquable. Désormais
  scrim + carte centrée au-dessus de tout (sauf ⌘K `z-[200]`).
- **Tiroir Amis moins « carré »** (`FriendsDrawer.tsx`) : **carte flottante arrondie** (`top-2 right-2
  bottom-2 rounded-2xl`, marges) au lieu d'un rectangle plein bord-à-bord ; **la croix de fermeture est
  remplacée par un chevron** (« ranger sur le côté ») ; header allégé (divider discret). Push du contenu
  ajusté `md:pr-[320px]` (`FriendsLayoutShell`).
- **Fix bulles de chat toutes noires au 1er rendu** (`FriendChat.tsx`) : l'alignement dépendait de
  `getCurrentUserId()` **capté une fois** au montage → `null` si l'auth n'était pas encore résolue, donc
  tous les messages tombaient dans la branche « lui » (bulle sombre) jusqu'à un remount. Corrigé sans
  `meId` : en 1-à-1, un message est « à moi » ssi `senderId !== openFriendId`.

### Refonte moteur de recommandations (retour utilisateur — 2026-07-24)

Les recos par **mots-clés** (`fetchSearchVideos` + coach IA `type:"music"`) renvoyaient surtout des
**compilations d'1 h** (YouTube les classe en tête), et tout filtre de durée (plancher OU plafond)
« n'avait plus de sens ». Pivot vers des recos **par mix radio YouTube** (`RD<videoId>`), qui suivent
le **style/artiste** du morceau et renvoient des titres de **durée naturelle**, SANS aucun filtre :
- `lib/recommendations.ts::fetchRadioRecommendations(seedIds, exclude, limit)` — fusionne en round-robin
  les mix RD de plusieurs seeds (dédoublonne). Importe `fetchMixVideos` (pas de cycle : playlistStore
  n'importe pas recommendations).
- **Découvrir** (`DiscoverPanel`) : une section « Parce que tu as écouté X » **par top titre YouTube
  écouté** (`getTopPlays`, jusqu'à 4, seeds dédoublonnés entre sections). Plus de section « thèmes ».
- **Recos par playlist** (`PlaylistTracksModal`, `LocalPlaylistModal`) : mix RD **semé sur les vidéos
  de la playlist** (round-robin sur les 3 premières).
- La **barre de recherche libre** de Découvrir reste sur `fetchSearchVideos(q, 0)` (toutes durées).
- `fetchAiQueries`/`buildLocalQueries` conservés (dormants) ; param `max` de `/api/youtube/search`
  retiré (revert du plafond). Ex. attendu : un titre Daft Punk → d'autres Daft Punk / même style ;
  une chanson de 2 min → des chansons ; un mix lofi d'1 h → du lofi.

## Journal de session — 2026-07-28 (splash au clic · landing page · zéro emoji)

Retours utilisateur « UX moins générée par IA » :

1. **Splash sans auto-révélation** (`SplashIntro.tsx`) : suppression du timer `IDLE_MS` — le site ne se
   découvre plus tout seul après quelques secondes, il faut **cliquer** (onde de choc + vague de
   révélation). Touche/clic aussi pour le repli statique (pas de WebGL). Plus aucun déclenchement auto.
2. **Landing page complète** (`components/LandingPage.tsx`, montée par `AuthGate` à la place de l'ancien
   `LoginScreen`) : header collant, hero (mockup de session animé), 6 cartes de fonctionnalités, « en 3
   étapes », CTA + footer, connexion Google intégrée. Thème sombre fixe. **Section stack technique
   retirée** à la demande, ton marketing allégé (pas de dégradé arc-en-ciel, pas d'« eyebrows »).
3. **ZÉRO emoji dans tout le projet** (règle produit) :
   - `Toast` n'affiche plus d'emoji (champ `emoji` retiré du type → petit repère d'accent coloré) ;
     tous les `emoji:` des appels `toast()` supprimés.
   - **Data sets dé-emojifiés** : humeurs `MOODS` → `{value,label,color}` (pastille colorée au lieu des
     visages) ; `Achievement` → champ `emoji` retiré (icône SVG trophée) ; défis `Challenge` → `emoji`
     retiré ; jardin de focus → point vert qui grossit (plus de 🌱🌷🌳) ; **routines** → champ `emoji`
     remplacé par `color` (sélecteur de pastilles ; fallback couleur pour les anciennes routines) ;
     onboarding moods sans emoji ; Wrapped (carte Canvas + page) en texte/labels.
   - Tous les emoji décoratifs des titres/labels/boutons retirés (👋🎉🔥💡🍅✦✨🏃⚠️☕⬇⬆…), remplacés
     par du texte ou des **SVG inline** (HelpRow de session, PiP, dashboard…). Préfixes fonctionnels
     `🏃`/`🍅` retirés des labels sprint (`lib/sprint.ts`) et du SUMMARY ICS (`lib/ics.ts`) — vérifié
     qu'aucune logique ne dépendait d'un préfixe emoji.
   - **Conservés** : `✓`/`✗` (coches monochromes fonctionnelles), pas des emoji.
   > Convention : **ne plus introduire d'emoji** dans l'UI. Icônes = SVG inline, statuts = couleur/texte.

`npx tsc --noEmit` et `npm run build` verts (erreurs lint pré-existantes inchangées : summary.tsx:94,
StatsSection.tsx:53, insights.tsx:102).


## Journal de session — 2026-08-22 (refonte UI du site connecté)

Refonte de l.interface du SITE CONNECTÉ. (La partie landing de cette session a été
entièrement remplacée depuis : voir la section « La landing » en fin de fichier.)

2. **Accent unique du site connecté** : token `--focus` (`globals.css`, clair + sombre) exposé en
   `--color-focus`. Migrés dessus : `GoalRing`, heatmap + barres 7 jours + succès de `StatsSection`,
   XP/jardin/défis de `ProgressionPanel`, dashboard. Fin de l'arc-en-ciel emerald/violet/sky/orange
   pour le décoratif ; les couleurs **sémantiques** (marques, projets, humeurs) sont conservées.
3. **Dashboard `TodayDashboard` réécrit** en bento asymétrique (grille 12 colonnes) :
   objectif (5 col) + **semaine en barres** (7 col, `getLast7Days`, aujourd'hui en accent) avec
   3 métriques nues sous filet ; carte « Reprendre » avec la **vraie miniature YouTube** ; sprint ;
   **rail horaire du jour** (blocs placés de 6h à 24h + curseur « maintenant ») ; prochaine tâche ;
   projet actif ; routines en pastilles ; récap + réflexion. Entrée en cascade et pression tactile
   via `motion/react` (`useReducedMotion` partout). Ajout d'un **squelette d'hydratation**
   (`DashboardSkeleton`) au lieu du `return null`.
4. **Navigation** : `AppNav` et `SubTabs`/`MediaTab` passent en contrôles segmentés avec indicateur
   qui glisse (`layoutId`) ; filet d'accent sur le rail desktop. Filtres de mood du catalogue en
   pastilles bordées. En-tête de section en micro-label mono.
5. **Micro-labels unifiés** : les 53 occurrences de `uppercase tracking-widest` du projet passent en
   `font-mono uppercase tracking-[0.14em]`.
6. **Passe « densité 3 » sur le dashboard** (retour utilisateur : « tout est très paqué ») : gaps
   `gap-8/10`, tuiles `rounded-3xl p-7/8`, anneau d'objectif à 132 px, barres de semaine à 144 px,
   chiffres à 28 px, **2 métriques au lieu de 3** (l'heure de pointe redescend en ligne de contexte),
   rail horaire plus haut, et `<main>` de `app/page.tsx` en `py-8 sm:py-12`.

`npx tsc --noEmit` et `npm run build` verts ; `npm run lint` au niveau baseline (4 erreurs
pré-existantes : summary, StatsSection, insights, TodoStatusDropdown).
**Vérification navigateur non faite** (extension Chrome indisponible dans cette session) : le rendu
visuel reste à valider à l'œil.



## Journal de session — 2026-11-23 (rue de nuit partout, lecture unifiée, landing, amis)

Session autonome (l'utilisateur dormait, toutes les décisions prises seul).
1. **Lab « rue de nuit »** (2.5D / projection caméra) : 11 rues (7 photos libres + 4 photos
   personnelles de l'utilisateur, traitées en pleine résolution avec un traitement « dessin »
   doux : `scripts/rue/dessin.py`, `scene.json "dessin"`), profondeur lissée par plan (visages
   non déformés), zones `flatten` pour les passants flous.
2. **Partie fonctionnelle récupérée** de la refonte annulée (PR #2, revertée pour son design) :
   `lib/playback/*`, session unifiée, « À venir », suggestions Spotify, tests. La ville 3D de
   l'époque est remplacée par `RueScene` (pause et mode Spotify).
3. **Landing réécrite** autour de la rue fixe (voir « La landing »).
4. **App connectée** : rue du jour en fond (sombre), surfaces de nuit (cartes translucides sans
   flou, pas de glassmorphism), palette cyan / magenta / sodium.
5. **Amis** : encouragements + semaine de l'ami dans la conversation.
6. Correctifs : durées non réglables hors « Personnalisé » (même au clavier), `aria-label` de la
   nav et `role="tab"` des sources, zéro tiret cadratin visible (titres du catalogue compris),
   `unsafe-eval` autorisé en dev seulement.
`tsc` 0 erreur ; lint au niveau baseline (4 erreurs pré-existantes : summary, StatsSection,
TodoStatusDropdown, callback Twitch) ; build vert ; vitest 33/33 ; e2e 13/13 sur build de prod.

## Journal de session — 2026-11-23 (suite : 23 nouvelles scènes)

- Demande : une vingtaine de photos en plus, points de vue et belles vues (rues, ruelles, paysages),
  **jamais un plan centré sur une personne ni un bâtiment en gros plan sans vue**.
- Source : Wikimedia Commons (licences CC0, CC BY, CC BY-SA ; les dérivés des photos CC BY-SA sont
  sous la même licence, noté dans `docs/redesign/ASSETS.md`). L'API `api.php` est limitée depuis le
  conteneur : passer par `w/rest.php/v1/search/page` + `w/rest.php/v1/file/…`, télécharger via
  `Special:FilePath/<nom>?width=…` (si 429, réessayer plus tard ou en 1920). Openverse est bloqué.
- Traitement : `scripts/rue/` habituel, sources ramenées à 2880 px puis sorties à 2400 px (3 à 6 Mo
  par scène), effet `dessin` sur les photos de jour, étalonnage néon bas (0,12) sur les nouvelles
  scènes de nuit (à 0,5 les lumières chaudes viraient au vert). `still.webp` = image rendue par le
  moteur (lab `?record`).
- Retour utilisateur : pas de rails (rue du train, Chicago retirées), des **rizières en terrasses**
  (Sapa, Tegallalang, Batad, Banaue) et des **ruelles plus belles** (Hoi An, Kanazawa, Ninenzaka).
- Toutes les scènes sont dans la boucle vidéo de la landing (ordre alterné nuit/jour, `RUE_LOOP_ORDER`)
  et dans l'app (rue du jour en fond, pause de session, mode Spotify), et sur `/lab/rue`.

## Journal de session — 2026-11-24 (lot 6 : Radio FocusFlow)

- **Radio commune** : onglet **Radio** en tête de Écouter (`navStore.mediaSource="radio"`, défaut
  inchangé = catalogue), `components/RadioPanel.tsx` (en direct + progression, programme des 4
  suivants avec heure, « Rejoindre et lancer un focus » = `lib/radioSession.ts::joinRadio`, preset
  courant). Pas d'« Écouter seulement » : l'app n'a pas de lecture sans minuteur.
- **Programme** : `lib/radio.ts` (pur) + `lib/radioProgram.ts` (catalogue intégré SEUL, jamais les
  vidéos perso ; resynchro `radioTarget`). **Durées** : `Video.durationSec` optionnel, vide (YouTube
  injoignable depuis le conteneur, rien d'inventé) → extraits de 30 min depuis 0 ; une vidéo qui
  finit plus tôt (ENDED) passe à la suivante, jouée depuis son début, retour au direct ensuite.
- **Session** : `sessionStore.playRadio` (exclusif, `selectRadio()`), source YouTube `{type:"radio"}`
  dans `YouTubeAdapter` : `loadVideoById({videoId,startSeconds})` à `onReady`, minuteur à `endsAt`
  → recalcul (pas un « suivant »), reprise = recalage sur le direct, erreurs 100/101/150 → ID mort
  pour la session (`sessionDeadIds`), `caps.skip=false`, « À venir » = programme. Activité amis :
  « En focus · Radio FocusFlow · <titre> » ; l'onglet compte les amis en ligne dont l'activité
  contient la radio (hors « En pause »), rien sans Supabase.
- Après relecture : « N amis écoutent » exige un heartbeat de focus frais (`isListeningToRadio`,
  l'activité seule reste après une fermeture brutale ; `activity:null` aussi au `pagehide`) ;
  minuteur arrêté = `cueVideoById` (jamais de son) ; erreur d'une vidéo déjà quittée ignorée
  (`getVideoData`) ; `/settings` affiche « Radio FocusFlow · Programme commun » ; routines : média
  `{kind:"radio"}` ; ⌘K « Radio FocusFlow » et « Rejoindre la radio ».
- Tests : `lib/radioProgram.test.ts`, `lib/playback/youtubeRadio.test.ts`, `store/sessionRadio.test.ts`,
  `e2e/radio.spec.ts` (page.clock ; deux contextes = même vidéo, même seconde).

## Journal de session — 2026-11-24 (lot 8 : les fenêtres allumées)

- Version de l'utilisateur : TOUS les amis ont une fenêtre (allumée / vive / éteinte) + une liste
  avec ce qu'ils écoutent. `lib/rue/friendWindows.ts` (pur, testé), `RueRenderer` (`windows()`,
  `setFriendWindows`, `highlightWindow`, `locateFriendWindows`), shader (`uFriendWin[16]`,
  `uFriendHi`), `components/FriendWindowsLayer.tsx` (dans `RueScene` avec `friends`),
  `components/FriendWindowsList.tsx`, `store/friendWindowsStore.ts`.
- Pas de liste des fenêtres dans `scene.json` : dérivée de `ids.webp` (lecture 1/4 sans lissage,
  différée par `requestIdleCallback`) ; préférence aux fenêtres assez grandes et centrales (bords
  rognés selon le cadrage). Les fenêtres mal détectées par `04_masks.py` (panneaux, écrans) peuvent
  être choisies.
- Perf : uniforms renvoyés seulement quand la clé « id:état » change ; survol regroupé par image.

## Journal de session — 2026-11-24 (lot 8b : « Ta rue »)

- Retour utilisateur : l'effet du lot 8 était trop discret, il voulait « une vraie rue avec des
  bâtiments et des fenêtres qui s'éteignent et s'allument ». Écran de pause dédié, photo-réaliste.
- Photo : Commons, « Window Front at Night 374889 » (Matthew Henry, CC0), recadrée en 2400 x 1500.
  Pas trouvé de façade asiatique aussi lisible (Tokyo Apartment Block, CC BY, écartée : fenêtres
  dépolies toutes blanches) ; l'API `api.php` de Commons reste bloquée, les catégories se lisent en
  HTML (`/wiki/Category:...`), la recherche REST limite vite (429).
- Fenêtres : grille mesurée à la main sur la photo (colonnes lues à la règle, rangées ajustées par
  colonne), 39 retenues, vérifiées en superposition ; testées (`lib/rue/friendStreet.test.ts`).
- Relecture : attribution stable par id (plus de dépendance à l'écran), accessibilité (résumé
  sr-only, fenêtres focusables), néons décalés, calques après chargement. Puis « amis masqués »
  tranché : bloc compact de 28 fenêtres (2e annotation) + cadrage du bloc dans la place libre
  (piste « a » + « c ») ; la pause de `app/session/page.tsx` ne gagne que `data-pause-text` et la
  liste repliée, le voile passe dans `PauseStreet`/`FriendStreet`.
- `components/PauseStreet.tsx` (Ta rue si amis, sinon `RueScene`), `components/FriendStreet.tsx`,
  `components/lab/FriendStreetLab.tsx` (`/lab/amis`), `components/lab/fakeFriends.ts` (partagé avec
  `/lab/rue`), e2e `e2e/lab-amis.spec.ts` (ignoré si le build n'a pas `NEXT_PUBLIC_LAB=1`).

## La landing

> Section unique et à jour : décrit `components/LandingPage.tsx` tel qu'il est (2026-11-23).

### L'idée : « Une rue de plus »

Derrière toute la page, une **boucle vidéo continue des 34 scènes** (`components/RueLoop.tsx`,
`public/rue/loop/rue-{1080,720}.{webm,mp4}`, chargée après l'affichage et au repos du navigateur, jamais en économie de données ni en 2g/3g) : chaque rue rendue à l'avance par le moteur
`lib/rue/` (pluie, néons, caméra qui respire), 4,5 s par scène, fondus de 1,2 s (≈ 2 min 30), raccord de boucle
invisible. Produite par `scripts/rue/loop_record.cjs` + `scripts/rue/loop.sh` (ordre =
`RUE_LOOP_ORDER`, le crédit affiché suit le temps de la vidéo). Pourquoi une vidéo et pas le
WebGL en direct (2026-11-23, retour utilisateur : transitions « bizarres », il voulait la vidéo
en fond) : même rendu partout, aucune coupure, une fraction du coût batterie.
- le fond reste **fixe** au défilement (le zoom de 8 % faisait trembler la vidéo, retiré) ;
- chaque **chapitre** (`data-chapter`) règle la densité du voile (`data-veil`), sans couper la vidéo ;
- la section **« Le rythme »** (épinglée) baisse la lumière quand le curseur du cycle traverse une pause.
Par-dessus, le contenu a ses propres couches de photos (`Plate`, `data-speed`).

Chapitres : premier écran (titre néon « Travaille en musique. ») · **coupure de courant**
(`data-blackout` : les néons grésillent, tout s'éteint, la session se rallume ; événement joué
d'un coup, pas un fondu scrubé ; coupure brève en remontant) · la session (réplique fidèle de
`/session`) · le rythme (cycle 25/5 épinglé, horloge 21:00 →) · la musique : **5 vitrines dans
le noir qui s'allument une à une** (bureau : section épinglée, une seule allumée, son texte
dessous ; téléphone : chaque vitrine s'allume au centre ; mouvement réduit : toutes allumées) ·
ta journée (collage en couches) · les amis · fin de nuit.
**Refusé par l'utilisateur (2026-11-23)** : le travelling horizontal de cartes (« tu le fais tout
le temps ») et le titre qui s'efface en glissant au premier écran. Ne pas y revenir.
Piège : les sections épinglées allongent la page après la création des déclencheurs de
chapitre ; `ScrollTrigger.sort()` + `refresh()` en fin de configuration, sinon le voile se trompe. **« Commencer » à trois endroits seulement** (bandeau,
hero, fin). Crédits des photos CC BY affichés (rue courante en bas à gauche + pied de page).

**Session = réplique de la landing (2026-11-23, demande utilisateur « uniformise »).**
`app/session/page.tsx` reprend exactement `SessionReplica` : en cours en haut à gauche (point
cyan + titre + sous-titre mono), minuteur sodium en haut à droite (filet de progression +
« Pomodoro N »), panneau « À venir » docké en bas à droite (`UpNext`, ouvert d'office sur
grand écran, replié sur téléphone, 3 titres puis « voir la suite »), rangée de boutons
`Pill` en bas au centre (Pause en blanc, Distraction, Suivant, À venir, Tâches, puis
icônes carrées et Terminer). Tâches repliées par défaut, panneau en bas à gauche. Toute
modification de l'un se reporte sur l'autre.

**Textes : le minimum, simple et naturel (2026-11-23, demande utilisateur).** Pas de slogan,
pas de formule poétique (« La ville ne dort pas », « Ce soir, une rue de plus »… retirés),
pas de phrase qui a l'air générée. Dire ce que fait la fonction, en une phrase courte, comme on le dirait à voix haute
(« Travaille en musique. », pas « Pomodoro et musique, sur le même écran. »).
Vaut pour la landing ET l'app (toasts, écran de pause).

### Le système

- **GSAP + ScrollTrigger + SplitText**, **Lenis** pour l'amorti ; jamais `motion/react` ici.
- Texte : `Lines` (lignes masquées, `power4.out`, 1,2 s) ; titre : `Neon` (variable `--glow`).
- Formes : angles droits, boutons rectangulaires à filet. Police : Geist. Seule exception : la
  réplique de session, qui montre l'app telle qu'elle est (donc ses rayons).
- **Repli** : économie de données ou `prefers-reduced-motion` → **photo fixe** de la première
  rue (poster, aussi affiché tant que la vidéo n'a pas démarré). Téléphone : vidéo 720p. Sous
  mouvement réduit, rien n'est épinglé ni scrubé. (`RueScene`, le moteur en direct, reste
  utilisé par la pause de session et le mode Spotify ; son repli photo fixe fait un vrai
  fondu enchaîné, l'ancienne photo reste dessous.)
- Aperçu sans compte : `/lab/landing` (dev, ou `NEXT_PUBLIC_LAB=1`).

### Outillage : ce qu'on ne peut PAS vérifier ici

Pas de GPU dans le conteneur : le 60 fps réel n'est pas mesurable, les vidéos sont rendues image
par image (Playwright + SwiftShader, `?record` sur `/lab/rue`). Les captures « temps réel » de
contenu animé sont peu fiables ; valider avec `npm run dev` sur une vraie machine.

## Journal de session — 2026-11-24 (lot 5 : « Calé sur la vidéo »)

- **Rythme d'une vidéo** : `app/api/youtube/schedule?v=` lit la page watch (chapitres structurés, sinon
  horodatages de la description via `parseChaptersFromDescription`, + `lengthSeconds` de
  `ytInitialPlayerResponse` ; `extractYtPlayerResponse` ajouté à `lib/ytParse.ts`). Cache mémoire 6 h +
  `Cache-Control s-maxage=21600`. Fixtures `lib/__fixtures__/yt-watch-*.json`, tests sans réseau.
  Client : `lib/playback/videoScheduleClient.ts` (`useVideoSchedule`, cache mémoire ; `schedule` du
  catalogue prioritaire, aucun horodatage inventé, toutes les vidéos sont encore sans annotation).
- **Pilotage** : `lib/videoSync.ts` (pur) déduit mode, secondes restantes et `cycleSeconds` = secondes
  réellement jouées + restantes (un pas n'est « joué » que si la vidéo avance d'au plus le temps
  d'horloge + 2 s ; sinon c'est un seek, recalage sans crédit). Événements `work-end` (crédit complet,
  pomodoro, projet, objectif), `work-partial` (seek hors d'un bloc, crédit partiel), `exhausted`.
  `timerStore` : `videoSync`/`videoSyncView` (non persistés), `startVideoSync`/`syncVideo`/`stopVideoSync`
  ; `tick` ignoré et pas d'`endsAt` tant que c'est calé.
- **Session** : bouton « Calé sur la vidéo » (activé par défaut), micro-label « Calé sur la vidéo · bloc
  1 / 3 », choix d'arrivée en plein bloc (« Prendre en route » / « Début du bloc suivant », 20 s, sans
  action = en route). En pause de la vidéo : pas de halte ni de coupure, la vidéo continue. Pause du
  minuteur = pause de la vidéo, et une pause venue du lecteur (2 lectures d'affilée) met le minuteur en
  pause. Vidéo remontée (durée ≠ de plus de 10 s) ou fin du rythme : retour au minuteur normal + toast.
  Adaptateur YouTube : `getCurrentTime`/`getDuration`/`getPlayerState` (optionnels dans `PlayerAdapter`).
- Tests : vitest `lib/ytSchedule.test.ts`, `lib/videoSync.test.ts`, `store/timerVideoSync.test.ts` ;
  e2e `e2e/cale-video.spec.ts` (faux lecteur à currentTime réel dans `e2e/fixtures.ts`).
  **À vérifier en prod** (youtube.com bloqué dans le conteneur) : l'extraction sur de vraies pages.
- **Corrections de relecture** : un trou (intro) n'est jamais créditable (`cycleSeconds = secondsLeft`,
  et `stopVideoSync` repart à neuf depuis un trou) ; seuil unique `MIN_CREDIT_SEC` (60 s) pour le crédit
  et `sessionsCompleted` ; `startVideoSync` rend le travail du cycle normal déjà fait (crédité en partiel) ;
  `videoSyncActive {videoId, gap}` persisté : au rechargement `tick` reste inerte jusqu'au recalage, et les
  secondes jouées sont créditées une fois au `pagehide`/démontage (`suspendVideoSync`, remet le joué à 0).
  Si le rythme n'est plus disponible au retour, l'attente cesse et le décompte reprend. Route : timeout 8 s,
  page bornée à 4 Mo (`readTextLimited`), 200 chapitres max, cache négatif 2 min, `no-store` sur les
  erreurs ; `makeTtlCache` retire les plus anciennes au-delà de `maxEntries`.

## Journal de session — 2026-11-24 (lot 4 : « Le minuteur qui connaît ton agenda »)

- **Route** `app/api/calendar/import` (POST `{url, timeZone}` seulement, GET = 405 : l'adresse ne doit
  pas finir dans les journaux d'accès). `lib/calendarImport.ts` : https et port 443 seulement (webcal
  converti, `lib/icalUrl.ts` partagé avec le profil, 2048 car. max, pas d'identifiants), hôte avec un
  point et hors noms locaux, **toutes** les adresses DNS publiques (IPv4/IPv6 privées, lien local,
  CGNAT, métadonnées, NAT64, 6to4, mappées refusées), connexion **épinglée** sur l'adresse vérifiée
  (`lookup` forcé, pas de DNS rebinding), 3 redirections max revérifiées, 8 s, 2 Mo. Réponse
  `{events}` (36 h, `parseIcsBusy`), `Cache-Control: no-store`, aucun log de l'URL, rien de stocké.
- **Minuteur** : `timerStore` gagne `agendaNotice` (fit / tooShort / resume, non persisté),
  `agendaMeeting` (pause rallongée, persisté), `agendaIgnored` (session) / `agendaCycleIgnored` (cycle),
  actions `keepFullCycle`, `ignoreAgendaEvent`, `waitForMeeting`, `refitAgenda`, `dismissAgendaNotice`.
  Choix assumé : ajustement **par défaut**, annulable en un clic (jamais silencieux). `cycleSeconds` suit,
  donc le crédit est exact. Un 2e démarrage (Reprendre, Espace) vaut « Démarrer quand même ».
  L'agenda arrivé après le départ (`refitAgenda`) : < 60 s de cycle = comme un départ ; en plein cycle,
  on finit avant l'événement (1 min devant au moins).
- Tests : `lib/calendarImport.test.ts` (validation, anti-SSRF, redirections, erreurs, timeout),
  `store/timerAgenda.test.ts` (raccourci, Garder, Ignorer, tooShort, Attendre, pause rallongée, reprise,
  combinaison avec l'arrêt, Flowtime, calé) ; e2e `e2e/agenda.spec.ts` (route interceptée).
  **À vérifier avec un vrai agenda** (DNS sortant indisponible dans le conteneur) : Google, Apple, Outlook.
- **Corrections de relecture** : IPv4 traduite SIIT (`::ffff:0:a.b.c.d`) jugée comme l'IPv4 ; route
  limitée à 20 lectures/min par IP (mémoire, par instance) + Origin/Referer même origine quand présent
  (403 sinon) ; `agendaStore` à générations (Retirer pendant une lecture, ou Tester une autre adresse :
  résultat périmé ignoré) ; `STOP_REACHED` remet l'état agenda à zéro ; `agendaMeeting` persisté
  **sans le titre** ; l'import d'une sauvegarde garde l'adresse iCal locale ; `refitAgenda` ne rallonge
  jamais une pause déjà commencée (seul `nextSession` le fait, au début de la pause).

## Journal de session — 2026-11-24 (lot 7 : télécommande et « Emporter la session »)

- `lib/remote/` : `protocol.ts` (pur : code 6 car. alphabet sans I/L/O/0/1 tiré par rejet sur
  `crypto.getRandomValues`, valable 2 h, régénéré à chaque ouverture sans téléphone connecté ; messages
  `{v:1, n, t, type…}` hello/state/cmd/handoff/ack/refused/bye validés en forme stricte, clés exactes,
  tailles bornées ; `ReplayGuard` : nonce déjà vu ou âge > 30 s = ignoré), `transport.ts` (Supabase
  broadcast `self:false` ou BroadcastChannel), `handoff.ts` (sérialisation, patch du minuteur du
  téléphone, `splitCredit`, `isSameSession`, fusion des tâches par id), `handoffApply.ts`, `qr.ts`
  (mode octet, correction M, versions 1 à 10, décodage vérifié avec OpenCV), `useRemoteHost.ts` (monté
  en une ligne dans `/session`, avec `RemoteButton`/`RemoteLayer` de `components/remote/RemoteHostUI.tsx`).
- `/session` : `handleStop` devient `finishSession({to, leftSeconds})` (même crédit), « Ta rue » intacte.
  Routes `app/remote` et `app/handoff` (code et secret dans le fragment, `referrer: no-referrer`, hors
  AuthGate, pas de splash ni de pastille de retour).
- **Relecture sécurité (NO-GO) corrigée** : secret de 128 bits dans le FRAGMENT du lien
  (`/remote#c=…&k=…`, `/handoff#…` : jamais dans un chemin ni un journal ; routes `[code]` supprimées),
  canal dérivé de code+secret, messages HMAC-SHA256, autorisation sur l'ordinateur pour chaque appareil
  et pour chaque reprise (logique pure `lib/remote/host.ts`), accusé portant un nonce signé, accusé renvoyé
  et navigation seulement après le bye, état figé au pending, accusé refusé si le cycle a changé, file de
  session non persistée, transport Supabase qui vérifie « joined » à chaque envoi (attente bornée,
  `send` rend un booléen), décalage d'horloge estimé sur le premier message signé (le téléphone date ses
  messages à l'heure de l'ordinateur et affiche « Horloge du téléphone décalée »), URI Spotify limitées à
  `spotify:(playlist|album):<22>`, Wake Lock libéré avant d'être redemandé, `pagehide` ferme le canal.
- **2e relecture (GO, 5 points réglés)** : HMAC remplacé par AES-GCM (HKDF) ; paire ECDSA par appareil +
  code de confirmation sur les deux écrans ; calage d'horloge seulement sur une réponse (wait, paired,
  refused) qui renvoie le défi `ch` du hello ; après le transfert, le canal reste ouvert 12 s et redit
  « bye » à chaque accusé du même nonce (`HANDOFF_LINGER_MS`), le téléphone garde « Transfert incertain »
  sans réponse ; limite 160 Ko avec réduction de la file à l'envoi ; le fragment est retiré de la barre
  d'adresse à l'ouverture (`history.replaceState`, secret gardé en mémoire : un rechargement demande de
  rescanner).
- **Limite de sécurité** : quiconque voit le QR (ou le lien) a le secret ; il ne peut quand même rien
  faire sans un « Autoriser » sur l'ordinateur. La saisie manuelle du code a été **retirée** (un code
  seul ne permettrait pas de dériver le canal ni la clé). Un appareil autorisé le reste pour la durée
  du code (2 h) ou jusqu'à « Déconnecter ». Le code de confirmation (4 chiffres) protège contre un
  appareil inattendu tant que l'utilisateur le compare vraiment. Les textes de tâches transitent par
  Realtime chiffrés (AES-GCM) et ne sont pas stockés. Le tiroir Amis peut apparaître sur `/remote` pour un compte
  connecté (fichiers Amis non modifiés volontairement).
- Tests : vitest `lib/remote/{protocol,handoff,qr,crypto,host,deviceKey}.test.ts` (QR comparé module à module à
  des matrices de python-qrcode, `lib/__fixtures__/qr-reference.json`) ; e2e `e2e/remote.spec.ts` (deux pages du
  même contexte, BroadcastChannel ; ignoré si le build n'a ni Supabase ni `NEXT_PUBLIC_LAB=1` ; dont un
  scénario « bye perdu » qui jette côté téléphone le premier message après le handoff).
  **À vérifier sur de vrais téléphones avec Supabase** (Realtime, iOS autoplay, Wake Lock).

## Journal de session — 2026-11-24 (coûts Vercel)

- Retour utilisateur : l'usage Vercel a explosé depuis le 19/11. Causes : ~120 commits poussés en
  5 jours (chaque push sur une branche = un déploiement de prévisualisation complet) et la boucle
  vidéo de la landing (14 à 17 Mo en 1080p, `preload="auto"`, à chaque visiteur).
- `vercel.json` : déploiements automatiques désactivés pour `claude/**`, et `ignoreCommand` qui ne
  construit que `master`. **Ne pas retirer** sans accord : chaque push d'un agent coûtait un build.
- Landing : 1080p gardée (l'utilisateur la juge correcte), vidéo chargée 1,5 s après l'affichage puis au repos du navigateur, `preload="metadata"`, rien en économie
  de données ni en 2g/3g. `next.config.ts` : `/rue/*` et `/rues-amis/*` en cache navigateur 7 jours.

## Journal de session — 2026-12-14 (appareils connectés, lien de statut, lien de lancement)

- Besoin : savoir si quelqu'un d'autre utilise le compte, et alimenter des widgets iPhone.
- Livré puis corrigé après relecture (NO-GO) : `/go` non destructif (confirmation, compte vérifié),
  promesse de détection formulée honnêtement, écritures par RPC seulement, jeton tiré par la base,
  `last_read_at`, battement de session distinct + effacement keepalive + comptage des onglets, coût
  Realtime réduit aux événements, toasts dédupliqués.
- SQL validé sur un Postgres 16 local avec un faux schéma `auth` : exécution double (idempotence),
  montée depuis la version précédente (retire `user_devices` de la publication, remplace les policies),
  RLS (écritures directes refusées, rien de visible pour un autre compte), RPC (usurpation d'id ignorée,
  `forget_other_devices` refusé tant qu'une autre session existe, réapparition = événement « new »).
- ⚠️ **SQL requis** : ré-exécuter `supabase/schema.sql` (tables `user_devices`, `device_events`,
  `status_feeds`, fonctions `touch_device`, `set_device_session`, `forget_this_device`,
  `forget_other_devices`, `create_status_feed`, `device_events` ajoutée à `supabase_realtime` ; sinon
  Database > Replication à la main). `pgcrypto` doit être installé (il l'est d'office sur Supabase,
  schéma `extensions`).
- Limites connues : le chemin `/api/status/<jeton>` est dans les journaux d'accès de l'hébergeur ; la
  limite de débit est en mémoire par instance ; les minutes du jour viennent de `work_sessions`, datées par
  l'appareil qui a crédité ; le libellé vient du user agent (falsifiable).
- Tests : vitest `lib/device.test.ts`, `lib/statusFeed.test.ts` ; e2e `e2e/go-devices.spec.ts`.
  **À vérifier en production** : claim `session_id` du JWT et lecture de `auth.sessions` par les RPC,
  `signOut({scope:"others"})` qui supprime bien les sessions, Realtime sur `device_events`, keepalive au
  pagehide sur iOS, la route avec la clé service role, `/go` depuis Safari sur iPhone.
