"""23 Dec 2026: time cues on the teacher's screens. Clock mocked (Playwright's fixed time).
Spine: at the planned SPINE start + 5 with nothing in that block marked; Close: amber 2 min before, red at its start.
Cleared by a mark (this device, the other device, a game played) or a tap; quiet on the wrong day, outside the lesson, or
when the plan lacks a label / start / mins / flex. Words on the run sheet and plan only, a bare dot in a game, nothing on
any student page or in any live message. Nothing moves when a cue appears. The setting. The "Plan got in the way?" list."""
import datetime, json, re
from lg import *
import lg
lg.APP = lg.APP.replace("window.__T={", "window.__T={unpackData:unpackData,", 1)
DAY = datetime.date(2026, 12, 21); FLEX = "spine not started by 14:32 → skip break, sh to LP63"
def spec(**k):
    # 14:15 | spine 14:27 (cue 14:32) | Close 15:20 (amber 15:18) | planned end 15:30 (quiet after 15:45)
    s = {"student":"Zed", "lp":62, "start":"14:15", "length":75, "format":"online", "flex":FLEX, "blocks":[
        {"label":"0 Arrival", "mins":12, "lines":[{"type":"cue", "label":"0A Hello"}]},
        {"label":"1 SPINE Toy Spy", "mins":24, "lines":[{"type":"cue", "label":"1A Look"}, {"type":"score", "label":"1B Spy score", "n":6}, {"type":"judge", "tag":"asks alone"}, {"type":"write", "label":"Best question"}, {"type":"app", "label":"1C Spy Hangman", "game":"g1"}]},
        {"label":"2 Batch 7", "mins":25, "lines":[{"type":"cue", "label":"2A Batch"}]}, {"label":"If time", "mins":4, "lines":[]},
        {"label":"4 Close", "mins":8, "lines":[{"type":"cue", "label":"4A End check"}, {"type":"box", "text":"homework set"}]}, {"label":"Buffer", "mins":2, "lines":[]}]}
    s.update(k); return s
def pk(rs, **k):
    p = {"id":"cue", "student":"Zed", "lp":62, "title":"Zed · LP62", "date":DAY.isoformat(), "updatedAt":"x", "runsheet":rs, "plan":{"docId":"1CueTestPlanDocument_00001"},
         "games":[{"id":"g1", "type":"hangman", "title":"Spy Hangman", "block":"castle | a big old house\nriver | water", "options":{}}, {"id":"g2", "type":"spelling", "title":"Spy Spelling", "block":"castle\nriver", "options":{}}]}
    p.update(k); return p
def at(ctx, hm, day=DAY): ctx.clock.set_fixed_time(datetime.datetime(day.year, day.month, day.day, int(hm[:2]), int(hm[3:])))
def tick(pg): pg.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_timeout(40)
def cues(pg): return pg.evaluate("[...document.querySelectorAll('#cues .cue')].map(e => e.getAttribute('data-v') + ': ' + e.querySelector('.cue-t').textContent)")
def dot(pg): return pg.evaluate("(document.getElementById('cueDot') || {className:''}).className.replace('cue-dot ', '')")
def view(pg, v):
    pg.evaluate("v => { const e = document.createElement('button'); e.dataset.a = v; document.body.appendChild(e); e.click(); e.remove(); }", v); pg.wait_for_timeout(120)
SPINE = "spine: Spine not started · " + FLEX; SOON = "soon: Close in 2 min"; NOW = "now: Close now: end check"
def opened(b, rs, hm="14:20", day=DAY, students=None, init=None, **k):
    ctx = b.new_context(viewport={"width":1180, "height":820}, has_touch=True); at(ctx, hm, day); errs = []
    if init: ctx.add_init_script(init)
    db = seed_db([pk(rs, **k)], students or [{"id":"zed", "name":"Zed"}])
    t = teacher(ctx, db, errs); t.wait_for_selector("#setSec", timeout=8000)
    t.evaluate("() => { __T.UI.packId = 'cue'; }"); view(t, "rs-open"); t.wait_for_selector("main.rs", timeout=8000)
    return ctx, t, errs
