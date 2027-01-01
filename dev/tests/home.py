"""1 Jan 2027: the home page's day list in the order the lessons are taught. Start times from the run sheets, lessons without
one last, Now / Next on today's list only (a finished run sheet is over), the mark moving with the clock without a redraw."""
import datetime
import lg
from lg import *
lg.APP = lg.APP.replace("window.__T={", "window.__T={homeMark:homeMark,", 1)
DAY = "2026-12-21"
def pk(i, name, start=None, date=DAY, length=50):
    p = {"id":i, "student":name, "lp":5, "title":name + " · LP5", "date":date, "updatedAt":"x", "games":[]}
    if start: p["runsheet"] = {"student":name, "lp":5, "start":start, "length":length, "blocks":[{"label":"1 A", "mins":length, "lines":[{"type":"cue", "label":"1A Hello"}]}]}
    return p
packs = [pk("amy", "Amy", "18:30"), pk("ben", "Ben", "9:30"), pk("cal", "Cal"), pk("dee", "Dee", "14:00"), pk("eve", "Eve", "08:00", "2026-12-22")]
def at(ctx, hm): ctx.clock.set_fixed_time(datetime.datetime(2026, 12, 21, int(hm[:2]), int(hm[3:])))
def rows(t): return t.evaluate("[...document.querySelectorAll('#dayList .item')].map(e => [e.dataset.id, (e.querySelector('.it-t') || {textContent:null}).textContent, (e.querySelector('.nx-tag') || {textContent:''}).textContent])")
def mark(t): return [(r[0], r[2]) for r in rows(t) if r[2]]
db = seed_db(packs); db["sheets"]["dee"] = {"id":"dee", "data":{"id":"dee", "packId":"dee", "finished":True, "marks":{}, "updatedAt":"x"}}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"]); errs = []
    ctx = b.new_context(viewport={"width":1180, "height":820}); at(ctx, "09:00")
    t = teacher(ctx, db, errs); t.wait_for_selector("#dayList"); t.wait_for_timeout(300)
    check([r[:2] for r in rows(t)] == [["ben", "09:30"], ["dee", "14:00"], ["amy", "18:30"], ["cal", ""]], "time order, the one without a time last: %s" % rows(t))
    check(mark(t) == [("ben", "Next")], "09:00: Ben is next %s" % mark(t))
    t.evaluate("document.querySelector('#dayList').__same = 1")
    for hm, want in (("09:30", [("ben", "Now")]), ("10:19", [("ben", "Now")]), ("10:20", [("amy", "Next")]), ("18:45", [("amy", "Now")]), ("19:20", [])):
        at(ctx, hm); t.evaluate("__T.homeMark()"); check(mark(t) == want, "%s: %s (Dee's run sheet is finished, so never marked) %s" % (hm, want, mark(t)))
    check(t.evaluate("document.querySelector('#dayList').__same") == 1, "the mark moves without a redraw")
    at(ctx, "07:00"); t.click("[data-a=day-next]"); check(rows(t) == [["eve", "08:00", ""]], "tomorrow: the time, no mark %s" % rows(t))
    t.click("[data-a=day-today]"); check(mark(t) == [("ben", "Next")], "back on today")
    t.click("#dayList [data-id=amy]"); t.wait_for_timeout(200); check(t.evaluate("__T.UI.packId") == "amy", "a lesson still opens with one tap")
    ctx.close()
    ctx = b.new_context(viewport={"width":390, "height":844}); at(ctx, "09:00")
    t = teacher(ctx, seed_db([pk("cal", "Cal")]), errs); t.wait_for_selector("#dayList"); check(rows(t) == [["cal", None, ""]], "a day with no start times looks as before %s" % rows(t))
    ctx.close(); ctx = b.new_context(viewport={"width":390, "height":844}); at(ctx, "09:00"); t = teacher(ctx, seed_db([pk("m", "Maximilian-Alexander & Charlotte-Elisabeth", "09:30")]), errs); t.wait_for_selector(".nx-tag")
    check(t.evaluate("document.documentElement.scrollWidth <= innerWidth"), "phone: a long name fits")
    # the lesson page's games: two columns on a landscape iPad and desktop, one below 900 px; a card's menu stays on the screen
    gp = pk("gam", "Gam"); gp["games"] = [{"id":"g%d" % i, "type":"hangman", "title":"Game %d" % i, "block":"castle\nriver", "options":{}} for i in range(5)]
    ctx.close(); ctx = b.new_context(viewport={"width":1180, "height":820}); at(ctx, "09:00"); t = teacher(ctx, seed_db([gp]), errs); go_lesson(t, "Gam · LP5"); t.wait_for_selector(".game")
    for w, n in ((1180, 2), (1440, 2), (820, 1), (590, 1), (390, 1)):
        t.set_viewport_size({"width":w, "height":820}); t.wait_for_timeout(60)
        cols = t.evaluate("new Set([...document.querySelectorAll('.game')].map(e => Math.round(e.getBoundingClientRect().left))).size")
        menus = t.evaluate("[...document.querySelectorAll('.gmenu')].slice(0, 2).every(d => { d.open = true; const r = d.querySelector('.gm-pop').getBoundingClientRect(); d.open = false; return r.left >= 0 && r.right <= innerWidth && r.width > 100; })")
        check(cols == n and menus and t.evaluate("document.documentElement.scrollWidth <= innerWidth"), "%d wide: %d column(s), menus on the screen" % (w, n))
    check(not errs, "no page errors %s" % errs[:3])
done()
