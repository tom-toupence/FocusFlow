-- FocusFlow — Supabase schema (COMPLET, idempotent : ré-exécutable sans risque).
-- À exécuter dans le SQL Editor de Supabase. Couvre la création initiale ET les
-- migrations d'un projet existant (add column if not exists).

-- Enable Google OAuth in Authentication > Providers > Google
-- Set Authorized redirect URI to: https://your-project.supabase.co/auth/v1/callback
-- Also add your app domain to: Authentication > URL Configuration > Redirect URLs

-- ─── Tables ──────────────────────────────────────────────────────────────────

create table if not exists custom_videos (
  id          text      primary key,
  user_id     uuid      references auth.users(id) on delete cascade not null,
  title       text      not null,
  channel     text      not null default 'Custom',
  youtube_id  text      not null,
  mood        text      not null,
  color       text      not null default '#1a1a2e',
  created_at  timestamptz default now()
);

create table if not exists todos (
  id            text      primary key,
  user_id       uuid      references auth.users(id) on delete cascade not null,
  text          text      not null,
  done          boolean   not null default false,
  completed_at  text,     -- local date "YYYY-MM-DD"
  created_at    timestamptz default now()
);

-- Migrations todos (Kanban : colonnes ajoutées après la v1 — sans elles les
-- upserts échouent en silence et les tâches ne se synchronisent pas)
alter table todos add column if not exists completed_at text;
alter table todos add column if not exists status text not null default 'todo';
alter table todos add column if not exists priority text;
alter table todos add column if not exists due_date text;
alter table todos add column if not exists pomodoro_estimate int;
alter table todos add column if not exists pomodoros_used int;
alter table todos add column if not exists created_at_local text;

create table if not exists work_sessions (
  user_id         uuid  references auth.users(id) on delete cascade not null,
  date            text  not null,          -- YYYY-MM-DD
  sessions        int   not null default 0,
  minutes_worked  int   not null default 0,
  primary key (user_id, date)
);

create table if not exists user_playlists (
  id             text      primary key,
  user_id        uuid      references auth.users(id) on delete cascade not null,
  playlist_id    text      not null,
  start_video_id text,
  title          text      not null,
  channel_name   text,
  thumbnail_url  text,
  created_at     timestamptz default now()
);

-- Migrations user_playlists
alter table user_playlists add column if not exists start_video_id text;
alter table user_playlists add column if not exists extra_videos jsonb not null default '[]'::jsonb;

-- Profil custom (nom/avatar) — manquait du schema initial
create table if not exists profiles (
  id            uuid  primary key references auth.users(id) on delete cascade,
  display_name  text,
  avatar_data   text,
  updated_at    timestamptz default now()
);

-- ─── Planning (time-blocking) + calendar subscription feed ───────────────────

create table if not exists plan_blocks (
  id            text  primary key,
  user_id       uuid  references auth.users(id) on delete cascade not null,
  date          text  not null,          -- YYYY-MM-DD (local)
  start_min     int   not null,          -- minutes from midnight
  duration_min  int   not null,
  label         text  not null default '',
  done          boolean not null default false,
  created_at    timestamptz default now()
);

-- One secret token per user; the public ICS feed route resolves it with the
-- service role key (server only).
create table if not exists calendar_feeds (
  token       text  primary key,
  user_id     uuid  references auth.users(id) on delete cascade not null unique,
  created_at  timestamptz default now()
);

-- ─── Projets & deadlines ─────────────────────────────────────────────────────

create table if not exists projects (
  id                text  primary key,
  user_id           uuid  references auth.users(id) on delete cascade not null,
  name              text  not null,
  color             text  not null default '#8b5cf6',
  deadline          text,                 -- YYYY-MM-DD ou null
  pomodoro_budget   int   not null default 0,
  pomodoros_done    int   not null default 0,
  created_at_local  text  not null default '',  -- YYYY-MM-DD local
  created_at        timestamptz default now()
);

-- ─── User state (KV jsonb) ───────────────────────────────────────────────────
-- Synchronise les petits stores : routines, journal, objectif quotidien,
-- historique de lecture, distractions, succès, sprint. Une ligne par clé.

create table if not exists user_state (
  user_id     uuid    references auth.users(id) on delete cascade not null,
  key         text    not null,
  value       jsonb   not null default '{}'::jsonb,
  updated_at  bigint  not null default 0,   -- epoch ms (écrit par le client)
  primary key (user_id, key)
);

