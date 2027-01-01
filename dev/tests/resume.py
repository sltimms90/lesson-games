"""1 Jan 2027: Resume on a Tower Defence the student had played on showed the map choice on both screens (LP580).
Sam's iPad runs the student's page in Safari and Lesson Desk tabs in Chrome; the browser (and tab) not in front is asleep. So:
tab 1 starts the game and sleeps, 3 waves are played in Safari, a quiz is started from tab 2, Safari reloads its page, and
Resume in tab 1 has only the map choice. The student's page now keeps the game it left (UI.kept) and hands it back.
Also: a game started before the lesson had a class link goes to the student's screen on Resume.
Asleep here: the page's live channel is taken away; awake: put back, and it says hello as after a reconnect."""
import datetime
import lg
lg.APP = lg.APP.replace("window.__T={", "window.__T={tdStep:tdStep,saveRun:saveRun,liveAnnounce:liveAnnounce,get render(){return render},", 1)
from lg import *
today = datetime.date.today().isoformat(); K = "mia-lp5|td1"
games = [{"id":"td1", "type":"td", "title":"Tower Defence", "block":"", "options":{}, "app":True},
         {"id":"q1", "type":"quiz", "title":"Quiz", "block":"2+2?\n*4\n5\n\n3+3?\n*6\n7", "options":{}, "app":True}]
pack = {"id":"mia-lp5", "student":"Mia", "lp":5, "title":"Mia · LP5", "date":today, "updatedAt":"x", "games":games}
def run(pg): return pg.evaluate("(() => { const r = __T.UI.run; return r ? [r.type, r.st.phase, r.st.cleared, r.liveGen || ''] : null; })()")
def sleep(pg): pg.evaluate("() => { window.__ch = __T.LIVE.chan; __T.LIVE.chan = null; }")
def wake(pg): pg.evaluate("() => { __T.LIVE.chan = window.__ch; __T.liveAnnounce(); }"); pg.wait_for_timeout(900)
def front(pg): pg.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_timeout(500)
def lesson(t):
    if t.evaluate("__T.UI.view") == "play": t.click("header [data-a=lesson]"); t.wait_for_timeout(300)
    if t.evaluate("__T.UI.view") == "sheet": t.click("[data-a=nav-games]"); t.wait_for_timeout(300)
def link(t):
    t.click("#clsBar [data-a=clink]"); t.wait_for_selector("#slinkUrl"); u = t.input_value("#slinkUrl"); t.click("[data-a=clink-close]"); return u
def waves(pg, n):
    for _ in range(n):
        if run(pg) and pg.evaluate("__T.UI.run.st.pz"): pg.click("[data-a=td-resume]"); pg.wait_for_timeout(150)
        pg.click("[data-a=td-start]"); pg.wait_for_timeout(200)
        pg.evaluate("() => { const r = __T.UI.run; for (let i = 0; i < 40000 && r.st.phase === 'wave' && !r.st.pz && !r.st.ch && !r.st.tlock; i++){ r.st.lives = Math.max(r.st.lives, 15); __T.tdStep(r.st, r.sim); } __T.saveRun(); __T.render(); }"); pg.wait_for_timeout(150)
        if pg.locator("[data-a=td-skip]").count(): pg.click("[data-a=td-skip]")
def start(b, room):
    ctx = b.new_context(viewport={"width":1180, "height":820}); errs = []
    pk = dict(pack, liveRoom="0123456789abcdef0123456789abcdef") if room else pack
    t = teacher(ctx, seed_db([pk]), errs); go_lesson(t, "Mia · LP5"); t.wait_for_timeout(400); lesson(t)
    return ctx, t, errs, pk
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    # ---- 1. two Chrome tabs and Safari taking turns
    ctx, t, errs, pk = start(b, True); url = link(t); s = student(ctx, url, errs); s.wait_for_timeout(1000)
    t2 = teacher(ctx, seed_db([pk]), errs); t2.wait_for_timeout(1200); lesson(t2); front(t)
    menu_click(t, "[data-a=play][data-g=td1]"); s.wait_for_selector(".td-setup"); t.wait_for_timeout(300)
    sleep(t); sleep(t2); s.click("[data-a=td-go]"); s.wait_for_selector("#tdCv"); waves(s, 3); gen = run(s)[3]; sleep(s)
    wake(t2); menu_click(t2, "[data-a=play][data-g=q1]"); t2.wait_for_timeout(500); wake(s)
    check(run(s)[0] == "quiz" and run(t)[1:3] == ["setup", 0], "the quiz is on Mia's screen; the sleeping tab still has the map choice")
    s.reload(); s.wait_for_timeout(1500); wake(t); lesson(t)
    t.click("[data-a=play-resume][data-k='%s']" % K); t.wait_for_timeout(1500)
    check(run(s) == ["td", "build", 3, gen], "Resume: Mia's screen is back at 3 waves cleared, not the map choice (%s)" % run(s))
    check(run(t) == ["td", "build", 3, gen], "...and so is the teacher's (%s)" % run(t))
    check(not s.evaluate("Object.keys(__T.UI.kept || {}).includes('td1')"), "the kept copy is used up")
    # Start over really starts over: the kept copy is for its own game number only
    lesson(t); menu_click(t, "[data-a=play][data-g=q1]"); t.wait_for_timeout(1000); check("td1" in s.evaluate("Object.keys(__T.UI.kept || {})"), "left for the quiz again: kept")
    lesson(t); s.reload(); s.wait_for_timeout(1500)
    t.evaluate("() => { delete __T.LIVE.last.td1; }"); menu_click(t, "[data-a=play][data-g=td1]"); t.wait_for_timeout(1200)
    check(run(s)[:3] == ["td", "setup", 0] and run(t)[3] == run(s)[3] != gen, "Start over: a new game on both screens, the old one doesn't come back (%s)" % run(s))
    check(not errs, "no page errors %s" % errs[:3]); ctx.close()
    # ---- 2. started before there was a class link
    ctx, t, errs, pk = start(b, False)
    menu_click(t, "[data-a=play][data-g=td1]"); t.wait_for_selector(".td-setup"); t.click("[data-a=td-go]"); t.wait_for_selector("#tdCv"); waves(t, 2); lesson(t)
    s = student(ctx, link(t), errs); s.wait_for_timeout(1200); menu_click(t, "[data-a=play][data-g=q1]"); s.wait_for_timeout(1000); lesson(t)
    t.click("[data-a=play-resume][data-k='%s']" % K); t.wait_for_timeout(1500)
    check(run(s)[:3] == ["td", "build", 2] and run(t) == run(s), "no class link at the start: Resume puts the game on Mia's screen at 2 waves (%s)" % run(s))
    check(not errs, "no page errors %s" % errs[:3]); ctx.close()
done()
