"""19 Dec 2026: run sheet ticks never undo themselves. Sam ticks several boxes quickly while saves and their Realtime
echoes are slow; an older copy of the sheet (an echo, a refetch, the other device) must never untick a box he ticked
or lose typed text. Ticks 150 ms apart and in bursts, a slow network (mock M.delay / M.echo), a reload, a refetch on
coming back to the tab, and the phone and iPad open on the same sheet (mock M.share). The 30-second clock tick only
updates the clock: it doesn't redraw the page (an open 📂 Files dialog stays open)."""
import datetime
from lg import *
import lg
exec(open("bf.py").read().split("def lesson(pg):")[0].split("from lg import *")[1])
TODAY = datetime.date.today().isoformat()
pk = dict(pack, id="jl", date=TODAY)
pk["runsheet"] = dict(pack["runsheet"], blocks=pack["runsheet"]["blocks"] + [{"mins":5,"label":"4 Wrap","lines":[{"type":"box","text":"homework set"},{"type":"box","text":"words sent"},{"type":"box","text":"next time booked"},{"type":"box","text":"parent told"}]}])

def marks(pg):
    return pg.evaluate("(() => { const r = __MOCK.db.sheets.jl; return r && r.data && r.data.marks || {}; })()")
def ticked(pg):
    return pg.evaluate("[...document.querySelectorAll('.rs-tk')].map(e => e.getAttribute('aria-pressed') === 'true' || /✓/.test(e.textContent))")
def boxes(pg):
    return pg.locator(".rs-tk").count()
def open_sheet(pg):
    pg.wait_for_selector(".daybar ~ .list .item, .rs-tk", timeout=8000)   # a reload reopens the run sheet
    if not pg.locator(".rs-tk").count(): pg.click(".daybar ~ .list >> text=JL")
    pg.wait_for_selector(".rs-tk")