def move(ctx, t, hm): at(ctx, hm); tick(t)
def tk(t, label): return t.locator(".rs-ln", has_text=label).locator("[data-a=rs-tick]")

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    print("== spine cue")
    ctx, t, errs = opened(b, spec())
    move(ctx, t, "14:31"); check(cues(t) == [], "14:31, spine + 4: nothing %s" % cues(t))
    before = t.evaluate("[...document.querySelectorAll('#app button, #app input')].map(e => { const r = e.getBoundingClientRect(); return [r.x, r.y, r.width, r.height].join(); }).join('|') + '|' + document.documentElement.scrollHeight")
    move(ctx, t, "14:32"); check(cues(t) == [SPINE], "14:32, spine + 5: the cue with the whole flex line %s" % cues(t))
    after = t.evaluate("[...document.querySelectorAll('#app button, #app input')].map(e => { const r = e.getBoundingClientRect(); return [r.x, r.y, r.width, r.height].join(); }).join('|') + '|' + document.documentElement.scrollHeight")
    check(before == after, "no button moves when the cue appears")
    check(t.evaluate("getComputedStyle(document.querySelector('.cue')).pointerEvents") == "none", "a tap already on its way goes to the button underneath")
    t.wait_for_timeout(800); check(t.evaluate("getComputedStyle(document.querySelector('.cue')).pointerEvents") == "auto", "a moment later the cue can be tapped away")
    check(t.locator(".overlay").count() == 0, "no dialog")
    for name, do, undo in [("tick", lambda: tk(t, "1A Look").click(), lambda: [tk(t, "1A Look").click() for _ in range(2)]),
                           ("score", lambda: t.fill(".rs-score .rs-num input", "4"), lambda: t.fill(".rs-score .rs-num input", "")),
                           ("judge", lambda: t.click("[data-a=rs-set][data-v=met]"), lambda: t.click("[data-a=rs-set][data-v=met]")),
                           ("written line", lambda: t.fill("[aria-label='Best question']", "who is it"), lambda: t.fill("[aria-label='Best question']", "")),
                           ("skip", lambda: t.locator(".rs-blk", has_text="SPINE").locator(".rs-skip").click(), lambda: t.locator(".rs-blk", has_text="SPINE").locator(".rs-skip").click())]:
        do(); t.wait_for_timeout(80); gone = cues(t); undo(); t.wait_for_timeout(80)
        check(gone == [] and cues(t) == [SPINE], "a spine %s clears it; taking the mark back brings it back" % name)
    tk(t, "0A Hello").click(); t.wait_for_timeout(80); check(cues(t) == [SPINE], "a mark in another block doesn't")
    t.wait_for_timeout(1500); sheet0 = t.evaluate("JSON.stringify([__MOCK.db.sheets, __MOCK.db.packs, __MOCK.db.results, __MOCK.db.students])")
    t.wait_for_timeout(100); t.click(".cue.spine"); t.wait_for_timeout(900)
    check(cues(t) == [], "a tap hides it"); check(sheet0 == t.evaluate("JSON.stringify([__MOCK.db.sheets, __MOCK.db.packs, __MOCK.db.results, __MOCK.db.students])"), "hiding it writes nothing to the lesson, results or run sheet")
    move(ctx, t, "14:50"); check(cues(t) == [], "still hidden later")
    print("== close cue")
    move(ctx, t, "15:17"); check(cues(t) == [], "15:17, Close − 3: nothing")
    move(ctx, t, "15:18"); check(cues(t) == [SOON], "15:18: amber %s" % cues(t))
    move(ctx, t, "15:19"); check(cues(t) == [SOON], "15:19: still amber"); t.wait_for_timeout(800); t.click(".cue.soon"); check(cues(t) == [], "a tap hides amber")
    move(ctx, t, "15:20"); check(cues(t) == [NOW], "15:20: red, even after hiding amber %s" % cues(t))
    move(ctx, t, "15:40"); check(cues(t) == [NOW], "red stays")
    tk(t, "4A End check").click(); t.wait_for_timeout(80); check(cues(t) == [], "a Close mark clears it")
    tk(t, "4A End check").click(); tk(t, "4A End check").click(); t.wait_for_timeout(800); t.click(".cue.now"); check(cues(t) == [], "a tap hides red")
    check(not errs, "no page errors %s" % errs[:2]); ctx.close()

    print("== already started; the timer; other device; played game")
    ctx, t, errs = opened(b, spec()); tk(t, "1A Look").click(); move(ctx, t, "14:40"); check(cues(t) == [], "spine already marked: nothing appears")
    move(ctx, t, "15:18"); tk(t, "homework set").click(); move(ctx, t, "15:21"); check(cues(t) == [], "Close marked during amber: no red"); ctx.close()
    ctx, t, errs = opened(b, spec()); at(ctx, "14:33"); t.wait_for_timeout(6000); check(cues(t) == [SPINE], "appears by itself, without a tap or a redraw")
    t.evaluate("() => { __T.UI.view = 'sheet'; }")
    key = t.evaluate("document.querySelectorAll('.rs-blk')[1].id")
    def remote(k): t.evaluate("k => { const d = { id:'cue', packId:'cue', marks:{}, mt:{} }; d.marks[k] = 'y'; d.mt[k] = Date.now() + 5000; __MOCK.db.sheets.cue = { id:'cue', data:d }; __MOCK.handlers.filter(h => h.table === 'sheets').forEach(h => h.cb({ eventType:'UPDATE', new:{ id:'cue', data:d } })); }", k)
    view(t, "nav-games"); t.click("[data-a=play][data-g=g2]"); t.wait_for_selector("header.bar .clock"); t.wait_for_timeout(200)
    check(dot(t) == "spine", "in a game: the dot (%s)" % dot(t))
    remote(key + ".cue.other"); t.wait_for_timeout(1200); check(dot(t) == "", "a tick on Sam's other device clears the dot in the game")
    check(not errs, "no page errors %s" % errs[:2]); ctx.close()
    ctx, t, errs = opened(b, spec(), "14:40"); check(cues(t) == [SPINE], "opened late: the cue is there")
    t.evaluate("() => { const r = { id:'r1', packId:'cue', gameId:'g1', type:'hangman', title:'Spy Hangman', at:new Date().toISOString(), score:{ text:'2/2' }, items:[] }; __MOCK.db.results.r1 = { id:'r1', data:r }; __MOCK.handlers.filter(h => h.table === 'results').forEach(h => h.cb({ eventType:'INSERT', new:{ id:'r1', data:r } })); }")
    t.wait_for_timeout(1200); check(cues(t) == [], "the spine's game played in the app (✓ on the sheet) counts as started"); ctx.close()

    print("== quiet cases")
    def without(i, f):
        s = spec(); s["blocks"][i].pop(f); return s
    def lab(i, l):
        s = spec(); s["blocks"][i]["label"] = l; return s
    def drop(f):
        s = spec(); s.pop(f); return s
    allm = spec(); [x.pop("mins") for x in allm["blocks"]]
    odd = spec(); odd["blocks"] = [{"label":None, "mins":None}, {"mins":"x"}, {"label":"SPINE x"}, {"label":"Close"}]
    for name, s, hm, day, want in [
        ("yesterday's lesson", spec(), "14:40", DAY + datetime.timedelta(1), []), ("tomorrow's lesson", spec(), "15:21", DAY - datetime.timedelta(1), []),
        ("before the lesson", spec(), "14:00", DAY, []), ("15 min after the planned end", spec(), "15:45", DAY, [NOW, SPINE]), ("16 min after", spec(), "15:46", DAY, []),
        ("no SPINE label", lab(1, "1 Toy Spy"), "15:21", DAY, [NOW]), ("no Close label", lab(4, "4 Wrap"), "15:21", DAY, [SPINE]),
        ("“Closed captions” isn't Close", lab(4, "4 Closed captions"), "15:21", DAY, [SPINE]), ("CLOSE in capitals", lab(4, "4 CLOSE"), "15:20", DAY, [NOW, SPINE]),
        ("two Close labels: the last counts", lab(2, "2 Close-out: the circles"), "15:00", DAY, [SPINE]), ("no flex", drop("flex"), "14:40", DAY, ["spine: Spine not started"]),
        ("flex isn't text", spec(flex={"a":1}), "14:40", DAY, ["spine: Spine not started"]), ("no start", drop("start"), "15:21", DAY, []), ("start isn't a time", spec(start="after lunch"), "15:21", DAY, []),
        ("no mins anywhere", allm, "14:21", DAY, []), ("mins missing before the spine", without(0, "mins"), "15:15", DAY, []), ("mins missing between spine and Close", without(2, "mins"), "14:55", DAY, [SPINE]),
        ("a broken plan", odd, "14:21", DAY, []), ("flex with HTML in it", spec(flex="<img src=x onerror=alert(1)>"), "14:40", DAY, ["spine: Spine not started · <img src=x onerror=alert(1)>"])]:
        ctx, t, errs = opened(b, s, hm, day); check(cues(t) == want and not errs, "%s: %s %s" % (name, cues(t), errs[:1])); ctx.close()
    ctx, t, errs = opened(b, spec(), "14:40", init="Storage.prototype.setItem = function(){ throw new Error('full'); };"); t.wait_for_timeout(800); t.click(".cue"); view(t, "nav-games"); view(t, "rs-open")
    check(cues(t) == [] and not errs, "storage blocked: hiding still works for this visit %s" % errs[:1]); ctx.close()
    ctx, t, errs = opened(b, spec(), "14:40"); t.wait_for_timeout(800); t.click(".cue"); t.wait_for_timeout(200)
    check(t.evaluate("JSON.parse(localStorage['lessonGames.cues.v1'])") == {"cue|" + DAY.isoformat(): {"spine":1}}, "remembered on this device, for this lesson"); t.reload(); t.wait_for_selector("main.rs"); t.wait_for_timeout(300); check(cues(t) == [], "still hidden after a reload"); ctx.close()

    print("== which screens; the setting")
    ctx, t, errs = opened(b, spec(), "15:20"); check(cues(t) == [NOW, SPINE], "both due: Close on top")
    view(t, "pl-open"); t.wait_for_selector("main.pl"); check(cues(t) == [NOW, SPINE], "the plan viewer shows the words")
    view(t, "nav-games"); check(cues(t) == [] and not dot(t), "not on the lesson page"); view(t, "home"); check(cues(t) == [], "not on the Lesson Desk")
    t.evaluate("() => { __T.UI.packId = 'cue'; }"); view(t, "nav-games"); t.click("[data-a=play][data-g=g2]"); t.wait_for_selector("header.bar .clock"); t.wait_for_timeout(200)
    html = t.evaluate("document.documentElement.outerHTML.replace(/<script[^]*?<\\/script>/g, '')")
    check(dot(t) == "now" and cues(t) == [] and not re.search(r"skip break|Spine not started|end check|Close now", html), "in a game: a red dot, no words anywhere in the page")
    t.click("#cueDot"); check(dot(t) == "spine", "a tap on it hides Close; the spine's blue dot is next"); t.click("#cueDot"); check(dot(t) == "", "and that")
    view(t, "settings"); check("Time cues: on" in t.inner_text(".setpop"), "⚙ Settings in a game has Time cues: on"); view(t, "settings")
    ctx.close()
    ctx, t, errs = opened(b, spec(), "14:40", students=[{"id":"zed", "name":"Zed"}, {"id":"~teacher", "name":"", "typhoonBonus":["x"]}]); view(t, "home")
    t.click("#setSec [data-a=cue-set]"); t.wait_for_timeout(300); row = t.evaluate("__MOCK.db.students['~teacher'].data")
    check("Time cues: off" in t.inner_text("#setSec") and row.get("cues") is False and row.get("typhoonBonus") == ["x"], "Settings on the Lesson Desk turns them off, other settings kept %s" % row)
    t.evaluate("() => { __T.UI.packId = 'cue'; }"); view(t, "rs-open"); check(cues(t) == [], "off: no cue"); view(t, "home"); t.click("#setSec [data-a=cue-set]"); t.evaluate("() => { __T.UI.packId = 'cue'; }"); view(t, "rs-open"); check(cues(t) == [SPINE], "on again: it's back")
    check(not errs, "no page errors %s" % errs[:2])
    chips = t.evaluate("[...document.querySelectorAll('[data-a=rs-plan]')].map(e => e.textContent)")
    check(chips == ["no", "too long", "instructions", "too much testing", "level", "materials"], "Plan got in the way? %s" % chips)
    t.click("[data-a=rs-plan][data-v='too much testing']"); t.click("[data-a=rs-plan][data-v='too long']"); t.wait_for_timeout(1200)
    d = t.evaluate("__MOCK.db.sheets.cue.data"); check(d["marks"]["end.plan"] == ["too much testing", "too long"] and "Plan got in the way?: too much testing, too long" in d["summary"], "saved as the words, as before")
    ctx.close()

    print("== 🧪 Test")
    for who, sid, want in [("Demo", "demo", ["spine"]), ("Demo Pair", "demo-pair", ["soon", "spine"])]:
        ctx = b.new_context(viewport={"width":1180, "height":820}); at(ctx, "13:00"); errs = []; t = teacher(ctx, seed_db([]), errs); t.wait_for_selector("#setSec")
        view(t, "tst-open-page"); t.click("[data-a=tst-reset]"); t.click("[data-a=tst-reset-go]"); t.wait_for_timeout(700)
        t.evaluate("i => { __T.UI.packId = i; }", sid + "-every"); view(t, "rs-open"); n0 = [c.split(":")[0] for c in cues(t)]; move(ctx, t, "13:01")
        n1 = [c.split(":")[0] for c in cues(t)]; check(n1 == want and n0 != want and not errs, "Reset sandbox: %s's cue a minute later %s → %s %s" % (who, n0, n1, errs[:1])); ctx.close()

    print("== leaks")
    WIRE = "(() => { window.__wire = []; const P = BroadcastChannel.prototype.postMessage; BroadcastChannel.prototype.postMessage = function(m){ try{ if(this.name !== 'mockseats') window.__wire.push(JSON.stringify(m)); }catch(e){} return P.apply(this, arguments); }; })();"
    BAD = re.compile(r"skip break|LP63|Spine not started|end check|Close in 2|Close now|SPINE|lessonGames\.cues|cue-dot|cue-x")
    ctx, t, errs = opened(b, spec(), "15:20", init=WIRE); check(cues(t) == [NOW, SPINE], "both cues are up on the teacher's screen")
    seat = make_seat(t); t.evaluate("() => { __T.UI.packId = 'cue'; }"); view(t, "nav-games")
    t.evaluate("document.querySelector('#clsBar [data-a=clink]').click()"); t.wait_for_selector("#slinkUrl"); cls = t.input_value("#slinkUrl"); t.click("[data-a=clink-close]")
    menu_click(t, "[data-a=slink][data-g=g1]"); t.wait_for_selector("#slinkUrl"); hw = t.input_value("#slinkUrl"); t.keyboard.press("Escape")
    if t.locator("[data-a=slink-close]").count(): t.click("[data-a=slink-close]")
    pages = [("class link", student(ctx, cls, errs)), ("student iPad link", seat_device(ctx, seat, errs)), ("homework link", student(ctx, hw, errs))]
    t.wait_for_timeout(1500); view(t, "rs-open"); t.wait_for_timeout(500); view(t, "nav-games"); t.click("[data-a=play][data-g=g2]"); t.wait_for_timeout(2500)
    check(dot(t) == "now", "the teacher's game shows the dot")
    for name, s in pages:
        tick(s); s.wait_for_timeout(5300)
        body = s.evaluate("document.documentElement.outerHTML.replace(/<script[^]*?<\\/script>/g, '').replace(/<style[^]*?<\\/style>/g, '')")
        store = s.evaluate("JSON.stringify([Object.assign({}, localStorage), Object.assign({}, sessionStorage), __T.UI, location.href, __T.PACKS])")
        check(s.locator("#cues, #cueDot, .cue").count() == 0 and not BAD.search(body) and not BAD.search(store), "%s: no cue, no flex line, in the page or what it keeps" % name)
    check(pages[0][1].locator("#spIn").count() + pages[1][1].locator("#spIn").count() == 2, "the class link and the iPad really were showing the game")
    data = json.dumps(t.evaluate("u => __T.unpackData(u.split('#s=')[1])", hw), ensure_ascii=False)
    check("castle" in data and not BAD.search(data), "the homework link, unpacked, has the game and none of it")
    wire = "\n".join(t.evaluate("window.__wire")); check(len(wire) > 500 and not BAD.search(wire), "no live message carries any of it (%d characters checked) %s" % (len(wire), BAD.findall(wire)[:3]))
    check(not errs, "no page errors %s" % errs[:3]); ctx.close()
    b.close()
done()
