"""20 Dec (Mia, LP580): a Tower Defence played to wave 3 on the student's screen came back on the map choice on both
screens after ▶ Resume (the teacher's copy was back at the start; the cause wasn't found). Safety net: the teacher's
device keeps the furthest copy between waves and offers "Carry on from wave N" instead of a new game. Connection log:
⚙ → Copy connection log (teacher only), never on the student's page, cleared on sign-out.
The lost copy is made the way the student's screen starting the game afresh would make it (a newer game number)."""
import datetime
import lg
lg.APP = lg.APP.replace("window.__T={", "window.__T={tdStep:tdStep,saveRun:saveRun,TYPES:TYPES,llogText:llogText,llog:llog,tdBestScan:tdBestScan,signOutClear:signOutClear,get render(){return render},", 1)
from lg import *
today = datetime.date.today().isoformat()
room = "0123456789abcdef0123456789abcdef"
games = [{"id":"td1", "type":"td", "title":"Tower Defence", "block":"", "options":{}, "app":True},
         {"id":"q1", "type":"quiz", "title":"Quiz", "block":"2+2?\n*4\n5\n\n3+3?\n*6\n7", "options":{}, "app":True}]
pack = {"id":"mia-lp5", "student":"Mia", "lp":5, "title":"Mia · LP5", "date":today, "updatedAt":"x", "games":games, "liveRoom":room}
solo = {"id":"mia-lp6", "student":"Mia", "lp":6, "title":"Mia · LP6", "date":today, "updatedAt":"x", "games":[dict(games[0])]}
def st(pg): return pg.evaluate("__T.UI.run ? JSON.parse(JSON.stringify(__T.UI.run.st)) : null")
def ev(pg, js, arg=None): return pg.evaluate(js, arg)
def play_waves(pg, n):
    for _ in range(n):
        if st(pg)["pz"]: pg.click("[data-a=td-resume]"); pg.wait_for_timeout(150)
        pg.click("[data-a=td-start]"); pg.wait_for_timeout(200)
        ev(pg, "() => { const r = __T.UI.run; for (let i = 0; i < 40000 && r.st.phase === 'wave' && !r.st.pz && !r.st.ch && !r.st.tlock; i++){ r.st.lives = Math.max(r.st.lives, 15); __T.tdStep(r.st, r.sim); } __T.saveRun(); __T.render(); }"); pg.wait_for_timeout(150)
        if pg.locator("[data-a=td-skip]").count(): pg.click("[data-a=td-skip]"); pg.wait_for_timeout(100)
def to_games(t):
    if ev(t, "__T.UI.view") == "sheet": t.click("[data-a=nav-games]"); t.wait_for_timeout(300)
