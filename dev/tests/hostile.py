"""Hostile input (review C1/C2): crafted student links and poisoned live messages must never run code.
Every string in the state becomes markup, every number a quote-breaking string; nothing may execute or appear as a tag."""
import json, os
from lg import *
src = open(os.path.join(HERE, "fit.py")).read()
exec(src.split("VIEWS =")[0].split("from lg import *")[1])  # blocks: one long game of every type
EVIL = '<img src=x onerror="window.__pwn=1">'
EVILN = '1" onerror="window.__pwn=1'
games = [{"id":"g_" + t, "type":t, "title":t, "block":b, "options":({"boardId":"b1"} if t == "snakes" else {})} for t, b in blocks.items()]
pack = {"id":"mia-lp9", "student":"Mia", "lp":9, "title":"Mia · LP9", "date":"2026-11-15", "updatedAt":"x", "games":games, "liveRoom":"0123456789abcdef0123456789abcdef"}
POISON = """([mode, evil, eviln]) => {
  const L = __T.LIVE, run = __T.UI.run; if (!run || !L.chan) return 'no run';
  const walk = v => Array.isArray(v) ? (v.length ? v.map(walk) : [evil]) : v && typeof v === 'object' ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, walk(x)])) : typeof v === 'string' ? evil : typeof v === 'number' ? (mode === 'num' ? eviln : v) : v;
  const st = walk(JSON.parse(JSON.stringify(run.st))); st._rev = (run.st._rev || 0) + 50;
  L.chan.send({ type:'broadcast', event:'m', payload:{ t:'st', g:run.gameId, p:run.packId, gen:run.liveGen, t0:run.liveT0, rev:st._rev, st:st, title:evil, from:'zzzz' } });
  return 'sent';
}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = b.new_context(viewport={"width":1180, "height":820}); errs = []
    # C2: a crafted Snakes & Ladders link, opened where the teacher is signed in
    s0 = student(ctx, "https://sltimms90.github.io/lesson-games/", errs); s0.wait_for_timeout(500)
    s0.evaluate("localStorage.setItem('lessonGames.auth', 'SECRET')")
    code = s0.evaluate("""(async () => __T.packData({ v:20261113, p:'x', g:{ id:'g1', type:'snakes', title:'Race', block:'Mia\\nTeacher', options:{ boardId:'evil' } },
        x:{ board:{ id:'evil', img:'x" onerror="window.__pwn=localStorage.getItem(\\'lessonGames.auth\\')', w:600, h:600, rows:10, cols:10 }, tokens:{ Mia:'y" onerror="window.__pwn=2' } } }))()""")
    s0.goto("https://sltimms90.github.io/lesson-games/#s=" + code); s0.wait_for_timeout(600)
    if s0.locator("[data-a=s-start]").count(): s0.click("[data-a=s-start]"); s0.wait_for_timeout(800)
    check(s0.evaluate("window.__pwn") is None, "crafted board/token picture addresses don't run code (%s)" % s0.evaluate("window.__pwn"))
    check(s0.locator("img[src='x'], img[src='y']").count() == 0, "foreign picture addresses are dropped")
    s0.close()
    # C1: poisoned live state, every game type, both kinds of poison
    t = teacher(ctx, seed_db([pack]), errs); go_lesson(t, "Mia · LP9"); t.wait_for_timeout(300)
    t.click("#clsBar [data-a=clink]"); t.wait_for_selector("#slinkUrl"); url = t.input_value("#slinkUrl"); t.click("[data-a=clink-close]")
    s = student(ctx, url, errs); s.wait_for_timeout(900)
    for g in games:
        t.click("[data-a=play][data-g=%s]" % g["id"]); t.wait_for_timeout(300)
        if t.evaluate("__T.UI.view") != "play": check(False, "%s didn't start" % g["type"]); continue
        s.wait_for_function("() => __T.UI.run && __T.UI.run.gameId === '%s'" % g["id"], timeout=6000); t.wait_for_timeout(300)
        for mode in ("str", "num"):
            r = s.evaluate(POISON, [mode, EVIL, EVILN]); t.wait_for_timeout(500)
            pwn = t.evaluate("window.__pwn"); tags = t.locator("#app img[src='x']").count()
            check(pwn is None and tags == 0 and t.evaluate("__T.UI.view") == "play", "%s (%s poison, %s): teacher safe" % (g["type"], mode, r))
        t.click("[data-a=finish-ask]"); t.click("[data-a=discard]"); t.wait_for_timeout(400)
    # Spelling Test go-to (18 Dec): a whole word number in range, from the teacher's screen, nothing else in the message.
    t.click("[data-a=play][data-g=g_spelling]"); s.wait_for_function("() => __T.UI.run && __T.UI.run.gameId === 'g_spelling'", timeout=6000); t.wait_for_timeout(500)
    GSEND = """(over) => { const run = __T.UI.run, L = __T.LIVE; const m = Object.assign({ t:'goto', g:run.gameId, gen:run.liveGen, i:1, from:'zzzz', r:'t' }, over);
      Object.keys(m).forEach(k => { if (m[k] === '__drop') delete m[k]; }); L.chan.send({ type:'broadcast', event:'m', payload:m }); return 'sent'; }"""
    def s_pos(): return s.evaluate("() => [__T.UI.run.st.i, __T.UI.run.st.phase, __T.UI.run.st.log.length]")
    p0 = s_pos()
    for over, what in (({"i":"1"}, "text"), ({"i":EVIL}, "markup"), ({"i":3}, "out of range (3 words)"), ({"i":-1}, "negative"), ({"i":1.5}, "not whole"),
                       ({"i":1e9}, "huge"), ({"i":None}, "null"), ({"i":[1]}, "a list"), ({"i":"__drop"}, "no number"), ({"w":"responsibility"}, "word text with it"),
                       ({"st":{"i":1}}, "a state with it"), ({"r":"s"}, "sent as a student"), ({"r":"__drop"}, "no side"), ({"gen":"other"}, "another game number"),
                       ({"g":"g_hangman"}, "another game"), ({"g":EVIL}, "a bad id")):
        t.evaluate(GSEND, over); s.wait_for_timeout(250)
        check(s_pos() == p0 and s.evaluate("window.__pwn") is None, "spelling go-to %s: dropped by the student's page %s" % (what, s_pos()))
    t.evaluate(GSEND, {}); s.wait_for_timeout(400)
    check(s_pos()[0] == 1, "spelling go-to: a good one (word 2) is taken %s" % s_pos())
    # from the student's page to the teacher's screen: never taken, whatever side it claims
    t0 = t.evaluate("() => [__T.UI.run.st.i, __T.UI.run.st.log.length]")
    for over in ({"i":0, "r":"s"}, {"i":0, "r":"t"}, {"i":2}):
        s.evaluate(GSEND, over); t.wait_for_timeout(300)
    t.wait_for_timeout(300)
    check(t.evaluate("() => [__T.UI.run.st.i, __T.UI.run.st.log.length]") == t0 and s_pos()[0] == 1, "spelling go-to sent from the student's page: the teacher's screen ignores it, and so does the student's own page")
    t.click("[data-a=finish-ask]"); t.click("[data-a=discard]"); t.wait_for_timeout(400)
    # Tower Defence, the other way: the teacher's fields arriving at the student's screen. Coins only as whole numbers
    # within the cap, each grant once; nothing else of the student's game is taken; a wrong kind drops the message.
    t.click("[data-a=play][data-g=g_td]"); s.wait_for_function("() => __T.UI.run && __T.UI.run.gameId === 'g_td'", timeout=6000); t.wait_for_timeout(400)
    if s.locator("[data-a=td-go]").count(): s.click("[data-a=td-go]"); t.wait_for_timeout(500)
    TSEND = """([over, evil]) => { const run = __T.UI.run, L = __T.LIVE, st = JSON.parse(JSON.stringify(run.st)); Object.assign(st, over);
      if (st.ch === 'EVIL') st.ch = { q: evil, w: evil };
      L.chan.send({ type:'broadcast', event:'m', payload:{ t:'st', g:run.gameId, p:run.packId, gen:run.liveGen, t0:run.liveT0, rev:(run.st._rev || 0) + 100, st:st, title:'x', from:'zzzz', r:'t' } }); return 'sent'; }"""
    ss = s.evaluate("JSON.parse(JSON.stringify(__T.UI.run.st))"); c0 = ss["coins"]
    bad = [{"id":"a1", "n":"50"}, {"id":"a2", "n":1e9}, {"id":"a3", "n":-1e9}, {"id":"a3b", "n":10000}, {"id":"a3c", "n":-10000}, {"id":"a3d", "n":float("inf")}, {"id":EVIL, "n":5}, {"id":"a4", "n":2.5}, {"id":"a5", "n":None}, {"id":"a6", "n":0}, {"n":30}, "50", 7, {"id":"ok1", "n":25}]
    t.evaluate(TSEND, [{"grants":bad, "coins":999999, "lives":1, "wave":19, "towers":[{"k":"sniper", "lv":3, "spent":0}] * 3, "pz":EVIL, "ch":"EVIL"}, EVIL]); s.wait_for_timeout(600)
    s2 = s.evaluate("JSON.parse(JSON.stringify(__T.UI.run.st))")
    check(s2["coins"] == c0 + 25 and s2["lives"] == ss["lives"] and s2["wave"] == ss["wave"] and s2["towers"] == ss["towers"] and s2["pz"] == ss["pz"], "td: from the teacher, only the one good grant (+25) counts; the student's coins, lives, wave, towers aren't taken (%d → %d)" % (c0, s2["coins"]))
    check(s.evaluate("window.__pwn") is None and s.locator("#app img[src='x']").count() == 0 and s.locator(".chov").count() == 1, "td: a poisoned challenge prompt shows as text, runs nothing")
    t.evaluate(TSEND, [{"grants":[{"id":"ok1", "n":25}, {"id":"ok2", "n":200}, {"id":"ok3", "n":10001}], "ch":None}, EVIL]); s.wait_for_timeout(500)
    check(s.evaluate("__T.UI.run.st.coins") == c0 + 25 + 200, "td: a grant comes once; 9999 is the cap (10001 is dropped)")
    # the score pad's take-away and set-to: negative grants, never below 0 coins
    t.evaluate(TSEND, [{"grants":[{"id":"ok1", "n":25}, {"id":"ok2", "n":200}, {"id":"neg1", "n":-25}], "ch":None}, EVIL]); s.wait_for_timeout(500)
    check(s.evaluate("__T.UI.run.st.coins") == c0 + 200, "td: a take-away grant (−25) counts once")
    t.evaluate(TSEND, [{"grants":[{"id":"ok1", "n":25}, {"id":"ok2", "n":200}, {"id":"neg1", "n":-25}, {"id":"neg2", "n":-9999}], "ch":None}, EVIL]); s.wait_for_timeout(500)
    check(s.evaluate("__T.UI.run.st.coins") == 0, "td: taking away more than they have stops at 0 coins")
    t.evaluate(TSEND, [{"grants":[{"id":"ok1", "n":25}, {"id":"ok2", "n":200}, {"id":"neg1", "n":-25}, {"id":"neg2", "n":-9999}, {"id":"back", "n":c0 + 225}], "ch":None}, EVIL]); s.wait_for_timeout(500)
    for over in ({"tlock":"yes"}, {"limit":EVILN}, {"auto":1}, {"uReq":"9"}, {"bonus":[1]}):
        t.evaluate(TSEND, [dict(over, grants=[{"id":"x" + str(abs(hash(json.dumps(over))) % 9999), "n":100}]), EVIL]); s.wait_for_timeout(350)
    s3 = s.evaluate("JSON.parse(JSON.stringify(__T.UI.run.st))")
    check(s3["coins"] == c0 + 225 and s3["tlock"] is False and s3["limit"] == 0, "td: a teacher's field of the wrong kind drops the whole message (no lock, no limit, no coins)")
    t.evaluate(TSEND, [{"uReq":1e9}, EVIL]); s.wait_for_timeout(400)
    check(s.evaluate("__T.UI.view") == "play" and s.evaluate("window.__pwn") is None, "td: a huge undo request doesn't hang the student's screen")
    # …and the student's side of the cards arriving at the teacher's status screen: shown from fixed text, numbers in range
    s.evaluate("() => { const r = __T.UI.run; r.st.tlock = false; r.st.card = null; r.st.cards = true; }")
    SSEND = """([card, log, evil]) => { const run = __T.UI.run, L = __T.LIVE, st = JSON.parse(JSON.stringify(run.st)); st.card = card; st.cardLog = log;
      L.chan.send({ type:'broadcast', event:'m', payload:{ t:'st', g:run.gameId, p:run.packId, gen:run.liveGen, t0:run.liveT0, rev:(run.st._rev || 0) + 500, st:st, title:'x', from:'zzzz', r:'s' } }); return 'sent'; }"""
    bc = {"g":{"k":"coins", "good":True, "n":1e12, "kk":EVIL, "lv":99, "s":-5}, "b":{"k":"lose", "good":False, "n":EVIL, "kk":"sniper", "lv":3, "s":2}, "step":"done", "gl":EVIL, "took":"L"}
    for card, log in ((bc, []), ({"g":{"k":"constructor", "good":True}, "b":{"k":"__proto__"}, "step":"done", "took":"R"}, [{"k":"toString"}, {"skip":EVIL}, {"k":"coins", "n":1e15}]), ({"g":{"k":"tax", "good":True}, "b":{"k":"coins", "good":False}, "step":"pick"}, [EVIL, 5])):
        s.evaluate(SSEND, [card, log, EVIL]); t.wait_for_timeout(500)
        check(t.evaluate("window.__pwn") is None and t.locator("#app img[src='x']").count() == 0 and t.evaluate("__T.UI.view") == "play", "td: poisoned cards from the student's screen: teacher safe (%s)" % t.inner_text(".td-stline")[:80])
    # enemy dots for the teacher's still map (5 Dec): numbers in range, at most 40, anything else dropped
    ESEND = """([eo, evil]) => { const run = __T.UI.run, L = __T.LIVE, st = JSON.parse(JSON.stringify(run.st)); st.card = null; st.phase = 'wave'; st.eo = eo;
      L.chan.send({ type:'broadcast', event:'m', payload:{ t:'st', g:run.gameId, p:run.packId, gen:run.liveGen, t0:run.liveT0, rev:(run.st._rev || 0) + 900, st:st, title:'x', from:'zzzz', r:'s' } }); return 'sent'; }"""
    s.evaluate(ESEND, [[[1, 3.333]] * 100, EVIL]); t.wait_for_timeout(500)
    got = t.evaluate("__T.UI.run.st.eo || []")
    check(len(got) == 40 and got[0] == [1, 3.3], "td: 100 enemy dots from the student's screen: the first 40 kept, rounded (%d, %s)" % (len(got), got[:1]))
    for eo in ([[1, 3.333]] * 5000, [[9, 1e9], [-4, -7], [1.5, 2.26]], [EVIL, [EVIL, 2], [1, EVIL], {"0":1, "1":2}, [1], [1, 2, 3], None, [2, 4]]):
        s.evaluate(ESEND, [eo, EVIL]); t.wait_for_timeout(500)
        got = t.evaluate("__T.UI.run.st.eo || []")
        ok = len(got) <= 40 and all(isinstance(e, list) and len(e) == 2 and e[0] in (0, 1, 2, 3) and 0 <= e[1] <= 60 for e in got)
        check(ok and t.evaluate("window.__pwn") is None and t.locator("#app img[src='x']").count() == 0 and t.evaluate("__T.UI.view") == "play", "td: poisoned enemy dots from the student's screen: at most 40, kinds 0–3, distances 0–60, teacher safe (%d kept: %s)" % (len(got), got[:3]))
    t.click("[data-a=finish-ask]"); t.click("[data-a=discard]"); t.wait_for_timeout(400)
    # Re-check 1: state for a game that is NOT on screen (teacher on the lesson page). One number at a time, or an
    # extra list item, becomes an attribute-breaking string. Nothing may land in the page and the game must not open.
    ATTR = '1" xssattr="1" x="'
    OFF = """([st, gid, pid, attr, path]) => {
      const L = __T.LIVE; if (!L.chan) return 'no chan';
      const o = JSON.parse(st); let c = o; for (let i = 0; i < path.length - 1; i++) c = c[path[i]];
      const k = path[path.length - 1]; if (k === '+') c.push(attr); else c[k] = attr;
      L.chan.send({ type:'broadcast', event:'m', payload:{ t:'st', g:gid, p:pid, gen:'gen' + Math.random().toString(36).slice(2, 8), t0:Date.now() + 1e6, rev:3, st:o, title:'x', from:'zzzz' } });
      return 'sent';
    }"""
    def num_paths(v, path=(), out=None):
        out = [] if out is None else out
        if isinstance(v, bool): return out
        if isinstance(v, (int, float)): out.append(list(path))
        elif isinstance(v, list):
            if v and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in v): out.append(list(path) + ["+"])
            for i, x in enumerate(v): num_paths(x, path + (i,), out)
        elif isinstance(v, dict):
            for k, x in v.items():
                if not k.startswith("_"): num_paths(x, path + (k,), out)
        return out
    import json
    t.click("[data-a=backlesson]") if t.locator("[data-a=backlesson]").count() else None
    sent = 0
    for g in games:
        t.click("[data-a=play][data-g=%s]" % g["id"]); t.wait_for_timeout(300)
        if t.evaluate("__T.UI.view") != "play": check(False, "%s didn't start" % g["type"]); continue
        st = t.evaluate("JSON.stringify(__T.UI.run.st)")
        t.click("[data-a=finish-ask]"); t.click("[data-a=discard]"); t.wait_for_timeout(300)
        paths = num_paths(json.loads(st)); paths = paths[:5] + paths[-3:] if len(paths) > 8 else paths
        bad = []
        for path in paths:
            s.evaluate(OFF, [st, g["id"], pack["id"], ATTR, path]); t.wait_for_timeout(180); sent += 1
            if t.locator("[xssattr]").count() or t.evaluate("window.__pwn") is not None: bad.append(path)
            if t.evaluate("__T.UI.view") == "play": bad.append(("opened", path)); t.click("[data-a=finish-ask]"); t.click("[data-a=discard]"); t.wait_for_timeout(300)
        check(not bad and t.locator("[xssattr]").count() == 0, "%s: %d poisoned numbers for a game not on screen are dropped %s" % (g["type"], len(paths), bad[:3]))
    print("sent %d off-screen poisons" % sent)
    check(not [e for e in errs if "pwn" in e], "no errors from the poison %s" % errs[:3])
    # (19 Dec audit) three views that put a state value or a name into markup without esc(): the Quiz bonus cards' positions,
    # Match up · sort's indices, Typhoon's swapped message (the student's name). Poisoned state drawn straight on the teacher's screen.
    import lg
    lg.APP = lg.APP.replace("window.__T={", "window.__T={render:function(){render()},", 1)
    c19 = b.new_context(viewport={"width":1180, "height":820}); e19 = []
    g19 = [{"id":"q1", "type":"quiz", "title":"Quiz", "block":"2+2?\n*4\n5\n\n3+3?\n*6\n7", "options":{}},
           {"id":"m1", "type":"match", "title":"Sort", "block":"Animals: cat, dog\nFood: rice, bread", "options":{"mode":"sort"}},
           {"id":"y1", "type":"typhoon", "title":"Typhoon", "block":"", "options":{"size":3, "grid":[{"t":x, "m":""} for x in ["10", "20", "T", "x2", "50", "5", "25", "30", "40"]]}}]
    t19 = teacher(c19, seed_db([{"id":"ev-lp1", "student":EVIL, "lp":1, "title":"Ev · LP1", "date":"2026-11-15", "updatedAt":"x", "games":g19}]), e19)
    go_lesson(t19, "Ev · LP1", who="img src=x"); t19.wait_for_timeout(300)
    if t19.evaluate("__T.UI.view") == "sheet": t19.click("[data-a=nav-games]"); t19.wait_for_timeout(300)
    def poison19(gid, js, label):
        t19.evaluate("() => { window.__pwn = null; }")
        if t19.evaluate("__T.UI.view") == "play": t19.click("[data-a=lesson]"); t19.wait_for_timeout(300)
        t19.click("[data-a=play][data-g=%s]" % gid); t19.wait_for_timeout(300)
        t19.evaluate("([evil, eviln]) => { const s = __T.UI.run.st; " + js + "; __T.render(); }", [EVIL, EVILN]); t19.wait_for_timeout(400)
        check(t19.evaluate("window.__pwn") is None and t19.locator("[onerror]").count() == 0, "%s: poisoned values stay text" % label)
    poison19("q1", "s.phase = 'bonus'; s.bonus = { cards:[{v:10},{v:-5},{v:20},{v:5},{v:15},{v:-10}], pos:[eviln, eviln, eviln, eviln, eviln, eviln], stage:'pick', picked:null, revealed:false, n:1 }", "Quiz bonus card positions")
    poison19("m1", "s.tiles = [eviln].concat(s.tiles); s.use = [eviln].concat(s.use); s.items[eviln] = { f:'x', g:0 }; s.place[eviln] = 0", "Match up · sort indices")
    poison19("y1", "s.swapped = true; s.unlocked = false", "Typhoon swapped: the student's name")
    check(not [e for e in e19 if "pwn" in e], "no errors from the poison %s" % e19[:3])
    c19.close()
    # (22 Dec) the iPad seat. Poisoned messages FROM the seat, every game type; the seat trying to move itself or read the
    # seats table; a poisoned seat_follow answer; the old token after Make a new link.
    c20 = b.new_context(viewport={"width":1180, "height":820}); e20 = []
    t20 = teacher(c20, seed_db([pack]), e20); t20.wait_for_selector("#stuSec", timeout=8000)
    seat = make_seat(t20); tok = seat.split("#i=")[-1]
    go_lesson(t20, "Mia · LP9"); t20.wait_for_timeout(300)
    if t20.evaluate("__T.UI.view") == "sheet": t20.click("[data-a=nav-games]"); t20.wait_for_timeout(300)
    s20 = seat_device(c20, seat, e20)
    s20.wait_for_function("r => __T.LIVE.room === r && __T.LIVE.chan", arg=pack["liveRoom"], timeout=8000); t20.wait_for_timeout(400)
    for g in games:
        t20.click("[data-a=play][data-g=%s]" % g["id"]); t20.wait_for_timeout(300)
        if t20.evaluate("__T.UI.view") != "play": check(False, "seat: %s didn't start" % g["type"]); continue
        s20.wait_for_function("() => __T.UI.run && __T.UI.run.gameId === '%s'" % g["id"], timeout=6000); t20.wait_for_timeout(300)
        for mode in ("str", "num"):
            r = s20.evaluate(POISON, [mode, EVIL, EVILN]); t20.wait_for_timeout(400)
            check(t20.evaluate("window.__pwn") is None and t20.locator("#app img[src='x']").count() == 0 and t20.evaluate("__T.UI.view") == "play", "seat: %s (%s poison from the seat, %s): teacher safe" % (g["type"], mode, r))
        t20.click("[data-a=finish-ask]"); t20.click("[data-a=discard]"); t20.wait_for_timeout(300)
    # the seat moving itself / reading the table: it has no sign-in, and the table is teacher only
    row0 = t20.evaluate("JSON.stringify(__MOCK.db.seats)")
    tries = s20.evaluate("""async () => { const c = window.supabase.createClient('u', 'k'), out = [];
      out.push((await c.from('seats').update({ room:'ffffffffffffffffffffffffffffffff', pack_id:'other-lp1' }).eq('id', 'ipad')).error ? 'refused' : 'ok');
      out.push((await c.from('seats').upsert({ id:'ipad', token:'A'.repeat(43), room:'f'.repeat(32) })).error ? 'refused' : 'ok');
      out.push((await c.from('seats').select('id,token')).error ? 'refused' : 'ok');
      out.push((await c.from('packs').select('id,data')).error ? 'refused' : 'ok');
      out.push((await c.rpc('seat_follow', { p_token:'B'.repeat(43) })).error ? 'refused' : 'ok');
      out.push((await c.rpc('seat_follow', { p_token:"' or 1=1 --" })).error ? 'refused' : 'ok');
      return out; }""")
    t20.wait_for_timeout(400)
    check(tries == ["refused"] * 6 and t20.evaluate("JSON.stringify(__MOCK.db.seats)") == row0, "the seat can't move itself, change its token, read the seats table or lessons, or follow another token: %s" % tries)
    # a poisoned answer (as if the row held markup): text only; a room that isn't 32 hex characters is never joined
    s20.evaluate("([evil, eviln]) => { const r = __MOCK.db.seats.ipad; r.n = evil; r.room = eviln; r.k = evil; }", [EVIL, EVILN]); s20.wait_for_timeout(3800)
    check(s20.evaluate("window.__pwn") is None and s20.locator("#app img[src='x']").count() == 0 and s20.evaluate("__T.LIVE.room") is None, "a poisoned seat_follow answer: the name stays text, a bad room is never joined")
    s20.evaluate("() => { const r = __MOCK.db.seats.ipad; r.n = 'Mia'; r.k = ''; r.room = '%s'; }" % pack["liveRoom"])
    s20.wait_for_function("r => __T.LIVE.room === r", arg=pack["liveRoom"], timeout=6000)
    # Make a new link: the old token stops, also on the page that has it open; it can't reach the room any more
    t20.click("[data-a=home]"); t20.wait_for_timeout(200); t20.click("[data-a=seat-open]"); t20.click("[data-a=seat-new]"); t20.click("[data-a=seat-new-go]"); t20.wait_for_timeout(500); t20.click("[data-a=seat-close]")
    s20.wait_for_function("document.body.innerText.includes('replaced by a newer one')", timeout=6000)
    check(s20.evaluate("__T.LIVE.room") is None and s20.evaluate("__T.LIVE.chan") is None, "old token after Make a new link: refused, out of the room")
    r = s20.evaluate("async t => { const c = window.supabase.createClient('u', 'k'); return (await c.rpc('seat_follow', { p_token:t })).error ? 'refused' : 'ok'; }", tok)
    check(r == "refused", "the old token asked directly: refused")
    check(not e20, "no page errors (seat) %s" % e20[:3])
    c20.close()
    # "Show it" slides (30 Dec): the student's screen takes a slide only from the teacher's side, only its known parts, as text.
    ctxs = b.new_context(viewport={"width":1180, "height":820}); es = []; X = EVIL
    evil_slides = [{"id":"s1", "layout":"grammar", "title":X, "say":[X, "SAYSECRET"], "part":X, "examples":[X, "**" + X + "**"], "moves":[X + " → " + X, X], "right":X, "wrong":X, "zh":{"zh":X, "en":X}, "edge":{"watch":{"right":X, "wrong":X}, "real":X, "test":X}},
      {"id":"s2", "layout":"word", "title":X, "word":X, "stress":X, "sentence":X, "img":{"url":'https://pics.example.org/a.jpg" onerror="window.__pwn=1', "search":X, "source":"SOURCESECRET " + X}},
      {"id":"s3", "layout":"word", "title":"js", "word":"cat", "img":{"url":"javascript:window.__pwn=1", "search":"cat"}},
      {"id":"s4", "layout":"sound", "title":X, "letters":X, "words":[X, "boat"]},
      {"id":"s5", "layout":"topic", "title":X, "ask":X, "story":[X, X], "clip":{"url":'https://www.youtube.com/watch?v=jNQXAC9IVRw"onload="window.__pwn=1', "start":X, "end":X}},
      {"id":"s6", "layout":"skill", "title":X, "why":X, "turn":[X, X], "tip":X},
      {"id":"s7", "layout":X, "title":X, "page":X, "edge":{"real":X}}, {"id":X, "layout":"word", "word":"x"}, X, None, 5, [X], {"id":"s8"}]
    ts = teacher(ctxs, seed_db([dict(pack, slides=evil_slides, runsheet={"student":"Mia", "lp":9, "blocks":[{"label":"1 A", "mins":5, "lines":[{"type":"cue", "label":"1A x", "slide":"s1"}, {"type":"cue", "label":"1B y", "slide":X}]}]})]), es); go_lesson(ts, "Mia · LP9"); ts.wait_for_timeout(300)
    check(ts.locator("#app img[src='x']").count() == 0 and ts.evaluate("window.__pwn") is None and ts.locator(".rs [data-a=sw-open]").count() == 1, "a run sheet pointing at slides full of markup: text, one Show button"); ts.click("[data-a=nav-games]"); ts.wait_for_timeout(200)
    check(ts.locator("#app img[src='x']").count() == 0 and ts.evaluate("window.__pwn") is None and ts.locator("#slSec [data-a=sw-open]").count() == 8, "slides full of markup: the lesson page shows text, junk entries are dropped (%d slides)" % ts.locator("#slSec [data-a=sw-open]").count())
    ts.evaluate("() => { document.getElementById('slAll').open = true; }"); ts.wait_for_timeout(60)   # the slides are folded away at first
    ts.click("#clsBar [data-a=clink]"); ts.wait_for_selector("#slinkUrl"); us = ts.input_value("#slinkUrl"); ts.click("[data-a=clink-close]")
    ss = student(ctxs, us, es); ss.wait_for_timeout(900)
    BADTAG = """() => [...document.querySelectorAll('#app img, #app iframe, #app a')].filter(e => !/^(https:|#|$)/.test(e.getAttribute('src') || e.getAttribute('href') || '')).length + [...document.querySelectorAll('#app *')].filter(e => e.hasAttribute('onerror') || e.hasAttribute('onload')).length"""
    for i in range(1, 9):
        ts.click("#slSec [data-id=s%d]" % i); ts.wait_for_timeout(250)
        for _ in range(9 if i in (1, 5) else 4): ts.keyboard.press("ArrowRight") if i in (1, 5) and ts.evaluate("__T.UI.sl.id") == "s%d" % i else None; ts.wait_for_timeout(30)
        ss.wait_for_timeout(250); r = [(q.evaluate("window.__pwn"), q.evaluate(BADTAG)) for q in (ts, ss)]
        check(r == [(None, 0)] * 2 and ss.evaluate("__T.UI.view") == "show" and "SECRET" not in ss.content(), "slide s%d full of markup: plain text on both screens, nothing of the teacher's on hers %s" % (i, r))
        ts.click("[data-a=sw-close]"); ts.wait_for_timeout(250)
    # messages: one wrong thing at a time (the good one, last, is taken: so the refusals mean something)
    MSG = """over => { const L = __T.LIVE, m = Object.assign({ t:'sl', p:'mia-lp9', gen:'gen' + Math.random().toString(36).slice(2, 8), t0:Date.now() + 1000, rev:3, k:'bright', step:0, s:{ id:'s1', layout:'word', title:'T', word:'castle' }, from:'zzzz', r:'t' }, over);
      Object.keys(m).forEach(k => { if (m[k] === '__drop') delete m[k]; }); if (!L.chan) return 'no channel'; L.chan.send({ type:'broadcast', event:'m', payload:m }); return 'sent'; }"""
    waiting = ss.evaluate("__T.UI.view")
    for over, what in (({"r":"s"}, "sent as a student"), ({"r":"__drop"}, "no side"), ({"say":["SAYSECRET"]}, "a teacher line beside it"), ({"p":X}, "a bad lesson id"), ({"gen":X}, "a bad number for the showing"), ({"t0":"1"}, "a time that is text"),
                       ({"rev":X}, "a count that is markup"), ({"step":-1}, "a negative tap"), ({"step":1.5}, "half a tap"), ({"step":"2"}, "a tap that is text"), ({"step":1e9}, "a huge tap"), ({"step":"__drop"}, "no tap"), ({"s":X}, "a slide that is markup"),
                       ({"s":None}, "no slide"), ({"s":[1]}, "a list for a slide"), ({"s":{"id":X, "layout":"word"}}, "a bad slide id"), ({"off":"yes"}, "a close that isn't one"), ({"from":5}, "no sender")):
        r = ts.evaluate(MSG, over); ss.wait_for_timeout(150)
        check(r == "sent" and ss.evaluate("__T.UI.view") == waiting and ss.evaluate("window.__pwn") is None, "slide message, %s: dropped by the student's page (%s)" % (what, r))
    ts.evaluate(MSG, {}); ss.wait_for_timeout(400); check(ss.evaluate("__T.UI.view") == "show" and "castle" in ss.inner_text("#app"), "slide message, a good one: taken")
    ts.evaluate(MSG, {"t0":int(__import__("time").time() * 1000) + 60000, "k":X, "s":{"id":"s1", "layout":"topic", "title":X, "ask":X, "story":[X, {"a":X}, 5], "say":["SAYSECRET"], "source":"SOURCESECRET", "search":"SEARCHSECRET", "clip":{"yt":'x" onload="window.__pwn=1', "url":"javascript:window.__pwn=1", "start":EVILN, "end":EVILN}, "img":'data:text/html,<script>window.__pwn=1</script>', "edge":{"real":X, "key":"SAYSECRET"}}, "step":3}); ss.wait_for_timeout(500)
    check(ss.evaluate("__T.UI.view") == "show" and ss.evaluate("window.__pwn") is None and ss.evaluate(BADTAG) == 0 and "SECRET" not in ss.evaluate("JSON.stringify(__T.UI) + document.documentElement.outerHTML + JSON.stringify(Object.assign({}, localStorage, sessionStorage))"),
          "a poisoned slide with teacher lines in it: text only, and the teacher's lines are dropped again on arrival, not kept anywhere")
    v0 = ts.evaluate("[__T.UI.view, __T.UI.packId]"); r0 = ts.evaluate("JSON.stringify(__MOCK.db.results)")
    for over in ({}, {"r":"s"}, {"off":True, "s":"__drop", "step":"__drop"}): ss.evaluate(MSG, over); ts.wait_for_timeout(200)
    check(ts.evaluate("[__T.UI.view, __T.UI.packId]") == v0 and ts.evaluate("JSON.stringify(__MOCK.db.results)") == r0, "a student's page can't open, move or close a slide on the teacher's screen, or write to the record")
    # "the picture didn't load here" (1 Jan 2027), the one slide message a student's page may send: exact, and only ever a notice
    if ts.evaluate("__T.UI.view") != "pack": ts.click("[data-a=nav-games]")
    ss.evaluate("() => { __T.UI.sl = null; __T.UI.view = 'sready'; }"); ts.click("#slSec [data-id=s4]"); ts.wait_for_timeout(300); ts.click("[data-a=sw-close]"); ts.wait_for_timeout(200)
    ts.evaluate("() => { const p = __T.PACKS.find(p => p.id === 'mia-lp9'); p.slides = [{ id:'s2', layout:'word', title:'W', word:'cat', say:['SAYSECRET'], img:{ url:'https://pics.example.org/a.jpg', search:'cat' } }, { id:'s4', layout:'sound', title:'S', letters:'a', words:['cat'] }]; }")
    for q in (ts, ss): q.route("https://pics.example.org/**", lambda r: r.fulfill(body=JPG, content_type="image/jpeg"))
    ts.click("[data-a=nav-games]") if ts.locator("[data-a=nav-games]").count() else None; ts.click("#slSec [data-id=s2]"); ss.wait_for_selector(".sw-pic img", timeout=6000); ts.wait_for_timeout(300)
    SLP = """over => { const u = __T.UI.sl, h = (x => { let h = 2166136261; for (let i = 0; i < x.length; i++) { h ^= x.charCodeAt(i); h = Math.imul(h, 16777619); } return (h >>> 0).toString(16); })('https://pics.example.org/a.jpg');
      const m = Object.assign({ t:'slp', gen:u.gen, sid:'s2', h:h, v:'bad', from:'zzzz', r:'s' }, over); Object.keys(m).forEach(k => { if (m[k] === '__drop') delete m[k]; }); __T.LIVE.chan.send({ type:'broadcast', event:'m', payload:m }); }"""
    def told(): ts.wait_for_timeout(200); return ts.locator("#slTool.warn").count()
    p0 = ts.evaluate("[__T.UI.view, __T.UI.sl.id, __T.UI.sl.step, JSON.stringify(__MOCK.db)]"); got = []
    for over in ({"v":X}, {"v":True}, {"v":"__drop"}, {"h":X}, {"h":"0"}, {"h":"__drop"}, {"h":5}, {"sid":X}, {"sid":"s4"}, {"sid":"__proto__"}, {"sid":"nope"}, {"gen":"other"}, {"gen":X}, {"r":"t"}, {"r":"__drop"}, {"from":7}, {"u":"https://evil.example/x.jpg"}, {"step":3}, {"s":{"id":"s2"}}, {"b":X}):
        ss.evaluate(SLP, over); got.append(told())
    check(got == [0] * len(got) and ts.evaluate("window.__pwn") is None, "a picture report that is wrong in any way (%d kinds) is dropped by the teacher's page %s" % (len(got), got))
    ss.evaluate(SLP, {}); g1 = told(); ss.evaluate(SLP, {"v":"ok"}); g2 = told()
    check([g1, g2] == [1, 0] and ts.evaluate("[__T.UI.view, __T.UI.sl.id, __T.UI.sl.step, JSON.stringify(__MOCK.db)]") == p0, "a right one only shows a notice: the slide, its step and everything saved stay as they were %s" % [g1, g2])
    w0 = ss.evaluate("JSON.stringify(__T.UI.sl)"); ts.evaluate(SLP, {"r":"t"}); ts.evaluate(SLP, {}); ss.wait_for_timeout(200); check(ss.evaluate("JSON.stringify(__T.UI.sl)") == w0 and ss.locator("#slTool, #slBar").count() == 0, "sent at a student's page: nothing happens")
    # the video messages (slv): the student's page may only name what its video is doing, the teacher's only say play or pause
    ts.evaluate("() => { const p = __T.PACKS.find(p => p.id === 'mia-lp9'); p.slides.push({ id:'sv', layout:'topic', title:'V', ask:'What?', clip:{ url:'https://youtu.be/jNQXAC9IVRw' } }); }")
    for q in (ts, ss): q.route("https://www.youtube-nocookie.com/**", lambda r: r.fulfill(body="<script>var log = []; onmessage = e => { const d = JSON.parse(e.data); log.push(d.func || d.event); if (d.event === 'listening') parent.postMessage(JSON.stringify({ event:'initialDelivery', info:{ playerState:5 } }), '*'); }</script>", content_type="text/html"))
    ts.click("header [data-a=sw-close]"); ts.click("#slSec [data-id=sv]"); ss.wait_for_selector(".sw iframe", timeout=6000); ts.wait_for_function("document.getElementById('slVid').innerText.includes('Ready')", timeout=6000)
    SLV = """over => { const m = Object.assign({ t:'slv', gen:__T.UI.sl.gen, sid:'sv', v:'end', from:'zzzz', r:'s' }, over); Object.keys(m).forEach(k => { if (m[k] === '__drop') delete m[k]; }); __T.LIVE.chan.send({ type:'broadcast', event:'m', payload:m }); }"""
    vt = lambda: ts.inner_text("#slVid"); v1 = vt(); d1 = ts.evaluate("JSON.stringify(__MOCK.db)"); bad = []
    for over in ({"v":X}, {"v":True}, {"v":"__drop"}, {"v":"seek"}, {"v":"constructor"}, {"sid":X}, {"sid":"s2"}, {"sid":"__drop"}, {"gen":"other"}, {"gen":X}, {"r":"t"}, {"r":"t", "v":"pause"}, {"r":"__drop"}, {"from":7}, {"url":"https://evil.example"}, {"b":X}):
        ss.evaluate(SLV, over); ts.wait_for_timeout(120); bad.append(vt() == v1)
    check(all(bad) and ts.evaluate("window.__pwn") is None, "a video report that is wrong in any way (%d kinds) changes nothing %s" % (len(bad), bad))
    ss.evaluate(SLV, {}); ts.wait_for_timeout(200); check("Finished" in vt() and ts.evaluate("JSON.stringify(__MOCK.db)") == d1, "a right one only changes the line under the video")
    fr = [f for f in ss.frames if "youtube-nocookie" in f.url][0]; l0 = fr.evaluate("log.filter(x => x !== 'listening').length")
    for over in ({"r":"s", "v":"play"}, {"r":"t", "v":"end"}, {"r":"t", "v":"play", "sid":"s2"}, {"r":"t", "v":"play", "gen":"other"}, {"r":"t", "v":"loadVideoById"}, {"r":"t", "v":"play", "args":["x"]}): ts.evaluate(SLV, over)
    ss.evaluate("() => { for (const d of ['{', 'null', '{\"event\":\"infoDelivery\",\"info\":{\"playerState\":1}}', 5]) window.postMessage(d, '*'); }"); ss.wait_for_timeout(300)
    check(fr.evaluate("log.filter(x => x !== 'listening').length") == l0 and "Finished" in vt(), "her player gets only play and pause for the slide that is up, and a message from anywhere but the player counts for nothing")
    ts.evaluate("x => { __T.PACKS.find(p => p.id === 'mia-lp9').slides.forEach(y => { y.title = x; }); }", X); ts.click("header [data-a=sw-to][data-v=sheet]"); ts.wait_for_selector("#slBar"); check(ts.evaluate("window.__pwn") is None and ts.locator("#slBar img").count() == 0 and "<img" in ts.inner_text("#slBar"), "a title full of markup is plain text in the bar")
    check(not es, "no page errors (slides) %s" % es[:3]); ctxs.close()
    # the real page, untouched: it runs under its CSP, and injected inline code is blocked
    raw = open(ROOT + "/index.html", encoding="utf-8").read()
    c = b.new_context(); pg = c.new_page(); perr = []; pg.on("pageerror", lambda e: perr.append(str(e)))
    pg.route("**/*", lambda r: r.fulfill(body=raw, content_type="text/html") if "/lesson-games/" in r.request.url and not r.request.url.endswith(".js") else (r.fulfill(body=MOCK, content_type="application/javascript") if r.request.url.endswith("supabase.js") else r.abort()))
    pg.goto("https://sltimms90.github.io/lesson-games/"); pg.wait_for_timeout(600)
    check("Ask your teacher for a game link" in pg.inner_text("#app"), "the real student page runs under its CSP")
    pg.evaluate("""document.body.insertAdjacentHTML('beforeend', '<img src="x" onerror="window.__csp=1">')"""); pg.wait_for_timeout(400)
    check(pg.evaluate("window.__csp") is None, "CSP blocks an injected onerror= handler")
    pg.goto("https://sltimms90.github.io/lesson-games/app/"); pg.wait_for_timeout(1200)
    check(pg.locator("#sbEmail").count() == 1, "the real teacher app runs under its CSP (sign-in screen)")
    check(not perr, "no errors on the real page %s" % perr[:2])
done()
