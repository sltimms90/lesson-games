"""2 Jan 2027 (Doris, LP329): Finish later on Battleships, then Play on the same card two minutes later started a new game; the kept
one waited under Continue at the top of the page and nothing said so. Now Play on a game put away with Finish later carries it
on, in the lesson it came from: the card, the run sheet and the plan's game chip (playLessonGame). Every kind with Finish later.
Part 2, two tabs: a game running in one tab and Play on it in another. Before, a new game went over it on both screens; now the
game moves to that tab as it stands. `later.py 1` / `later.py 2` runs one part."""
import datetime, sys
import lg
lg.APP = lg.APP.replace("window.__T={", "window.__T={playLessonGame:playLessonGame,getPack:getPack,saveRun:saveRun,get STUDENTS(){return STUDENTS},get render(){return render},", 1)
from lg import *
today = datetime.date.today().isoformat(); room = "0123456789abcdef0123456789abcdef"
GAMES = [{"id":"bs1", "type":"battleships", "title":"Battleships", "block":"", "options":{"size":8, "fleet":"4, 3, 3, 2"}, "app":True},
         {"id":"ty1", "type":"typhoon", "title":"Typhoon", "block":"cat\ndog\nbird", "options":{}, "app":True},
         {"id":"td1", "type":"td", "title":"Tower Defence", "block":"", "options":{}, "app":True}]
pack = {"id":"mia-lp5", "student":"Mia", "lp":5, "title":"Mia · LP5", "date":today, "updatedAt":"x", "games":GAMES, "liveRoom":room}
# something to recognise each game by: a shot fired, a score, two waves cleared
MARK = {"bs1":"() => { const r = __T.UI.run; r.st.phase = 'play'; r.st.tReady = r.st.sReady = true; r.st.log.push({by:'t', c:5, r:'m'}); r.st.tShots[5] = 0; __T.saveRun(); }",
        "ty1":"() => { const r = __T.UI.run; r.st.players[0].score = 7; __T.saveRun(); }",
        "td1":"() => { const r = __T.UI.run; r.st.phase = 'build'; r.st.cleared = 2; r.st.wave = 3; __T.saveRun(); }"}
SEE = {"bs1":"__T.UI.run.st.phase === 'play' && __T.UI.run.st.log.length === 1", "ty1":"__T.UI.run.st.players[0].score === 7", "td1":"__T.UI.run.st.phase === 'build' && __T.UI.run.st.cleared === 2"}
def ev(pg, js): return pg.evaluate(js)
def lesson(t):
    if t.locator("[data-a=backlesson]").count(): t.click("[data-a=backlesson]"); t.wait_for_timeout(250)
    if ev(t, "__T.UI.view") == "play": t.click("header [data-a=lesson]"); t.wait_for_timeout(250)
    if ev(t, "__T.UI.view") == "sheet": t.click("[data-a=nav-games]"); t.wait_for_timeout(250)
