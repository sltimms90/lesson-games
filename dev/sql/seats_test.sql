-- The iPad seat, tested against the real database (22 Dec 2026). Run it whole in the SQL editor (or MCP execute_sql)
-- AFTER applying seats.sql (migration "seats").
-- It ALWAYS rolls itself back: it ends by raising its own result, so nothing it adds or changes is ever kept.
--   ALL PASS (n checks)   → every rule held          FAIL: …   → the first rule that didn't
-- As the owner it puts a throwaway token on the seat (keeping any real row's values to compare), then acts as anon (the
-- seat's page), a signed-in stranger, a guest on the list and Sam (his email is read from private.is_teacher()), through
-- the same JWT claims PostgREST sets.
do $$
declare
  ok int := 0; failed boolean; r jsonb; n int;
  T text := substring(pg_get_functiondef('private.is_teacher'::regproc) from '''([^'' ]+@[^'' ]+)''');
  G constant text := 'guest-seat-test@example.invalid';
  TOK constant text := 'SeatTestToken_0123456789abcdefghijklmnopqrs';   -- 43 characters
  TOK2 constant text := 'SeatTestToken_NEW_23456789abcdefghijklmnopq';
  RM constant text := '0123456789abcdef0123456789abcdef';
begin
  if T is null then raise exception 'FAIL: fixtures: no teacher email in private.is_teacher()'; end if;
  if char_length(TOK) <> 43 or char_length(TOK2) <> 43 then raise exception 'FAIL: fixture tokens must be 43 characters'; end if;
  -- ---------- fixtures, as the owner ----------
  insert into private.guests (email) values (G) on conflict do nothing;
  delete from public.seats where id = 'seat-test';
  insert into public.seats (id, token, pack_id, room, n, k) values ('seat-test', TOK, 'seat-test-kid-lp1', RM, 'Kid', 'snow');
  -- the table's rules
  failed := false; begin insert into public.seats (id, token) values ('seat-test-2', 'short'); exception when check_violation then failed := true; end;
  if not failed then raise exception 'FAIL: a short token was accepted'; end if; ok := ok + 1;
  failed := false; begin update public.seats set room = 'not a room' where id = 'seat-test'; exception when check_violation then failed := true; end;
  if not failed then raise exception 'FAIL: a room that isn''t 32 hex characters was accepted'; end if; ok := ok + 1;
  if exists (select 1 from pg_publication_tables where pubname = 'supabase_realtime' and tablename = 'seats') then raise exception 'FAIL: seats is in the Realtime publication'; end if; ok := ok + 1;
  if not exists (select 1 from pg_policies where tablename = 'seats' and policyname = 'teacher full access') then raise exception 'FAIL: seats has no "teacher full access" policy'; end if; ok := ok + 1;
  if exists (select 1 from pg_policies where tablename = 'seats' and policyname <> 'teacher full access') then raise exception 'FAIL: seats has a policy besides "teacher full access"'; end if; ok := ok + 1;
  if exists (select 1 from pg_proc where proname = 'take_snapshot' and prosrc ~ 'seats') then raise exception 'FAIL: the weekly snapshot copies the seats table (the token would sit in a backup)'; end if; ok := ok + 1;

  -- ================= anon: the seat's own page =================
  perform set_config('request.jwt.claims', json_build_object('role', 'anon')::text, true);
  execute 'set local role anon';
  r := public.seat_follow(TOK);
  if r <> jsonb_build_object('r', RM, 'n', 'Kid', 'k', 'snow') then raise exception 'FAIL: seat_follow returned %', r; end if; ok := ok + 1;
  if (select count(*) from jsonb_object_keys(r)) <> 3 then raise exception 'FAIL: seat_follow returned more than r, n, k'; end if; ok := ok + 1;
  failed := false; begin perform public.seat_follow('SeatTestToken_0123456789abcdefghijklmnopqrX'); exception when others then failed := sqlerrm = 'bad_seat'; end;
  if not failed then raise exception 'FAIL: a wrong token was answered'; end if; ok := ok + 1;
  failed := false; begin perform public.seat_follow(TOK || ''' or ''1''=''1'); exception when others then failed := sqlerrm = 'bad_seat'; end;
  if not failed then raise exception 'FAIL: a malformed token was answered'; end if; ok := ok + 1;
  failed := false; begin perform public.seat_follow(null); exception when others then failed := sqlerrm = 'bad_seat'; end;
  if not failed then raise exception 'FAIL: a null token was answered'; end if; ok := ok + 1;
  -- the seat can't read the table, move itself, change its token or add a seat
  failed := false; begin perform 1 from public.seats; exception when insufficient_privilege then failed := true; end;
  if not failed then raise exception 'FAIL: anon can read public.seats'; end if; ok := ok + 1;
  failed := false; begin update public.seats set room = 'ffffffffffffffffffffffffffffffff' where token = TOK; exception when insufficient_privilege then failed := true; end;
  if not failed then raise exception 'FAIL: anon (the seat) moved the seat'; end if; ok := ok + 1;
  failed := false; begin insert into public.seats (id, token) values ('seat-test-3', TOK2); exception when insufficient_privilege then failed := true; end;
  if not failed then raise exception 'FAIL: anon added a seat'; end if; ok := ok + 1;
  -- and nothing else opened up for anon along the way
  failed := false; begin perform 1 from public.packs limit 1; exception when insufficient_privilege then failed := true; end;
  if not failed and exists (select 1 from public.packs) then raise exception 'FAIL: anon reads lessons'; end if; ok := ok + 1;
  execute 'reset role';

  -- ================= a signed-in stranger =================
  perform set_config('request.jwt.claims', json_build_object('role', 'authenticated', 'email', 'stranger-seat-test@example.invalid')::text, true);
  execute 'set local role authenticated';
  select count(*) into n from public.seats; if n <> 0 then raise exception 'FAIL: a stranger sees % seat rows', n; end if; ok := ok + 1;
  update public.seats set room = 'ffffffffffffffffffffffffffffffff' where id = 'seat-test';
  execute 'reset role';
  if (select room from public.seats where id = 'seat-test') <> RM then raise exception 'FAIL: a stranger moved the seat'; end if; ok := ok + 1;

  -- ================= a guest on the list =================
  perform set_config('request.jwt.claims', json_build_object('role', 'authenticated', 'email', G)::text, true);
  execute 'set local role authenticated';
  select count(*) into n from public.seats; if n <> 0 then raise exception 'FAIL: a guest sees % seat rows', n; end if; ok := ok + 1;
  update public.seats set room = 'ffffffffffffffffffffffffffffffff', pack_id = '~sc-leo-lp1' where id = 'seat-test';
  failed := false; begin insert into public.seats (id, token) values ('seat-test-4', TOK2); exception when insufficient_privilege or check_violation then failed := true; when others then failed := sqlstate = '42501'; end;
  if not failed then raise exception 'FAIL: a guest added a seat'; end if; ok := ok + 1;
  execute 'reset role';
  if (select room from public.seats where id = 'seat-test') <> RM then raise exception 'FAIL: a guest moved the seat'; end if; ok := ok + 1;

  -- ================= Sam =================
  perform set_config('request.jwt.claims', json_build_object('role', 'authenticated', 'email', T)::text, true);
  execute 'set local role authenticated';
  if not exists (select 1 from public.seats where id = 'seat-test' and token = TOK) then raise exception 'FAIL: Sam can''t read the seat'; end if; ok := ok + 1;
  update public.seats set pack_id = 'seat-test-kid-lp2', room = 'fedcba9876543210fedcba9876543210', n = 'Kid2', k = '' where id = 'seat-test';
  if (select room from public.seats where id = 'seat-test') <> 'fedcba9876543210fedcba9876543210' then raise exception 'FAIL: Sam couldn''t move the seat'; end if; ok := ok + 1;
  -- Make a new link
  update public.seats set token = TOK2 where id = 'seat-test';
  execute 'reset role';

  -- ================= anon again: the old token is dead, the new one follows =================
  perform set_config('request.jwt.claims', json_build_object('role', 'anon')::text, true);
  execute 'set local role anon';
  failed := false; begin perform public.seat_follow(TOK); exception when others then failed := sqlerrm = 'bad_seat'; end;
  if not failed then raise exception 'FAIL: the old token still works after Make a new link'; end if; ok := ok + 1;
  r := public.seat_follow(TOK2);
  if r ->> 'r' <> 'fedcba9876543210fedcba9876543210' or r ->> 'n' <> 'Kid2' then raise exception 'FAIL: the new token: %', r; end if; ok := ok + 1;
  execute 'reset role';

  raise exception 'ALL PASS (% checks)', ok;
end $$;