def tick_all(pg, idx, gap):
    for i in idx: pg.locator(".rs-tk").nth(i).click(); pg.wait_for_timeout(gap)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    # ---- one device, slow network ----
    for name, pattern, delay, echo in [("6 ticks 150 ms apart", [150]*6, 600, 900),
                                       ("two bursts across a save", [150, 150, 800, 150, 150, 150], 700, 1200),
                                       ("one tick each 750 ms (every tick its own save)", [750]*6, 900, 1500)]:
        print("==", name)
        ctx = b.new_context(viewport={"width":1180, "height":820}, has_touch=True); errs = []
        db = seed_db([pk])
        t = teacher(ctx, db, errs); open_sheet(t)
        t.evaluate("__MOCK.delay = %d; __MOCK.echo = %d" % (delay, echo))
        for i, g in enumerate(pattern): t.locator(".rs-tk").nth(i).click(); t.wait_for_timeout(g)
        seen = []
        for _ in range(40):   # watch the boxes while the saves and echoes land: none may untick, even for a moment
            seen.append(ticked(t)[:6]); t.wait_for_timeout(100)
        check(all(all(s) for s in seen), "all 6 stay ticked while saves and echoes land %s" % [s for s in seen if not all(s)][:2])
        m = marks(t)
        check(sum(1 for k, v in m.items() if v == "y") >= 6, "all 6 are saved (%d)" % sum(1 for v in m.values() if v == "y"))
        # come back to the tab: a refetch with the slow network must not untick anything either
        t.locator(".rs-tk").nth(6).click(); t.wait_for_timeout(50)
        t.evaluate("Object.defineProperty(document, 'hidden', {value:false, configurable:true}); document.dispatchEvent(new Event('visibilitychange'))")
        t.wait_for_timeout(3000)
        check(all(ticked(t)[:7]), "a tick made just before a refetch stays ticked %s" % ticked(t)[:7])
        saved = t.evaluate("JSON.parse(JSON.stringify(__MOCK.db))")
        t.close()
        t2 = teacher(ctx, saved, errs); open_sheet(t2)
        check(all(ticked(t2)[:7]), "after a reload all 7 are still ticked %s" % ticked(t2)[:7])
        check(not errs, "no page errors %s" % errs[:2])
        ctx.close()

    # ---- typed feedback: typing while an older echo lands ----
    print("== typed feedback")
    ctx = b.new_context(viewport={"width":1180, "height":820}, has_touch=True); errs = []
    t = teacher(ctx, seed_db([pk]), errs); open_sheet(t)
    t.evaluate("__MOCK.delay = 500; __MOCK.echo = 1500")
    box = t.locator("[data-rsin='end.other']"); box.click()
    for w in ["goed ", "for ", "went "]: t.keyboard.type(w, delay=40); t.wait_for_timeout(900)
    t.keyboard.type("· childs", delay=40); t.wait_for_timeout(1300)   # its save is sent; older echoes are still on their way
    t.locator(".rs-tk").first.click()   # focus leaves the box and a tick is saved with whatever came back meanwhile
    t.wait_for_timeout(4000)
    check(t.input_value("[data-rsin='end.other']") == "goed for went · childs", "the typed line is whole on screen: %r" % t.input_value("[data-rsin='end.other']"))
    check(marks(t).get("end.other") == "goed for went · childs", "and saved whole: %r" % marks(t).get("end.other"))
    ctx.close()

    # ---- phone and iPad on the same sheet ----
    print("== phone and iPad")
    ctx = b.new_context(viewport={"width":1180, "height":820}, has_touch=True); errs = []
    db = seed_db([pk])
    ipad = ctx.new_page(); ipad.on("pageerror", lambda e: errs.append("ipad: " + str(e)))
    phone = ctx.new_page(); phone.on("pageerror", lambda e: errs.append("phone: " + str(e)))
    for pg in (ipad, phone):
        pg.add_init_script("window.__MOCK = %s;" % json.dumps({"db":db, "session":{"user":{"email":"t@x"}}, "share":"rs", "delay":300, "echo":400}))
        route(pg); pg.goto("https://sltimms90.github.io/lesson-games/app/"); open_sheet(pg)
    phone.set_viewport_size({"width":390, "height":844})
    ipad.locator(".rs-tk").nth(0).click(); ipad.wait_for_timeout(2500)
    check(ticked(phone)[0], "a tick on the iPad shows on the phone")
    # both tick different boxes within a second, neither having seen the other's tick
    ipad.locator(".rs-tk").nth(1).click(); phone.locator(".rs-tk").nth(2).click(); ipad.locator(".rs-tk").nth(3).click(); phone.locator(".rs-tk").nth(4).click()
    ipad.wait_for_timeout(5000)
    for nm, pg in (("iPad", ipad), ("phone", phone)):
        check(all(ticked(pg)[:5]), "%s: its own ticks and the other's all stay ticked %s" % (nm, ticked(pg)[:5]))
    ipad.wait_for_timeout(1500)
    for nm, pg in (("iPad", ipad), ("phone", phone)):
        check(sum(1 for v in marks(pg).values() if v == "y") >= 5, "%s's copy of the database has all 5 ticks" % nm)
    # unticking on one unticks on the other (a real change still goes through)
    phone.locator(".rs-tk").nth(1).click(); phone.wait_for_timeout(100); phone.locator(".rs-tk").nth(1).click(); phone.wait_for_timeout(3500)
    check(not ticked(ipad)[1] and not ticked(phone)[1], "Sam clearing a box on the phone clears it on the iPad")
    check(all(ticked(ipad)[i] for i in (0, 2, 3, 4)), "and leaves the others ticked")
    check(not errs, "no page errors %s" % errs[:2])
    ctx.close()

    # ---- the 30-second clock: no redraw ----
    print("== clock tick")
    ctx = b.new_context(viewport={"width":1180, "height":820}, has_touch=True); errs = []
    t = ctx.new_page(); t.on("pageerror", lambda e: errs.append(str(e)))
    t.add_init_script("window.__MOCK = %s;" % json.dumps({"db":seed_db([pk]), "session":{"user":{"email":"t@x"}}}))
    t.clock.install(); route(t); t.goto("https://sltimms90.github.io/lesson-games/app/"); t.clock.run_for(500); open_sheet(t)
    t.evaluate("document.querySelector('main.rs').__mark = 1")
    t.clock.run_for(31000); t.wait_for_timeout(200)
    check(t.evaluate("!!(document.querySelector('main.rs') && document.querySelector('main.rs').__mark)"), "the 30-second tick doesn't redraw the run sheet")
    check(not errs, "no page errors %s" % errs[:2])
    ctx.close()
    b.close()
done()
