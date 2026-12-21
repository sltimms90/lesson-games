-- The iPad seat (22 Dec 2026): one fixed student link on Sam's own iPad. Applied to the project as migration "seats" (21 Dec 2026);
-- seats_test.sql run there: ALL PASS (24 checks).
--
-- The link is the student page + "#i=" + a token (43 random URL-safe characters, made by the teacher's app). The page
-- asks public.seat_follow(token) every few seconds where to be, and gets back exactly three things: the live room of
-- the lesson Sam opened last on a signed-in device (null before any), the student's first name and the look. That is
-- what a class link (#c=) already carries, so the seat sees no more than a class link does. Everything else (packs,
-- plans, keys, materials, notes docs, results, other students, other lessons) stays behind the tables' teacher-only RLS.
--
-- Rules, enforced here and not by the page:
--   * public.seats is teacher only: RLS with the same "teacher full access" policy as every table, gated by
--     private.is_teacher(). No guest policy, so a guest can neither see the seat nor move it; anon has no grants.
--   * the seat itself can only READ, through seat_follow (security definer): it can't move itself, change its token or
--     reach another seat's row (it has only its own token).
--   * Make a new link replaces the token: the old token's next seat_follow raises 'bad_seat' and the page leaves the room.
--   * the token is in this table only: not in the Realtime publication (nothing is broadcast), and NOT copied by the
--     weekly snapshot (private.take_snapshot), so it never sits in a backup.
-- One seat for now (id 'ipad'); another seat would be another row.

create table if not exists public.seats (
  id         text primary key check (id ~ '^[a-z0-9-]{1,20}$'),
  token      text not null unique check (token ~ '^[A-Za-z0-9_-]{43}$'),
  pack_id    text check (pack_id is null or pack_id ~ '^[A-Za-z0-9_.~:@+-]{1,80}$'),
  room       text check (room is null or room ~ '^[0-9a-f]{32}$'),
  n          text not null default '' check (char_length(n) <= 40),
  k          text not null default '' check (k ~ '^[a-z0-9-]{0,30}$'),
  updated_at timestamptz not null default now()
);
alter table public.seats enable row level security;
revoke all on public.seats from public, anon;
grant select, insert, update, delete on public.seats to authenticated;
create policy "teacher full access" on public.seats for all to authenticated
  using ((select private.is_teacher())) with check ((select private.is_teacher()));

create or replace function private.seats_touch() returns trigger
language plpgsql set search_path = '' as $$
begin new.updated_at := now(); return new; end $$;
drop trigger if exists seats_touch on public.seats;
create trigger seats_touch before update on public.seats for each row execute function private.seats_touch();

-- The seat's one door: its token in, { r, n, k } out. Reads one row by its token, returns nothing else.
create or replace function public.seat_follow(p_token text) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare
  s public.seats%rowtype;
begin
  if p_token is null or p_token !~ '^[A-Za-z0-9_-]{43}$' then raise exception 'bad_seat'; end if;
  select * into s from public.seats where token = p_token;
  if not found then raise exception 'bad_seat'; end if;
  return jsonb_build_object('r', s.room, 'n', s.n, 'k', s.k);
end $$;
revoke all on function public.seat_follow(text) from public;
grant execute on function public.seat_follow(text) to anon, authenticated;