def later(t): t.click("header [data-a=finish-ask]"); t.click("[data-a=fl-later]"); t.wait_for_timeout(400); lesson(t)
def card(t, g): return t.locator(".game", has=t.locator("[data-g=%s]" % g)).locator(".gact > .btn").first
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    PART = sys.argv[1] if len(sys.argv) > 1 else "12"
    if "1" in PART:
        ctx = b.new_context(viewport={"width":1180, "height":820}); errs = []
        t = teacher(ctx, seed_db([pack]), errs); go_lesson(t, "Mia · LP5"); t.wait_for_timeout(400); lesson(t)
        t.click("#clsBar [data-a=clink]"); t.wait_for_selector("#slinkUrl"); url = t.input_value("#slinkUrl"); t.click("[data-a=clink-close]")
        s = student(ctx, url, errs); s.wait_for_timeout(1000)
        for g in ("bs1", "ty1", "td1"):
            menu_click(t, "[data-a=play][data-g=%s]" % g); t.wait_for_timeout(600); ev(t, MARK[g]); s.wait_for_timeout(300)
            if g == "td1": ev(s, MARK[g]); t.wait_for_timeout(300)
            later(t); ty = ev(t, "__T.getPack('mia-lp5').games.find(x => x.id === '%s').type" % g)
            c = card(t, g); check(c.inner_text().strip() == "Continue", "%s: put away with Finish later, its card says Continue (%r)" % (g, c.inner_text()))
            c.click(); t.wait_for_timeout(900)
            check(ev(t, SEE[g]), "%s: and the card carries the game on" % g)
            check(s.evaluate(SEE[g]), "%s: on the student's screen too" % g)
            check(ev(t, "__T.UI.run.gameId") == g and not ev(t, "__T.getPack('mia-lp5').games.some(x => x.id.indexOf('cont-') === 0 && x.type === '%s')" % ty), "%s: as the same game, no second card" % g)
            lesson(t); check(card(t, g).inner_text().strip() == "▶ Resume", "%s: left with ‹: Resume" % g); card(t, g).click(); t.wait_for_timeout(600)
            check(ev(t, SEE[g]), "%s: Resume carries on" % g); later(t)
            check(t.locator(".overlay").count() == 0 and ev(t, "!!__T.STUDENTS.mia.paused['%s']" % ty), "%s: put away again with no question" % g)
            ev(t, "__T.playLessonGame(__T.getPack('mia-lp5'), '%s', 'plan')" % g); t.wait_for_timeout(700)
            check(ev(t, SEE[g]), "%s: Play on the run sheet or plan carries it on" % g); later(t)
            # a new one on purpose: Start over, and the kept game is still there under Continue at the top
            menu_click(t, "[data-a=play][data-g=%s]" % g); t.wait_for_timeout(600)
            check(not ev(t, SEE[g]), "%s: ⋯ › Start over starts a new game" % g); lesson(t)
            check(t.locator(".flbar [data-a=fl-cont][data-t=%s]" % ty).count() == 1, "%s: the kept game is still offered at the top" % g)
            t.click(".flbar [data-a=fl-cont][data-t=%s]" % ty); t.wait_for_timeout(700)
            check(ev(t, SEE[g]) and ev(t, "!!__T.UI.parked['mia-lp5|%s']" % g), "%s: Continue there brings it back, and the new game isn't thrown away" % g)
            t.click("header [data-a=finish-ask]"); t.click("[data-a=discard]"); t.wait_for_timeout(300); lesson(t)
        check(not errs, "no page errors %s" % errs[:3]); ctx.close()
    if "2" in PART:
        ctx = b.new_context(viewport={"width":1180, "height":820}); errs = []
        t = teacher(ctx, seed_db([pack]), errs); go_lesson(t, "Mia · LP5"); t.wait_for_timeout(400); lesson(t)
        t.click("#clsBar [data-a=clink]"); t.wait_for_selector("#slinkUrl"); url = t.input_value("#slinkUrl"); t.click("[data-a=clink-close]")
        s = student(ctx, url, errs); s.wait_for_timeout(1000); t2 = teacher(ctx, seed_db([pack]), errs); t2.wait_for_timeout(900); lesson(t2)
        for g in ("bs1", "ty1", "td1"):
            menu_click(t, "[data-a=play][data-g=%s]" % g); t.wait_for_timeout(600); ev(t, MARK[g]); s.wait_for_timeout(300)
            if g == "td1": ev(s, MARK[g]); t.wait_for_timeout(300)
            check(card(t2, g).inner_text().strip() == "Play", "%s: running in tab 1, tab 2 says Play" % g); card(t2, g).click(); t2.wait_for_timeout(1000)
            check(ev(t2, SEE[g]) and s.evaluate(SEE[g]), "%s: Play in tab 2 carries the game on, on the student's screen too" % g)
            check(ev(t, "!__T.UI.run && !(__T.UI.parked || {})['mia-lp5|%s'] && __T.UI.view === 'pack'" % g), "%s: and tab 1 has let it go" % g)
            check(ev(t2, "JSON.parse(localStorage.getItem('lessonGames.ui.v2')).run.gameId") == g, "%s: what's saved on the computer is tab 2's page, with the game" % g)
            ev(t, "() => { Object.defineProperty(document, 'hidden', { value:true, configurable:true }); }")   # the tab behind is hidden in a real browser
            t2.reload(); t2.wait_for_timeout(1200); ev(t, "() => { delete document.hidden; }"); check(ev(t2, SEE[g]), "%s: a reload of tab 2 keeps it" % g)
            t2.click("header [data-a=finish-ask]"); t2.click("[data-a=discard]"); t2.wait_for_timeout(300); lesson(t2)
            check(card(t, g).inner_text().strip().startswith("Play"), "%s: quit in tab 2: nothing left in tab 1" % g)
            card(t, g).click(); t.wait_for_timeout(700); check(not ev(t, SEE[g]), "%s: so Play in tab 1 is a new game" % g)
            t.click("header [data-a=finish-ask]"); t.click("[data-a=discard]"); t.wait_for_timeout(300); lesson(t)
        # both tabs on the same Battleships, one with an older copy: coming to the front doesn't undo the shots
        menu_click(t, "[data-a=play][data-g=bs1]"); t.wait_for_timeout(600); t2.close(); t2 = teacher(ctx, seed_db([pack]), errs); t2.wait_for_timeout(1200)
        front = lambda x: (x.evaluate("document.dispatchEvent(new Event('visibilitychange'))"), x.wait_for_timeout(900))
        front(t); ev(t, MARK["bs1"]); t.wait_for_timeout(300); check(not ev(t2, SEE["bs1"]), "tab 2 was opened before the shot"); front(t2)
        check(ev(t2, SEE["bs1"]) and s.evaluate(SEE["bs1"]), "tab 2 to the front: it has the shot, and so does the student's screen")
        check(not errs, "no page errors %s" % errs[:3]); ctx.close()
done()