-- ─── Playlists locales (créées dans l'app) ───────────────────────────────────

create table if not exists local_playlists (
  id          text    primary key,
  user_id     uuid    references auth.users(id) on delete cascade not null,
  name        text    not null,
  tracks      jsonb   not null default '[]'::jsonb,
  created_at  bigint  not null default 0,   -- epoch ms
  updated_at  bigint  not null default 0
);

-- ─── Row Level Security ──────────────────────────────────────────────────────

alter table custom_videos   enable row level security;
alter table todos           enable row level security;
alter table work_sessions   enable row level security;
alter table user_playlists  enable row level security;
alter table profiles        enable row level security;
alter table plan_blocks     enable row level security;
alter table calendar_feeds  enable row level security;
alter table projects        enable row level security;
alter table user_state      enable row level security;
alter table local_playlists enable row level security;

-- Postgres n'a pas de "create policy if not exists" : drop + create pour que le
-- script entier soit ré-exécutable sans erreur sur un projet existant.
drop policy if exists "own videos"          on custom_videos;
drop policy if exists "own todos"           on todos;
drop policy if exists "own sessions"        on work_sessions;
drop policy if exists "own playlists"       on user_playlists;
drop policy if exists "own profile"         on profiles;
drop policy if exists "own plan blocks"     on plan_blocks;
drop policy if exists "own feed token"      on calendar_feeds;
drop policy if exists "own projects"        on projects;
drop policy if exists "own state"           on user_state;
drop policy if exists "own local playlists" on local_playlists;

create policy "own videos"          on custom_videos   for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "own todos"           on todos           for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "own sessions"        on work_sessions   for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "own playlists"       on user_playlists  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "own profile"         on profiles        for all using (auth.uid() = id)      with check (auth.uid() = id);
create policy "own plan blocks"     on plan_blocks     for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "own feed token"      on calendar_feeds  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "own projects"        on projects        for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "own state"           on user_state      for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "own local playlists" on local_playlists for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- ══════════════════════════════════════════════════════════════════════════════
-- SYSTÈME D'AMIS — identité publique, graphe d'amis, stats agrégées partagées.
-- Confidentialité : les amis ne voient QUE des agrégats (minutes/streak/niveau/
-- badges) + le statut « en focus ». JAMAIS le contenu écouté, les tâches, le
-- journal, les projets (ces tables restent en RLS own-row).
-- ══════════════════════════════════════════════════════════════════════════════

create extension if not exists pgcrypto;

-- Identité publique : uniquement du non-sensible (jamais l'avatar base64 privé).
create table if not exists public_profiles (
  id            uuid    primary key references auth.users(id) on delete cascade,
  username      text    unique not null,
  invite_code   text    unique not null,
  display_name  text,
  avatar_url    text,                    -- URL Google ou null (pas de base64)
  updated_at    bigint  not null default 0
);

-- Graphe d'amis (une ligne par relation, orientée requester → addressee).
create table if not exists friendships (
  id            uuid    primary key default gen_random_uuid(),
  requester_id  uuid    not null references auth.users(id) on delete cascade,
  addressee_id  uuid    not null references auth.users(id) on delete cascade,
  status        text    not null default 'pending',   -- pending | accepted
  created_at    bigint  not null default 0,
  unique (requester_id, addressee_id)
);
create index if not exists friendships_addressee_idx on friendships (addressee_id);
create index if not exists friendships_requester_idx on friendships (requester_id);

-- Stats agrégées partagées + statut focus : source UNIQUE du leaderboard ET de
-- la présence temps réel. Dénormalisé (évite d'exposer le détail journalier).
create table if not exists friend_stats (
  user_id           uuid    primary key references auth.users(id) on delete cascade,
  week_minutes      int     not null default 0,
  week_sessions     int     not null default 0,
  streak            int     not null default 0,
  level             int     not null default 1,
  xp                int     not null default 0,
  badges            int     not null default 0,
  in_focus          boolean not null default false,
  focus_started_at  bigint  not null default 0,
  focus_heartbeat   bigint  not null default 0,
  updated_at        bigint  not null default 0
);

-- Présence étendue (ajouts idempotents pour les bases déjà créées) :
--  · online / online_heartbeat = « application ouverte » (n'importe quelle page),
--    distinct de in_focus (= dans une session). Un ami est en ligne si son
--    heartbeat online est frais (< 90 s).
--  · activity = ce que l'ami fait, EN CLAIR et éphémère (type de séance + titre
--    écouté), p.ex. « En focus · Lofi Girl ». Rien de persistant, jamais de
--    contenu privé (tâches/journal/projets restent own-row).
alter table friend_stats add column if not exists online           boolean not null default false;
alter table friend_stats add column if not exists online_heartbeat bigint  not null default 0;
alter table friend_stats add column if not exists activity         text;

-- Helpers SECURITY DEFINER : contournent la RLS de `friendships` à l'intérieur →
-- évitent la récursion de policy et permettent la lecture croisée.
-- is_friend = amitié ACCEPTÉE (pour les stats) ; has_link = lien quelconque
-- pending/accepted (pour afficher le nom d'un demandeur en attente).
create or replace function public.is_friend(other uuid)
returns boolean
language sql
security definer
stable
set search_path = public, pg_temp
as $$
  select exists (
    select 1 from friendships f
    where f.status = 'accepted'
      and ( (f.requester_id = auth.uid() and f.addressee_id = other)
         or (f.addressee_id = auth.uid() and f.requester_id = other) )
  );
$$;

create or replace function public.has_link(other uuid)
returns boolean
language sql
security definer
stable
set search_path = public, pg_temp
as $$
  select exists (
    select 1 from friendships f
    where (f.requester_id = auth.uid() and f.addressee_id = other)
       or (f.addressee_id = auth.uid() and f.requester_id = other)
  );
$$;

alter table public_profiles enable row level security;
alter table friendships     enable row level security;
alter table friend_stats    enable row level security;

drop policy if exists "read own or friend profile"  on public_profiles;
drop policy if exists "insert own profile"           on public_profiles;
drop policy if exists "update own profile pub"       on public_profiles;
drop policy if exists "read own friendships"         on friendships;
drop policy if exists "accept friendships"           on friendships;
drop policy if exists "delete friendships"           on friendships;
drop policy if exists "read own or friend stats"     on friend_stats;
drop policy if exists "insert own stats"             on friend_stats;
drop policy if exists "update own stats"             on friend_stats;

-- public_profiles : lisible par soi OU par un lien (pending/accepted) — permet
-- d'afficher le nom d'un demandeur en attente. Pas de SELECT global → pas
-- d'énumération de l'annuaire. Écriture réservée aux RPC (SECURITY DEFINER) :
-- aucune policy insert/update → pas d'écriture directe (username/code contrôlés).
create policy "read own or friend profile" on public_profiles for select using (auth.uid() = id or public.has_link(id));

-- invite_code est une CAPABILITY secrète : masquée au niveau colonne. Seul le
-- propriétaire la récupère via ensure_public_profile (SECURITY DEFINER, qui
-- bypasse ce grant). Les amis/liens ne lisent que les colonnes d'identité.
revoke select on public_profiles from anon, authenticated;
grant select (id, username, display_name, avatar_url, updated_at) on public_profiles to authenticated;

-- friendships : chacun voit/gère ses propres relations. INSERT (send_friend_request)
-- et UPDATE (accept_friend_request) réservés aux RPC → aucune policy insert/update
-- (empêche de forger un statut « accepted » sans consentement du destinataire).
create policy "read own friendships" on friendships for select using (auth.uid() = requester_id or auth.uid() = addressee_id);
create policy "delete friendships"   on friendships for delete using (auth.uid() = requester_id or auth.uid() = addressee_id);

-- friend_stats : lisible par soi OU par un ami accepté ; écrit uniquement par soi.
create policy "read own or friend stats" on friend_stats for select using (auth.uid() = user_id or public.is_friend(user_id));
create policy "insert own stats"          on friend_stats for insert with check (auth.uid() = user_id);
create policy "update own stats"          on friend_stats for update using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- ─── RPC ─────────────────────────────────────────────────────────────────────

-- Crée (à la 1ʳᵉ utilisation) l'identité publique : username unique dérivé du
-- nom + suffixe, invite_code unique. Idempotent : renvoie la ligne existante.
create or replace function public.ensure_public_profile(p_display_name text, p_avatar_url text)
returns public_profiles
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  me uuid := auth.uid();
  existing public_profiles;
  base text;
  candidate text;
  code text;
begin
  if me is null then raise exception 'not_authenticated'; end if;

  select * into existing from public_profiles where id = me;
  if found then
    -- rafraîchit le nom/avatar affichés
    update public_profiles
       set display_name = coalesce(p_display_name, display_name),
           avatar_url   = p_avatar_url,
           updated_at   = (extract(epoch from now()) * 1000)::bigint
     where id = me
     returning * into existing;
    return existing;
  end if;

  base := lower(regexp_replace(coalesce(nullif(trim(p_display_name), ''), 'focus'), '[^a-z0-9]', '', 'gi'));
  if length(base) < 3 then base := 'focus'; end if;
  base := left(base, 16);

  loop
    candidate := base || substr(md5(random()::text), 1, 4);
    exit when not exists (select 1 from public_profiles where username = candidate);
  end loop;

  loop
    code := upper(substr(md5(random()::text || clock_timestamp()::text), 1, 8));
    exit when not exists (select 1 from public_profiles where invite_code = code);
  end loop;

  insert into public_profiles (id, username, invite_code, display_name, avatar_url, updated_at)
  values (me, candidate, code, p_display_name, p_avatar_url, (extract(epoch from now()) * 1000)::bigint)
  returning * into existing;
  return existing;
end;
$$;

-- Résout un code d'invitation → crée/accepte la relation. Le code est une
-- capacité (il faut le connaître exactement) : pas de lecture d'annuaire.
-- Retourne un statut : 'sent' | 'accepted' | 'already_friends' | 'already_pending'.
create or replace function public.send_friend_request(p_code text)
returns text
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  me uuid := auth.uid();
  target uuid;
  rel friendships;
begin
  if me is null then raise exception 'not_authenticated'; end if;

  select id into target from public_profiles where invite_code = upper(trim(p_code));
  if target is null then raise exception 'invalid_code'; end if;
  if target = me then raise exception 'cannot_add_self'; end if;

  select * into rel from friendships
   where (requester_id = me and addressee_id = target)
      or (requester_id = target and addressee_id = me);

  if found then
    if rel.status = 'accepted' then
      return 'already_friends';
    elsif rel.addressee_id = me then
      -- l'autre m'avait déjà invité → on scelle l'amitié
      update friendships set status = 'accepted' where id = rel.id;
      return 'accepted';
    else
      return 'already_pending';
    end if;
  end if;

  insert into friendships (requester_id, addressee_id, status, created_at)
  values (me, target, 'pending', (extract(epoch from now()) * 1000)::bigint);
  return 'sent';
end;
$$;

-- Accepte une demande reçue. SEUL le destinataire (addressee) peut passer une
-- relation `pending` → `accepted`. Empêche de forger une amitié acceptée sans
-- consentement (aucune policy UPDATE directe sur friendships).
create or replace function public.accept_friend_request(p_friendship_id uuid)
returns void
language plpgsql
security definer
set search_path = public, pg_temp
as $$
begin
  if auth.uid() is null then raise exception 'not_authenticated'; end if;
  update friendships
     set status = 'accepted'
   where id = p_friendship_id
     and addressee_id = auth.uid()
     and status = 'pending';
  if not found then raise exception 'not_found_or_not_pending'; end if;
end;
$$;

-- ─── Messagerie directe entre amis (chat façon launcher) ─────────────────────
-- Confidentialité : un message n'est lisible QUE par ses deux interlocuteurs, et
-- on ne peut écrire qu'à un ami accepté (is_friend). Pas d'historique exposé à
-- des tiers, pas d'annuaire.
create table if not exists friend_messages (
  id           uuid   primary key default gen_random_uuid(),
  sender_id    uuid   not null references auth.users(id) on delete cascade,
  recipient_id uuid   not null references auth.users(id) on delete cascade,
  body         text   not null check (char_length(body) between 1 and 2000),
  created_at   bigint not null default 0,
  read_at      bigint not null default 0
);
create index if not exists friend_messages_pair_idx      on friend_messages (sender_id, recipient_id, created_at);
create index if not exists friend_messages_recipient_idx on friend_messages (recipient_id, read_at);

alter table friend_messages enable row level security;
drop policy if exists "read own messages" on friend_messages;
drop policy if exists "send to friends"   on friend_messages;
drop policy if exists "mark read"          on friend_messages;
-- Lecture : uniquement l'expéditeur ou le destinataire.
create policy "read own messages" on friend_messages for select
  using (auth.uid() = sender_id or auth.uid() = recipient_id);
-- Envoi : je dois être l'expéditeur ET ami accepté du destinataire.
create policy "send to friends" on friend_messages for insert
  with check (auth.uid() = sender_id and public.is_friend(recipient_id));
-- Marquer lu : le destinataire met à jour read_at de ses messages reçus.
create policy "mark read" on friend_messages for update
  using (auth.uid() = recipient_id) with check (auth.uid() = recipient_id);

-- Realtime : diffuse les changements de friend_stats ET de friend_messages (la
-- RLS SELECT ci-dessus garantit qu'on ne reçoit que les lignes qui nous
-- concernent) → leaderboard + « en focus »/présence + chat en direct. À défaut,
-- activer manuellement dans Database > Replication.
do $$ begin
  alter publication supabase_realtime add table friend_stats;
exception when duplicate_object then null;
end $$;
do $$ begin
  alter publication supabase_realtime add table friend_messages;
exception when duplicate_object then null;
end $$;

-- ══════════════════════════════════════════════════════════════════════════════
-- APPAREILS CONNECTÉS + LIEN DE STATUT (widgets iPhone)
-- Ce que ça voit : les navigateurs où FocusFlow est OUVERT avec le compte (pas
-- tout accès au compte). Le vrai mécanisme de protection est « Déconnecter tous
-- les autres appareils » (auth.signOut scope others + forget_other_devices).
-- ══════════════════════════════════════════════════════════════════════════════

create extension if not exists pgcrypto;

-- Un appareil = un navigateur (id tiré au hasard et gardé en localStorage).
-- Écritures UNIQUEMENT par les RPC ci-dessous (aucune policy insert/update/
-- delete) : un appareil ne peut ni réécrire ni supprimer la ligne d'un autre.
-- Dates en epoch ms, posées par le serveur (pas par l'horloge du client).
--  · last_seen : battement de l'app (onglet visible, toutes les 2 min au plus) ;
--  · session_heartbeat : battement du seul onglet /session (toutes les 60 s) ;
--  · auth_session : session Supabase (claim session_id du JWT) qui tient la ligne.
-- Table NON publiée en Realtime : ses battements ne coûtent rien en diffusion.
create table if not exists user_devices (
  user_id             uuid    not null references auth.users(id) on delete cascade,
  device_id           text    not null check (char_length(device_id) between 8 and 64),
  label               text    not null default '' check (char_length(label) <= 80),
  kind                text    not null default 'desktop' check (kind in ('phone', 'tablet', 'desktop')),
  first_seen          bigint  not null default 0,
  last_seen           bigint  not null default 0,
  in_session          boolean not null default false,
  session_running     boolean not null default false,
  session_started_at  bigint,
  session_ends_at     bigint,
  session_mode        text,
  activity            text    check (activity is null or char_length(activity) <= 120),
  primary key (user_id, device_id)
);
alter table user_devices add column if not exists session_running   boolean not null default false;
alter table user_devices add column if not exists session_heartbeat bigint  not null default 0;
alter table user_devices add column if not exists auth_session      uuid;

alter table user_devices enable row level security;
drop policy if exists "own devices"      on user_devices;
drop policy if exists "read own devices" on user_devices;
create policy "read own devices" on user_devices for select using (auth.uid() = user_id);

-- Une version précédente publiait user_devices : on l'en retire (sans erreur sinon).
do $$ begin
  alter publication supabase_realtime drop table user_devices;
exception when others then null;
end $$;

-- Événements diffusés en Realtime (seuls) : un appareil apparaît, une session
-- démarre. Écrits par les RPC, gardés 7 jours.
create table if not exists device_events (
  id                  bigint  generated always as identity primary key,
  user_id             uuid    not null references auth.users(id) on delete cascade,
  device_id           text    not null,
  kind                text    not null check (kind in ('new', 'session')),
  label               text    not null default '',
  session_started_at  bigint,
  created_at          bigint  not null default 0
);
create index if not exists device_events_user_idx on device_events (user_id, created_at);
alter table device_events enable row level security;
drop policy if exists "read own device events" on device_events;
create policy "read own device events" on device_events for select using (auth.uid() = user_id);
do $$ begin
  alter publication supabase_realtime add table device_events;
exception when duplicate_object then null;
end $$;

create or replace function public.ff_now_ms() returns bigint
language sql volatile as $$ select (extract(epoch from clock_timestamp()) * 1000)::bigint $$;

-- Session Supabase de l'appelant (claim session_id du jeton d'accès), ou null.
create or replace function public.ff_auth_session() returns uuid
language plpgsql stable as $$
begin
  return nullif(auth.jwt() ->> 'session_id', '')::uuid;
exception when others then
  return null;
end $$;

-- Battement de cet appareil : crée la ligne (+ événement « new ») ou met à jour
-- last_seen. Une ligne tenue par une AUTRE session encore ouverte n'est pas
-- touchée (on ne s'approprie pas l'id d'un autre appareil). Renvoie 'new',
-- 'ok', 'ignored' ou 'too_many' (30 appareils au plus par compte).
create or replace function public.touch_device(p_device_id text, p_label text, p_kind text)
returns text
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  me     uuid   := auth.uid();
  sess   uuid   := public.ff_auth_session();
  now_ms bigint := public.ff_now_ms();
  lbl    text   := left(coalesce(p_label, ''), 80);
  knd    text   := case when p_kind in ('phone', 'tablet', 'desktop') then p_kind else 'desktop' end;
  cur    user_devices;
begin
  if me is null then raise exception 'not_authenticated'; end if;
  if p_device_id is null or char_length(p_device_id) not between 8 and 64 then raise exception 'bad_device'; end if;

  select * into cur from user_devices where user_id = me and device_id = p_device_id for update;
  if not found then
    -- Plafond : les appareils muets depuis plus de 90 jours sont oubliés, puis
    -- pas plus de 30 appareils par compte.
    delete from user_devices where user_id = me and last_seen < now_ms - 90::bigint * 86400000;
    if (select count(*) from user_devices where user_id = me) >= 30 then
      return 'too_many';
    end if;
    begin
      insert into user_devices (user_id, device_id, label, kind, first_seen, last_seen, auth_session)
      values (me, p_device_id, lbl, knd, now_ms, now_ms, sess);
    exception when unique_violation then
      return 'ok'; -- un autre onglet vient de la créer
    end;
    insert into device_events (user_id, device_id, kind, label, created_at) values (me, p_device_id, 'new', lbl, now_ms);
    delete from device_events where user_id = me and created_at < now_ms - 7 * 86400000;
    return 'new';
  end if;

  if cur.auth_session is not null and sess is not null and cur.auth_session <> sess
     and exists (select 1 from auth.sessions s where s.id = cur.auth_session) then
    return 'ignored';
  end if;

  update user_devices
     set label = lbl, kind = knd, last_seen = now_ms, auth_session = coalesce(sess, auth_session)
   where user_id = me and device_id = p_device_id;
  return 'ok';
end;
$$;

-- Session de cet appareil (appelée par l'onglet /session au démarrage, à chaque
-- changement et toutes les 60 s ; p_in_session = false pour l'effacer). Le
-- début d'une session déjà en cours est conservé (deux onglets, rechargement) ;
-- une session qui démarre vraiment ajoute un événement « session ».
create or replace function public.set_device_session(
  p_device_id text, p_label text, p_kind text,
  p_in_session boolean, p_running boolean, p_started_at bigint, p_ends_at bigint,
  p_mode text, p_activity text
)
returns void
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  me     uuid   := auth.uid();
  now_ms bigint := public.ff_now_ms();
  cur    user_devices;
  was    boolean;
  st     bigint;
begin
  if public.touch_device(p_device_id, p_label, p_kind) in ('ignored', 'too_many') then return; end if;
  select * into cur from user_devices where user_id = me and device_id = p_device_id for update;
  if not found then return; end if;

  if not coalesce(p_in_session, false) then
    update user_devices
       set in_session = false, session_running = false, session_started_at = null, session_ends_at = null,
           session_mode = null, activity = null, session_heartbeat = 0
     where user_id = me and device_id = p_device_id;
    return;
  end if;

  -- Une session dont l'onglet s'est tu depuis plus de 15 min est finie.
  was := cur.in_session and cur.session_heartbeat > now_ms - 900000;
  st  := case
           when was and cur.session_started_at is not null then cur.session_started_at
           when p_started_at between now_ms - 86400000 and now_ms + 60000 then p_started_at
           else now_ms
         end;

  update user_devices
     set in_session         = true,
         session_running    = coalesce(p_running, false),
         session_started_at = st,
         session_ends_at    = case when p_ends_at between now_ms and now_ms + 86400000 then p_ends_at else null end,
         session_mode       = case when p_mode in ('work', 'short-break', 'long-break', 'flow') then p_mode else 'work' end,
         activity           = nullif(left(coalesce(p_activity, ''), 120), ''),
         session_heartbeat  = now_ms
   where user_id = me and device_id = p_device_id;

  if not was then
    insert into device_events (user_id, device_id, kind, label, session_started_at, created_at)
    values (me, p_device_id, 'session', cur.label, st, now_ms);
    delete from device_events where user_id = me and created_at < now_ms - 7 * 86400000;
  end if;
end;
$$;

-- Retire la ligne de CET appareil (déconnexion), id fourni par l'appareil.
create or replace function public.forget_this_device(p_device_id text)
returns void
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  me   uuid := auth.uid();
  sess uuid := public.ff_auth_session();
begin
  if me is null then raise exception 'not_authenticated'; end if;
  delete from user_devices d
   where d.user_id = me and d.device_id = p_device_id
     and (d.auth_session is null or sess is null or d.auth_session = sess
          or not exists (select 1 from auth.sessions s where s.id = d.auth_session));
end;
$$;

-- Retire les lignes des AUTRES appareils, seulement si plus aucune autre
-- session du compte n'est ouverte (donc après un signOut scope others réussi).
-- Un appareil dont le jeton d'accès vaut encore (1 h au plus) peut réapparaître.
create or replace function public.forget_other_devices(p_keep_device_id text)
returns integer
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  me   uuid := auth.uid();
  sess uuid := public.ff_auth_session();
  n    integer;
begin
  if me is null then raise exception 'not_authenticated'; end if;
  if sess is null or exists (select 1 from auth.sessions s where s.user_id = me and s.id <> sess) then
    raise exception 'other_sessions_still_active';
  end if;
  delete from user_devices where user_id = me and device_id <> p_keep_device_id;
  get diagnostics n = row_count;
  return n;
end;
$$;

-- Lien de statut en lecture seule : un jeton secret par utilisateur, GÉNÉRÉ PAR
-- LE SERVEUR (create_status_feed), lu par la route /api/status/<jeton> avec la
-- clé service role. Le client peut lire et supprimer sa ligne, jamais écrire le
-- jeton. last_read_at : dernière lecture par la route (au plus 1 mise à jour/min).
create table if not exists status_feeds (
  user_id       uuid  primary key references auth.users(id) on delete cascade,
  token         text  not null unique check (token ~ '^[A-Za-z0-9_-]{43}$'),
  created_at    timestamptz default now(),
  last_read_at  timestamptz
);
alter table status_feeds add column if not exists last_read_at timestamptz;

alter table status_feeds enable row level security;
drop policy if exists "own status feed"        on status_feeds;
drop policy if exists "read own status feed"   on status_feeds;
drop policy if exists "delete own status feed" on status_feeds;
create policy "read own status feed"   on status_feeds for select using (auth.uid() = user_id);
create policy "delete own status feed" on status_feeds for delete using (auth.uid() = user_id);

-- Crée ou remplace (régénérer) le jeton : 32 octets aléatoires en base64url.
-- L'ancien jeton cesse aussitôt de marcher.
create or replace function public.create_status_feed()
returns text
language plpgsql
security definer
set search_path = public, extensions, pg_temp
as $$
declare
  me uuid := auth.uid();
  t  text;
begin
  if me is null then raise exception 'not_authenticated'; end if;
  t := rtrim(translate(encode(gen_random_bytes(32), 'base64'), '+/', '-_'), '=');
  insert into status_feeds (user_id, token, created_at, last_read_at)
  values (me, t, now(), null)
  on conflict (user_id) do update set token = excluded.token, created_at = excluded.created_at, last_read_at = null;
  return t;
end;
$$;

-- RPC réservées aux utilisateurs connectés.
revoke execute on function public.touch_device(text, text, text) from public, anon;
revoke execute on function public.set_device_session(text, text, text, boolean, boolean, bigint, bigint, text, text) from public, anon;
revoke execute on function public.forget_this_device(text) from public, anon;
revoke execute on function public.forget_other_devices(text) from public, anon;
revoke execute on function public.create_status_feed() from public, anon;
grant execute on function public.touch_device(text, text, text) to authenticated;
grant execute on function public.set_device_session(text, text, text, boolean, boolean, bigint, bigint, text, text) to authenticated;
grant execute on function public.forget_this_device(text) to authenticated;
grant execute on function public.forget_other_devices(text) to authenticated;
grant execute on function public.create_status_feed() to authenticated;