# the teacher's left copy goes back to the map choice as a newer game (what the student's screen restarting would send)
LOSE = """k => { const u = __T.UI.run, r = (__T.UI.parked || {})[k] || (u && u.packId + '|' + u.gameId === k ? u : null), p = __T.PACKS.find(x => x.id === k.split('|')[0]), g = p.games.find(x => x.id === k.split('|')[1]);
  const fresh = __T.TYPES.td.start(Object.assign({}, g, { options:Object.assign({}, __T.TYPES.td.defaults(p), g.options) }), p);
  r.st = fresh; r.st._rev = 0; if (r.liveGen) { r.liveGen = 'lost' + Date.now().toString(36); r.liveT0 = Date.now(); delete __T.LIVE.last[g.id]; } __T.saveRun(); }"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    # ---- 1. live, class link: Mia plays 3 waves; ‹, a Quiz finished in between; the copy here is lost; ▶ Resume
    ctx = b.new_context(viewport={"width":1180, "height":820}); errs = []
    t = teacher(ctx, seed_db([pack, solo]), errs); go_lesson(t, "Mia · LP5"); t.wait_for_timeout(500); to_games(t)
    t.click("#clsBar [data-a=clink]"); t.wait_for_selector("#slinkUrl"); url = t.input_value("#slinkUrl"); t.click("[data-a=clink-close]")
    s = student(ctx, url, errs); s.wait_for_timeout(1500)
    menu_click(t, "[data-a=play][data-g=td1]"); s.wait_for_selector(".td-setup", timeout=6000); s.click("[data-a=td-go]"); s.wait_for_selector("#tdCv")
    play_waves(s, 3); t.wait_for_timeout(1000)
    check(st(t)["cleared"] == 3, "Mia's 3 waves reach the teacher's copy")
    t.click("header [data-a=lesson]"); t.wait_for_timeout(500); to_games(t)
    menu_click(t, "[data-a=play][data-g=q1]"); t.wait_for_timeout(1500)
    t.click("header [data-a=finish-ask]"); t.wait_for_timeout(300); t.click("[data-a=finish]"); t.wait_for_timeout(1200)
    if t.locator("[data-a=backlesson]").count(): t.click("[data-a=backlesson]"); t.wait_for_timeout(500)
    to_games(t)
    ev(t, LOSE, "mia-lp5|td1"); t.wait_for_timeout(200)
    t.click("[data-a=play-resume][data-k='mia-lp5|td1']"); t.wait_for_timeout(1500)
    txt = t.inner_text("#app") if t.locator(".td-best").count() else ""
    check("Mia had cleared 3 waves" in txt and t.locator("[data-a=td-best][data-v=use]").inner_text().strip() == "Carry on from wave 4" and t.locator(".td-status, .td-mapbtn, .td-lost").count() == 0,
          "▶ Resume on a lost copy: “Mia had cleared 3 waves” · Carry on from wave 4 · Start a new game, not the map choice (%r)" % txt.replace("\n", " ")[:140])
    t.click("[data-a=td-best][data-v=use]"); s.wait_for_timeout(1500); t.wait_for_timeout(300)
    check(st(t)["phase"] == "build" and st(t)["cleared"] == 3 and t.locator(".td-best").count() == 0, "Carry on: the teacher's copy is at wave 3 cleared again")
    check(s.locator("#tdCv").count() == 1 and st(s)["cleared"] == 3 and st(s)["phase"] == "build", "…and Mia's screen gets it (cleared %s)" % (st(s) or {}).get("cleared"))
    check(ev(t, "__T.UI.run.liveGen") == ev(s, "__T.UI.run.liveGen"), "…both screens on the same game number")
    play_waves(s, 1); t.wait_for_timeout(900)
    check(st(t)["cleared"] == 4, "Mia plays on: wave 4 reaches the teacher (cleared %s)" % st(t)["cleared"])
    # Start a new game instead
    t.click("header [data-a=lesson]"); t.wait_for_timeout(400); to_games(t)
    ev(t, LOSE, "mia-lp5|td1"); t.click("[data-a=play-resume][data-k='mia-lp5|td1']"); t.wait_for_timeout(1200)
    check("had cleared 4 waves" in t.inner_text("#app"), "the furthest copy is kept up to date (4 waves)")
    t.click("[data-a=td-best][data-v=new]"); t.wait_for_timeout(800)
    check(t.locator(".td-best").count() == 0 and st(t)["phase"] == "setup", "Start a new game: the offer goes, the game stays on the map choice")
    # the log
    t.click("header [data-a=settings]"); t.wait_for_timeout(200)
    check(t.locator(".setpop [data-a=llog-copy]").count() == 1, "⚙ on the teacher's side: Copy connection log")
    t.click(".setpop [data-a=llog-copy]"); t.wait_for_timeout(300)
    if t.locator(".setpop").count(): t.click(".setpop [data-a=settings]")
    lt = ev(t, "__T.llogText()")
    need = ["| start |", "| park |", "| resume |", "| take |", "| best |", "| best-use |", "| best-no |", "| peers |", "| chan |"]
    check(all(x in lt for x in need) and "td:td1" in lt and "Mia" not in lt, "the log has start, park, resume, take, best, carry on / new game, peers and channel lines, no names %s" % [x for x in need if x not in lt])
    # (same browser as the teacher here, so the same storage: Mia's page is asked to write and must not)
    wrote = ev(s, """() => { const a = localStorage.getItem('lessonGames.liveLog.v1'), b = localStorage.getItem('lessonGames.tdBest.v1');
        __T.llog('student-test', __T.UI.run, 'x'); __T.tdBestScan(); __T.saveRun();
        return localStorage.getItem('lessonGames.liveLog.v1') !== a || localStorage.getItem('lessonGames.tdBest.v1') !== b; }""")
    check(not wrote and "student-test" not in ev(t, "__T.llogText()"), "Mia's page writes nothing to the log or the safety net")
    check(s.locator("[data-a=llog-copy], [data-a=td-best]").count() == 0 and "td-best" not in ev(s, "document.getElementById('app').innerHTML") and "llog-copy" not in ev(s, "document.getElementById('app').innerHTML"), "no log button or carry-on offer on Mia's screen")
    # sign-out clears both
    ev(t, "() => __T.signOutClear()")
    check(ev(t, "() => !Object.keys(localStorage).some(k => k.indexOf('lessonGames.liveLog') === 0 || k.indexOf('lessonGames.tdBest') === 0)"), "sign-out clears the log and the safety net")
    check(not errs, "no page errors %s" % errs[:3]); ctx.close()
    # ---- 2. in person (no link): the same offer brings the game back on this screen; a real Start over gets no offer
    ctx = b.new_context(viewport={"width":1180, "height":820}); errs = []
    t = teacher(ctx, seed_db([solo]), errs); go_lesson(t, "Mia · LP6"); t.wait_for_timeout(500); to_games(t)
    menu_click(t, "[data-a=play][data-g=td1]"); t.wait_for_selector(".td-setup"); t.click("[data-a=td-go]"); t.wait_for_selector("#tdCv")
    play_waves(t, 2); t.click("header [data-a=lesson]"); t.wait_for_timeout(400); to_games(t)
    ev(t, LOSE, "mia-lp6|td1"); t.click("[data-a=play-resume][data-k='mia-lp6|td1']"); t.wait_for_timeout(800)
    check("had cleared 2 waves" in t.inner_text("#app") and "Carry on brings that game back" in t.inner_text("#app"), "in person: the offer, worded for this screen")
    t.click("[data-a=td-best][data-v=use]"); t.wait_for_timeout(500)
    check(t.locator("#tdCv").count() == 1 and st(t)["cleared"] == 2 and st(t)["phase"] == "build", "Carry on: the map at wave 2 cleared, playable here")
    t.click("header [data-a=lesson]"); t.wait_for_timeout(400); to_games(t)
    menu_click(t, "[data-a=play][data-g=td1]"); t.wait_for_timeout(800)
    check(t.locator(".td-setup").count() == 1 and t.locator(".td-best").count() == 0, "⋯ › Start over: a new game, no offer")
    check(not errs, "no page errors %s" % errs[:3]); ctx.close()
done()
