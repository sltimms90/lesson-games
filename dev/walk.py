"""Opens every Lesson Desk screen, one after another, for shots.py (pictures) and tests/design_check.py (the checker), so
both always look at the same screens. Same set-up as the tests: headless Chrome, app/index.html, mock-supabase.js.

    for v in walk(browser, "desk", "normal"):       # a group of screens, a seed
        for size, look in variants(v): v.show(size, look); ...

A view is open on v.pg at the iPad's size when it's handed over; show() turns the same screen to another size and look and
draws it again. A new screen or game: add it to the group it belongs to (a new game kind is picked up by itself, from the
app's TYPES and the sandbox's SBX_SEED; give it a line in STEPS so its middle is seen too)."""
import json, os, re, sys, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tests"))
import lg
from lg import HERE, JPG, MOCK, seed_db, seat_device, make_seat

SIZES = {"ipad":(1180, 820), "portrait":(820, 1180), "split":(590, 820), "phone":(390, 844), "desktop":(1440, 900)}
DARK = "dark"                 # the device's dark mode (no look): what home, the run sheet and the plan have for a dark look
LOOKS = ["bright", "bats", "chalk", "clouds", "pumpkins", "snow"]
GROUPS = ["desk", "lesson", "edit", "play1", "play2", "play3", "student", "live", "slides"]
CACHE = os.path.join(HERE, "shots", "fonts")

HOOK = """window.__W = { render:function(){ render(); }, go:go, startRun:startRun, finishRun:finishRun, getPack:getPack, TYPES:TYPES, scBuild:scBuild, sbxSeedPack:sbxSeedPack, slides:function(){ return sbxSlidesPack().slides; },
  setTd:function(i){ TD_SEL = i; render(); }, toast:toast, undoToast:undoToast, runs:function(){ return UI; } };\n"""
def app_html():
    a = lg.APP
    a = a.replace("window.__T={", HOOK + "window.__T={", 1); assert "window.__W" in a
    # the look the walk asks for, wherever a look applies (lesson pages and games)
    a, n = re.subn(r"function lookFor\(pack\)\{", "function lookFor(pack){ if(window.__LOOK && pack) return window.__LOOK;", a); assert n == 1
    return a
APP = None

# ---------- fonts: the page's own (Atkinson Hyperlegible, Baloo 2, Kalam), fetched once so widths are the real ones ----------
def font(url):
    os.makedirs(CACHE, exist_ok=True)
    f = os.path.join(CACHE, re.sub(r"[^A-Za-z0-9]", "_", url)[-150:])
    if not os.path.exists(f):
        try:
            rq = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"})
            data = urllib.request.urlopen(rq, timeout=20).read()
        except Exception as e:
            print("NOTE no web fonts (%s): the system's stand in" % e); data = b""
        tmp = f + ".%d" % os.getpid(); open(tmp, "wb").write(data); os.replace(tmp, f)
    return open(f, "rb").read()

def route(pg, plans=None):
    def h(r):
        u = r.request.url
        if u.startswith("https://fonts.googleapis.com/"): return r.fulfill(body=font(u), content_type="text/css", headers={"Access-Control-Allow-Origin":"*"})
        if u.startswith("https://fonts.gstatic.com/"): return r.fulfill(body=font(u), content_type="font/woff2", headers={"Access-Control-Allow-Origin":"*"})
        if u.endswith("/functions/v1/plan-doc"):
            d = json.loads(r.request.post_data or "{}").get("docId"); x = (plans or {}).get(d)
            return r.fulfill(body=json.dumps({"html":x, "name":"plan.docx", "modified":"2026-12-02T01:00:00Z"}), content_type="application/json") if x else r.fulfill(status=404, body="{}")
        if "/storage/v1/object/public/" in u: return r.fulfill(body=JPG, content_type="image/jpeg")
        if u.endswith("/app/supabase.js"): return r.fulfill(body=MOCK, content_type="application/javascript")
        if "/lesson-games/" in u: return r.fulfill(body=APP, content_type="text/html")
        return r.abort()
    pg.route("**/*", h)

# ---------- seeds ----------
def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
def key(title, *lines): return "<p><strong>" + esc("Key — " + title) + "</strong></p><p>" + "<br />".join(esc(x) for x in lines) + "</p>"
KEYPLAN = ("<h1>LP24 · Leo · Reading and homework</h1><h2>SEGMENT 1 — READING (~20 min, 17:00–17:20)</h2><h3>1A · Spinner (8 min, 17:00–17:08)</h3><p>Say: “Spin and ask.”</p>"
  + key("spinner questions", "SHAPE: cards · RULE: he must give the answer AND a clue",
        "crash | Q: What didn't Lin do before she crashed? | A: She didn't look around. | CLUE: Lin turns the corner without looking around. | P.14",
        "the city | Q: How does Lin feel about the city? | A: She likes it. | ACCEPT: happy / excited, with any clue | CLUE: jumps off the bus | P.13",
        "貓 | Q: 這是什麼？ | A: It's a cat — 一隻貓。 | NOTE: answer in English")
  + "<h3>1B · Steps (6 min, 17:08–17:14)</h3>" + key("steps", "SHAPE: list", "1 | A: Open the book. | P.3", "2 | Q: What next? | A: Find the picture of the bus. | ACCEPT: the bus page")
  + "<h3>1C · Fix-up (6 min, 17:14–17:20)</h3><table><tr><td>Word</td><td>Say</td></tr><tr><td>went</td><td>I went home.</td></tr></table>" + key("misses from LP23", "SHAPE: misses", "goed | A: went | NOTE: past of go", "he don't | A: he doesn't | CLUE: third person")
  + "<h2>SEGMENT 2 — HOMEWORK (~10 min, 17:20–17:30)</h2><h3>2A · HW27 check (10 min, 17:20–17:30)</h3><ul><li>Tick each one.</li><li>Ask for a reason once.</li></ul>"
  + key("HW27", "SHAPE: grid", "Part A | 1 ○ | 2 × | 3 × | 4 ○", "Part C | 1 D | 2 B | 3 A | 4 C | 5 A | 6 B | 7 D | 8 C | 9 C | 10 D | 11 A | 12 B", "Part 4 Reading | 17 A (MAIN) | 18 B (REF) | 19 C (NOT TRUE)",
        "SHAPE: cards", "13 | A: We are watching the battle. | NOTE: capital W, full stop", "NOTE: spread A4 B5 C5 D6"))
LONGKEY = KEYPLAN + "<h2>SEGMENT 3 — LONG KEY (~20 min)</h2><h3>3A · Everything at once (20 min)</h3>" + key("a long one, 又長又難的答案", "SHAPE: cards · RULE: every answer needs a full sentence, a clue from the text and the page number, or it doesn't count",
        *["%d internationalisation | Q: Why did the old fishing village change so much after the new harbour was built? 為什麼村子變了？ | A: Because the photographers and tourists came by underground train. 因為遊客來了。 | ACCEPT: any answer about tourists, photographers or the neighbourhood | CLUE: “responsibility”, second paragraph, last line | P.%d" % (i, i + 10) for i in range(1, 15)])
STRESS_NAME = "Maximilian-Alexander & Josephine"
def stress_blocks():
    """fit.py's own long content (its dict is read from the source: importing it would run the test)."""
    src = open(os.path.join(HERE, "fit.py"), encoding="utf-8").read(); ns = {}
    exec(src[src.index("LONG = "):src.index("VIEWS = ")], ns)
    b = dict(ns["blocks"], snakes="Maximilian-Alexander\nJosephine-Henrietta\nTeacher", hilo="Maximilian-Alexander\nJosephine-Henrietta", typhoon="Maximilian-Alexander\nJosephine-Henrietta\nTeacher", battleships="Maximilian-Alexander & Josephine\nTeacher")
    return b
def sheet(date_start, long=False):
    L = " with the very long name that a planning chat sometimes writes for internationalisation" if long else ""
    return {"lp":24, "start":date_start, "length":60, "format":"in person", "spine":"The Circle Case" + L, "flex":"spine not started by 17:15 → skip Hangman",
      "blocks":[{"label":"0 Arrival" + L, "mins":10, "material":"WS22 p.1", "lines":[{"type":"cue", "label":"0A Hello", "text":"and last week's words" + L}, {"type":"app", "label":"0B " + ("Hangman" if not long else "Hangman" + L), "game":"t1-hangman"}, {"type":"pages", "items":["p.1", "p.2", "p.3", "p.4"]}]},
                {"label":"1 SPINE Reading", "mins":25, "lines":[{"type":"trap", "spring":"Spell light, like a lamp." + L}, {"type":"score", "label":"1B Spelling score", "n":8, "tag":"Main · 6+"}, {"type":"words", "words":["night", "bright", "flew", "high", "neighbourhood"]}, {"type":"listen", "text":"past tense -ed" + L}, {"type":"done", "text":"six cards", "blanks":["Right", "Wrong"]}, {"type":"write", "label":"Best question"}, {"type":"clock", "text":"Break starts"}]},
                {"label":"2 Close", "mins":25, "lines":[{"type":"score", "label":"End check WS269 p.2", "tag":"Main · 3+ with item 1 or 3", "n":4}, {"type":"judge", "tag":"Main · 3/3 described, no banned word"}, {"type":"box", "text":"homework set"}]}],
      "asks":[{"label":"Did he read at home?", "options":["yes", "no", "a bit"]}]}
ROOM = "0123456789abcdef0123456789abcdef"
def make_db(browser, seed):
    """The showcase's lessons as ordinary ones (Leo, Mina, Ken & Ivy, Grace), plus Leo · LP24 with a game of every kind."""
    ctx = browser.new_context(); pg = ctx.new_page(); route(pg)
    pg.add_init_script("window.__MOCK = %s;" % json.dumps({"db":seed_db([]), "session":{"user":{"email":"t@x"}}}))
    pg.goto("https://sltimms90.github.io/lesson-games/app/"); pg.wait_for_function("window.__W && __T.STORE")
    b = json.loads(pg.evaluate("() => JSON.stringify({ sc:__W.scBuild(), solo:__W.sbxSeedPack({ id:'leo', name:'Leo', players:[] }), pair:__W.sbxSeedPack({ id:'mx', name:'Pair', players:['Pip', 'Pat'] }) })").replace("~sc-board", "b1").replace("~sc-", ""))
    ctx.close(); sc = b["sc"]
    games = b["solo"]["games"]; start = b["solo"]["runsheet"]["start"]; stu = "Leo"
    for g in games:
        if g["type"] == "snakes": g["options"]["boardId"] = "b1"
    if seed == "stress":
        S = stress_blocks(); stu = STRESS_NAME
        for g in games:
            g["block"] = S.get(g["type"], g["block"]); g["title"] += " with a very long title for internationalisation"
            if g["type"] == "bingo": g["options"] = {"show":"all", "cards":"Maximilian-Alexander, Josephine", "size":5, "call":"word"}
            if g["type"] == "phon" or g["type"] == "match": g["options"] = {}
            if g["type"] == "typhoon": g["options"].update(size=6, grid=[])
    extra = [dict(g, id=g["id"] + "-" + m, type="match", title=("Memory pairs" if m == "pairs" else "Sort them") , options={"mode":m}, block=g["block"] if m == "pairs" else "Rooms: kitchen, bedroom, bathroom\nThings: sofa, fridge, curtains, lamp") for g in games if g["type"] == "match" for m in ("pairs", "sort")]
    big = {"id":"every", "student":stu, "lp":24, "title":stu + " · LP24", "date":b["solo"]["date"], "source":"plan", "updatedAt":"x", "bank":b["solo"]["bank"], "games":games + extra, "liveRoom":ROOM,
           "runsheet":dict(sheet(start, seed == "stress"), **({"group":["Maximilian", "Josephine"]} if seed == "stress" else {})), "plan":{"docId":"1KeyPlanForTheDesignWalk_000001"},
           "materials":[{"t":"WS22 igh / i_e sort", "id":"1MaterialWS22_forthewalk_00001", "p":"p.1", "seg":["1"]}, {"t":"Night Kite (reader)" + (" with a very long file name for internationalisation" if seed == "stress" else ""), "id":"1MaterialReader_forthewalk_0001", "p":"p.1–5", "seg":["0", "2"]}]}
    plans = {k:v["html"] for k, v in json.load(open(os.path.join(HERE, "..", "showcase", "plans.json"), encoding="utf-8")).items()}
    plans["1KeyPlanForTheDesignWalk_000001"] = LONGKEY if seed == "stress" else KEYPLAN
    studs = [{"id":"leo", "name":"Leo"}, {"id":"mina", "name":"Mina"}, {"id":"ken-ivy", "name":"Ken & Ivy", "players":["Ken", "Ivy"]}, {"id":"grace", "name":"Grace"}]
    if seed == "stress": studs.append({"id":"maximilian-alexander-josephine", "name":STRESS_NAME, "players":["Maximilian-Alexander", "Josephine"]})
    for p in sc["packs"]:   # two lessons with nothing owed about them: one marked by hand, one never marked in the app
        p["runsheet"].pop("flex", None)
    db = seed_db([big] + sc["packs"], studs, sc["results"])
    for s in sc["sheets"]: db["sheets"][s["id"]] = {"id":s["id"], "data":s}
    db["phaseb"] = {r["pack_id"]:r for r in sc["phaseb"][:-3]}
    if db["phaseb"]: list(db["phaseb"].values())[-1]["by"] = "manual"
    db["packs"]["old"] = {"id":"old", "data":{"id":"old", "student":"Grace", "lp":3, "title":"Grace · LP3", "date":"2026-11-02", "updatedAt":"x", "games":[]}}
    db["sheets"]["every"] = {"id":"every", "data":{"id":"every", "packId":"every", "updatedAt":"x", "marks":{}}}
    return {"db":db, "plans":plans, "stu":stu, "games":[(g["id"], g["type"]) for g in big["games"]]}

# ---------- a view ----------
class View:
    def __init__(self, pg, name, side="t", game=False, looks=False, redraw=True, phone=True):
        self.pg, self.name, self.side, self.game, self.looks, self.redraw = pg, name, side, game, looks, redraw
    def show(self, size, look):
        w, h = SIZES[size]; pg = self.pg
        pg.set_viewport_size({"width":w, "height":h})
        pg.emulate_media(color_scheme="dark" if look == DARK else "light", reduced_motion="reduce")
        pg.evaluate("l => { window.__LOOK = l; }", look if self.looks and look != DARK else "bright" if self.looks else "")
        if self.redraw: pg.evaluate("__W.render()")
        else: pg.evaluate("l => { const r = document.documentElement; if (l && l !== 'bright') r.setAttribute('data-look', l); else r.removeAttribute('data-look'); }", look if self.looks and look != DARK else "")
        pg.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))"); pg.wait_for_timeout(40)
def variants(v, full=False):
    """(size, look) pairs: every size in the default and one dark look; the other looks where full (lesson page, a quiz, a board game)."""
    dark = "bats" if v.looks else DARK
    out = [(s, l) for l in ("bright", dark) for s in SIZES]
    base = v.name.split("/")[-1]
    if v.looks and (full or base in ("lesson", "quiz-start", "quiz-mid", "hilo-start", "hilo-mid")): out += [(s, l) for l in LOOKS if l not in ("bright", "bats") for s in ("ipad", "phone")] + [("ipad", DARK)]
    return out

# ---------- the middle of each game: taps, then a look (a tuple is (selector, text to type)) ----------
STEPS = {
 "bingo":["[data-a=bg-next]", "[data-a=bg-next]"], "hangman":["[data-c=e]", "[data-c=z]", "[data-c=a]", "[data-c=x]"], "anagrams":["[data-a=an-tile]", "[data-a=an-tile]"], "wheel":["[data-a=wh-spin]", 3500], "slot":["[data-a=sl-spin]", 3000],
 "quiz":["[data-a=qz-ans]", 400], "taboo":["[data-a=tb-show]"], "auction":["[data-a=au-call]", "[data-a=au-mark]"], "spelling":[("#spIn", "kitchin"), "[data-a=sp-submit]", 1100], "cards":["[data-a=fc-flip]"],
 "typeit":[("main input", "kitchin"), "[data-a=ty-check]"], "match":["[data-a=mu-tile]", "[data-a=mu-slot]", "[data-a=mu-tile]", "[data-a=mp-tile]", "[data-a=mp-tile]:not(.open)"], "whack":["[data-a=wh-start]", 900], "cross":["[data-a=cw-pick]"],
 "snakes":["[data-a=sn-roll]", 2800], "hilo":["[data-a=hl-call]", 900], "build":["[data-a=bd-put]", "[data-a=bd-put]"], "spot":["[data-a=se-tap]"], "odd":["[data-a=od-tap]"], "dice":["[data-a=sd-roll]", 900], "phon":["[data-a=ph-put]"], "listen":["[data-a=ls-put]", "[data-a=ls-put]"],
 "typhoon":["[data-a=tp-unlock]", "[data-a=tp-pick]", 700], "battleships":["[data-a=bs-random]", "[data-a=bs-ready]", "[data-a=bs-let]", ".bs-shots [data-a=bs-fire]", 400], "td":["[data-a=td-go]"]}
STEPS2 = {"hangman":["[data-a=hm-show]"], "anagrams":["[data-a=an-show]"], "match":["[data-a=mu-check]"], "build":["[data-a=bd-show]"], "spot":["[data-a=se-show]"], "taboo":["[data-a=tb-out]", "[data-a=tb-show]", "[data-a=tb-out]"], "auction":["[data-a=au-next]"],
          "quiz":["[data-a=qz-next]", "[data-a=qz-betopen]"], "td":["[data-a=td-start]", 700, "[data-a=pause]"], "cross":["[data-a=cw-check]"]}
def tap(pg, steps):
    for s in steps:
        if isinstance(s, int): pg.wait_for_timeout(s); continue
        sel, txt = s if isinstance(s, tuple) else (s, None)
        l = pg.locator(sel + ":visible:not([disabled])")
        if not l.count(): continue
        try: l.first.fill(txt, timeout=1200) if txt is not None else l.first.click(timeout=1200)
        except Exception: pass
        pg.wait_for_timeout(90)

# ---------- the walk ----------
def teacher(ctx, S, errs, session=True):
    pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); route(pg, S["plans"])
    pg.add_init_script("window.__MOCK = %s;" % json.dumps({"db":S["db"], "session":{"user":{"email":"t@x"}, "access_token":"TOK"} if session else None}))
    pg.goto("https://sltimms90.github.io/lesson-games/app/"); return pg
def ipad(pg, look=""):
    pg.set_viewport_size({"width":1180, "height":820}); pg.evaluate("window.__LOOK = ''")
def ui(pg, js): pg.evaluate("() => { const U = __T.UI; %s; __W.render(); }" % js); pg.wait_for_timeout(120)
def play(pg, gid): ipad(pg); pg.evaluate("id => { const p = __W.getPack('every'); __W.startRun(p, p.games.find(g => g.id === id)); }", gid); pg.wait_for_timeout(250)
def walk(browser, group, seed="normal", only=None):
    global APP
    if APP is None: APP = app_html(); lg.APP = APP
    lg.route = route   # the seat's and student's pages: the same fonts and hooks
    S = make_db(browser, seed); errs = []
    ctx = browser.new_context(viewport={"width":1180, "height":820}, has_touch=True, reduced_motion="reduce")
    ctx.route("**/*", lambda r: r.abort())   # a page of its own (a Drive link opened in a new tab) goes nowhere
    try:
        for v in WALKS[group](ctx, S, errs):
            v.name = ("" if seed == "normal" else "stress/") + v.name
            if only and not any(o in v.name for o in only): continue
            yield v
    finally:
        ctx.close()
    if errs: print("FAIL page errors in %s: %s" % (group, errs[:4]))

def w_desk(ctx, S, errs):
    pg = teacher(ctx, S, errs, session=False); pg.wait_for_selector("[data-a=sb-send]"); yield View(pg, "desk/sign-in"); pg.close()
    pg = teacher(ctx, S, errs); pg.wait_for_selector("#stuSec"); pg.wait_for_timeout(400)
    ps = [p["data"] for p in S["db"]["packs"].values()]
    play(pg, S["games"][0][0]); ipad(pg); pg.evaluate("__W.go('home')")
    yield View(pg, "desk/home")
    ipad(pg); pg.evaluate("document.getElementById('stuSec').open = true"); pg.wait_for_timeout(80); yield View(pg, "desk/home-students")
    ipad(pg); pg.click("[data-a=day-next]"); yield View(pg, "desk/home-no-lessons")
    ipad(pg); pg.click("[data-a=seat-open]"); pg.wait_for_timeout(150)
    if pg.locator("[data-a=seat-new]").count(): pg.click("[data-a=seat-new]"); pg.wait_for_timeout(400)
    yield View(pg, "desk/ipad-link"); ipad(pg); pg.click("[data-a=seat-close]")
    pg.click("[data-a=newpack]"); yield View(pg, "desk/new-lesson"); ipad(pg); pg.click("[data-a=cancelpack]")
    pg.evaluate("s => { __T.UI.student = s; __W.go('student'); }", "Leo"); pg.wait_for_timeout(100); yield View(pg, "desk/student")
    ipad(pg); pg.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)"); yield View(pg, "desk/student-open", redraw=False)
    ipad(pg); pg.evaluate("__W.go('phaseb')"); pg.wait_for_timeout(100); yield View(pg, "desk/phase-b")
    ipad(pg); pg.evaluate("() => { __W.render(); document.querySelectorAll('details').forEach(d => d.open = true); }"); yield View(pg, "desk/phase-b-open", redraw=False)
    ipad(pg); pg.evaluate("__W.go('home')"); pg.click("[data-a=tst-open-page]"); pg.wait_for_timeout(400); pg.click("[data-a=tst-reset]"); pg.click("[data-a=tst-reset-go]"); pg.wait_for_timeout(1200)
    pg.evaluate("document.querySelectorAll('.toast').forEach(e => e.remove())"); yield View(pg, "desk/test-sandbox")
    ipad(pg); pg.click("[data-a=tst-reset]"); yield View(pg, "desk/test-sandbox-ask")
    pg.evaluate("__W.toast('Saved.')"); yield View(pg, "desk/toast", redraw=False)

def w_lesson(ctx, S, errs):
    pg = teacher(ctx, S, errs); pg.wait_for_selector("#stuSec"); pg.wait_for_timeout(400)
    pg.evaluate("() => { __T.UI.packId = 'every'; __W.go('pack'); }"); pg.wait_for_timeout(200)
    yield View(pg, "lesson/lesson", looks=True)
    # a lesson with results (and one game left part-way), and its menus
    pid = "leo-lp22"
    pg.evaluate("i => { __T.UI.packId = i; __W.go('pack'); const p = __W.getPack(i); __W.startRun(p, p.games[0]); __T.UI.packId = i; __W.go('pack'); }", pid); pg.wait_for_timeout(200)
    yield View(pg, "lesson/lesson-played", looks=True)
    ipad(pg); pg.evaluate("() => { __W.render(); document.querySelector('.gmenu').open = true; }"); yield View(pg, "lesson/card-menu", looks=True, redraw=False)
    ipad(pg); pg.evaluate("() => { __W.render(); ['advSec', 'lookSec', 'rsPasteSec'].forEach(i => { const d = document.getElementById(i); if (d) d.open = true; }); }"); pg.wait_for_timeout(80); yield View(pg, "lesson/advanced-look-open", looks=True)
    ipad(pg); pg.evaluate("document.getElementById('advSec').open = false"); pg.wait_for_timeout(60)
    pg.click("[data-a=gpick]"); pg.wait_for_timeout(100); yield View(pg, "lesson/add-a-game", looks=True)
    ipad(pg); pg.evaluate("document.getElementById('pickMore').open = true"); pg.wait_for_timeout(60); yield View(pg, "lesson/add-a-game-more", looks=True)
    ipad(pg); pg.click("[data-a=pick-tile][data-k=spell]"); pg.wait_for_timeout(80); yield View(pg, "lesson/quick-game", looks=True)
    ipad(pg); pg.click("[data-a=pick-close]")
    pg.click("[data-a=clink]"); pg.wait_for_timeout(400); yield View(pg, "lesson/class-link", looks=True); ipad(pg); pg.click("[data-a=clink-close]")
    pg.evaluate("document.querySelector('[data-a=slink]').click()"); pg.wait_for_selector("#slinkUrl"); yield View(pg, "lesson/homework-link", looks=True); ipad(pg); pg.click("[data-a=slink-close]")
    pg.evaluate("document.querySelector('[data-a=sres-open]').click()"); pg.wait_for_timeout(80); yield View(pg, "lesson/add-result", looks=True); ipad(pg); pg.evaluate("document.querySelector('[data-a=sres-close]').click()")
    pg.evaluate("document.querySelector('[data-a=editpack]').click()"); pg.wait_for_timeout(80); yield View(pg, "lesson/lesson-details", looks=True); ipad(pg); pg.click("[data-a=cancelpack]")
    # run sheet: fresh, marked, finished, the finish question
    pg.evaluate("() => { __T.UI.packId = 'every'; __W.go('sheet'); }"); pg.wait_for_timeout(200); yield View(pg, "lesson/run-sheet")
    ipad(pg)
    for s in ("[data-a=rs-tick]", "[data-a=rs-tick]"): pg.locator(s).first.click(); pg.wait_for_timeout(60)
    pg.locator("[data-a=rs-tick]").nth(1).click(); pg.wait_for_timeout(60)
    for s in ("[data-a=rs-set][data-v=r]", "[data-a=rs-word]", "[data-a=rs-nd]", "[data-a=rs-car]", "[data-a=rs-set][data-v=part]", "[data-a=rs-plan]", "[data-a=rs-skip]"):
        if pg.locator(s).count(): pg.locator(s).last.click(); pg.wait_for_timeout(60)
    yield View(pg, "lesson/run-sheet-marked")
    ipad(pg); pg.click("[data-a=rs-finish]"); pg.wait_for_timeout(80); yield View(pg, "lesson/run-sheet-finish"); ipad(pg); pg.click("[data-a=rs-gaps]"); pg.wait_for_timeout(80); yield View(pg, "lesson/run-sheet-gaps")
    pg.evaluate("i => { __T.UI.packId = i; __W.go('sheet'); }", pid); pg.wait_for_timeout(150); yield View(pg, "lesson/run-sheet-done")
    # plan: folded, every key open, outline, files, HW key; the ordinary showcase plan
    ipad(pg); pg.evaluate("() => { __T.UI.packId = 'every'; __W.go('plan'); }"); pg.wait_for_selector("#plDoc details", timeout=6000); pg.wait_for_timeout(150); yield View(pg, "lesson/plan")
    ipad(pg); pg.evaluate("() => { __W.render(); document.querySelectorAll('#plDoc details').forEach(d => d.open = true); }"); yield View(pg, "lesson/plan-keys-open", redraw=False)
    ipad(pg); pg.evaluate("__W.render()"); pg.click("[data-a=pl-outline]"); pg.wait_for_timeout(80); yield View(pg, "lesson/plan-outline"); ipad(pg); pg.click("[data-a=pl-outline-x]")
    pg.click("[data-a=pl-files]"); pg.wait_for_timeout(80); yield View(pg, "lesson/files", redraw=False); ipad(pg)
    pg.evaluate("() => { const e = document.querySelector('.overlay [data-a=pl-files-x]:not(a), .overlay [data-a=pl-files]'); if (e) e.click(); }"); pg.wait_for_timeout(80)
    pg.evaluate("() => { __T.UI.packId = 'leo-lp23'; __W.go('plan'); }"); pg.wait_for_selector("#plDoc h2", timeout=6000); pg.wait_for_timeout(150); yield View(pg, "lesson/plan-ordinary")
    ipad(pg); pg.evaluate("() => { __T.UI.packId = 'old'; __W.go('plan'); }"); pg.wait_for_timeout(150); yield View(pg, "lesson/plan-no-link")
    # my card (printed bingo)
    ipad(pg); pg.evaluate("() => { __T.UI.packId = 'every'; __W.go('pack'); }"); pg.evaluate("document.querySelector('[data-a=bgmine]').click()"); pg.wait_for_timeout(100); yield View(pg, "lesson/my-card", looks=True)

def w_edit(ctx, S, errs):
    pg = teacher(ctx, S, errs); pg.wait_for_selector("#stuSec"); pg.wait_for_timeout(400)
    pg.evaluate("() => { __T.UI.packId = 'every'; __W.go('pack'); }"); pg.wait_for_timeout(200)
    for gid, ty in S["games"]:
        if gid.count("-") > 1: continue
        ipad(pg); pg.evaluate("g => { document.querySelector('[data-a=editgame][data-g=\"' + g + '\"]').click(); }", gid); pg.wait_for_timeout(120)
        yield View(pg, "edit/" + ty, looks=True, redraw=False)
        ipad(pg); pg.click("[data-a=cancelgame]"); pg.wait_for_timeout(80)

def w_play(part):
    def w(ctx, S, errs):
        pg = teacher(ctx, S, errs); pg.wait_for_selector("#stuSec"); pg.wait_for_timeout(400)
        G = S["games"]; n = len(G)
        for gid, ty in G[part * n // 3:(part + 1) * n // 3]:
            nm = "play/" + ty + ("-" + gid.split("-")[-1] if gid.count("-") > 1 else "")
            play(pg, gid); yield View(pg, nm + "-start", game=True, looks=True)
            ipad(pg); pg.evaluate("__W.render()"); tap(pg, STEPS.get(ty, [])); yield View(pg, nm + "-mid", game=True, looks=True)
            if ty == "td":
                ipad(pg); pg.evaluate("__W.setTd(0)"); pg.wait_for_timeout(120); yield View(pg, nm + "-build-menu", game=True, looks=True); pg.evaluate("__W.setTd(-1)")
            if ty in STEPS2: ipad(pg); pg.evaluate("__W.render()"); tap(pg, STEPS2[ty]); yield View(pg, nm + "-after", game=True, looks=True)
            if ty in ("hangman", "spelling", "typhoon", "battleships", "td", "bingo", "snakes"): ipad(pg); ui(pg, "U.run.paused = false; U.settingsOpen = true"); yield View(pg, nm + "-settings", game=True, looks=True); ui(pg, "U.settingsOpen = false")
            if ty in ("quiz", "typhoon"): ipad(pg); ui(pg, "U.finishAsk = true"); yield View(pg, nm + "-finish-ask", game=True, looks=True); ui(pg, "U.finishAsk = false")
            if ty == "quiz": ipad(pg); ui(pg, "U.run.paused = true"); yield View(pg, nm + "-paused", game=True, looks=True); ui(pg, "U.run.paused = false")
            if ty == "snakes": ipad(pg); pg.click("[data-a=challenge]"); pg.wait_for_timeout(150); yield View(pg, nm + "-challenge", game=True, looks=True); ipad(pg); tap(pg, ["[data-a=ch-mark]"])
            if ty == "typhoon": ipad(pg); tap(pg, ["[data-a=spad-open]"]); yield View(pg, nm + "-score-pad", game=True, looks=True); ipad(pg); tap(pg, ["[data-a=spad-close]"])
            if ty == "hangman": ipad(pg); pg.evaluate("__W.undoToast && __W.undoToast('Saved')"); yield View(pg, nm + "-undo-toast", game=True, looks=True, redraw=False)
            ipad(pg); pg.evaluate("__W.finishRun()"); pg.wait_for_timeout(150); yield View(pg, "play/" + nm.split("/")[1] + "-result", looks=True)
    return w

LIVE2 = ["bingo", "battleships", "typhoon", "spelling", "taboo", "snakes", "hilo", "td"]
def class_url(pg):
    pg.evaluate("() => { __T.UI.packId = 'every'; __W.go('pack'); }"); pg.wait_for_timeout(200); pg.click("#clsBar [data-a=clink]"); pg.wait_for_selector("#slinkUrl"); u = pg.input_value("#slinkUrl"); pg.click("[data-a=clink-close]"); return u
def live_play(t, s, gid):
    ipad(t); ipad(s)
    if t.evaluate("__T.UI.view") == "play": t.click("header [data-a=lesson]"); t.wait_for_timeout(200)
    t.evaluate("() => { __T.UI.packId = 'every'; __W.go('pack'); }"); t.wait_for_timeout(100)
    t.evaluate("id => { const b = document.querySelector('[data-a=play][data-g=\"' + id + '\"]') || document.querySelector('[data-a=play-resume][data-k$=\"|' + id + '\"]'); b.click(); }", gid)
    try: s.wait_for_function("id => __T.UI.view === 'play' && __T.UI.run && __T.UI.run.gameId === id", arg=gid, timeout=6000)
    except Exception: print("FAIL %s didn't reach the student's screen" % gid)
    s.wait_for_timeout(300)
def spage(ctx, url, S, errs, db=False):
    pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append("S: " + str(e))); route(pg)
    if db: pg.add_init_script("window.__MOCK = %s;" % json.dumps({"db":db}))
    pg.goto(url); return pg
def w_student(ctx, S, errs):
    t = teacher(ctx, S, errs); t.wait_for_selector("#stuSec"); t.wait_for_timeout(400); url = class_url(t)
    s = spage(ctx, url, S, errs); s.wait_for_function("document.body.innerText.includes('Waiting for your teacher')", timeout=6000); yield View(s, "student/waiting", side="s", looks=True)
    b = spage(ctx, "https://sltimms90.github.io/lesson-games/#c=broken", S, errs); b.wait_for_timeout(300); yield View(b, "student/broken-link", side="s", redraw=False); b.close()
    for gid, ty in S["games"]:
        if ty in LIVE2: continue
        nm = "student/" + ty + ("-" + gid.split("-")[-1] if gid.count("-") > 1 else "")
        live_play(t, s, gid); yield View(s, nm + "-start", side="s", game=True, looks=True)
        ipad(s); s.evaluate("__W.render()"); tap(s, STEPS.get(ty, [])); tap(t, STEPS.get(ty, [])) if not s.locator("main button:not([disabled])").count() else None; yield View(s, nm + "-mid", side="s", game=True, looks=True)
        if ty == "quiz":
            ipad(t); t.click("header [data-a=finish-ask]"); t.click("[data-a=finish]"); s.wait_for_timeout(600); yield View(s, "student/well-done", side="s", looks=True)
    # a homework link start to finish
    t.evaluate("() => { __T.UI.packId = 'leo-lp22'; __W.go('pack'); }"); t.wait_for_timeout(150)
    ipad(t); t.evaluate("() => { __W.render(); document.querySelector('[data-a=slink]').click(); }"); t.wait_for_selector("#slinkUrl"); u = t.input_value("#slinkUrl"); db = t.evaluate("JSON.parse(JSON.stringify(__MOCK.db))")
    h = spage(ctx, u, S, errs, db); h.wait_for_selector("[data-a=s-start]"); yield View(h, "student/homework-start", side="s", looks=True)
    ipad(h); h.click("[data-a=s-start]"); h.wait_for_timeout(300); yield View(h, "student/homework-play", side="s", game=True, looks=True)
    ipad(h); tap(h, ["[data-c=e]", "[data-a=hm-show]"]); h.click("[data-a=finish-ask]"); h.wait_for_timeout(100); yield View(h, "student/homework-finish-ask", side="s", game=True, looks=True)
    ipad(h); h.click("[data-a=finish]"); h.wait_for_timeout(600); yield View(h, "student/homework-done", side="s", looks=True)
    # the iPad's own link
    ipad(t); t.click("[data-a=slink-close]"); t.evaluate("__W.go('home')"); t.wait_for_timeout(100); seat = make_seat(t); i = seat_device(ctx, seat, errs); i.wait_for_timeout(700); yield View(i, "student/ipad-link", side="s", looks=True)
def w_live(ctx, S, errs):
    t = teacher(ctx, S, errs); t.wait_for_selector("#stuSec"); t.wait_for_timeout(400); url = class_url(t)
    s = spage(ctx, url, S, errs); s.wait_for_timeout(800); yield View(t, "live/lesson-connected", looks=True)
    for gid, ty in S["games"]:
        if ty not in LIVE2: continue
        live_play(t, s, gid)
        yield View(t, "live/%s-start-T" % ty, game=True, looks=True); yield View(s, "live/%s-start-S" % ty, side="s", game=True, looks=True)
        ipad(t); ipad(s); t.evaluate("__W.render()"); s.evaluate("__W.render()")
        if ty == "battleships": tap(s, STEPS[ty][:2]); s.wait_for_timeout(300)
        if ty in ("spelling", "td"): tap(s, STEPS[ty] + (STEPS2["td"][:2] if ty == "td" else []))
        else: tap(t, STEPS[ty][:1] if ty == "typhoon" else STEPS[ty]); s.wait_for_timeout(400); tap(s, STEPS[ty][1:] if ty == "typhoon" else [])
        t.wait_for_timeout(600)
        yield View(t, "live/%s-mid-T" % ty, game=True, looks=True); yield View(s, "live/%s-mid-S" % ty, side="s", game=True, looks=True)
def w_slides(ctx, S, errs):
    """Presentation: the sample lesson's slides on both screens, then full screen on Sam's own (30 Dec)."""
    t = teacher(ctx, S, errs); t.wait_for_selector("#stuSec"); t.wait_for_timeout(400)
    # its slides go on the every-game lesson, so the class link is that one's
    t.evaluate("() => { const p = __W.getPack('every'); p.slides = JSON.parse(JSON.stringify(__W.slides())); p.runsheet = null; }"); url = class_url(t)
    t.evaluate("() => { const p = __W.getPack('every'); p.runsheet = { student:p.student, lp:p.lp, start:'17:00', length:10, blocks:[{ label:'1 A', mins:10, lines:[{ type:'cue', label:'1A Show', slide:'s1' }, { type:'cue', label:'1B Next', slide:'s2' }] }] }; }")
    def opn(pg): pg.evaluate("() => { document.getElementById('slAll').open = true; }"); pg.wait_for_timeout(60)   # the slides are folded away at first
    yield View(t, "slides/lesson-section", looks=True); opn(t); yield View(t, "slides/lesson-open", looks=True)
    n = t.evaluate("__W.getPack('every').slides.length")
    def last(pg):
        for _ in range(12):
            if " left" not in pg.inner_text("#slLeft"): break
            if pg.locator("[data-a=sw-next]").is_disabled(): break
            pg.click("[data-a=sw-next]"); pg.wait_for_timeout(60)
    s = spage(ctx, url, S, errs); s.wait_for_function("document.body.innerText.includes('Waiting for your teacher')", timeout=6000); t.wait_for_timeout(300)
    for i in range(1, n + 1):
        ipad(t); ipad(s); t.evaluate("__W.render()"); opn(t); t.click("#slSec [data-id=s%d]" % i); t.wait_for_timeout(400); last(t); s.wait_for_timeout(300)
        yield View(t, "slides/s%d-T" % i, looks=True); yield View(s, "slides/s%d-S" % i, side="s", game=True, looks=True)
        ipad(t); t.evaluate("__W.render()"); t.click("[data-a=sw-close]"); t.wait_for_timeout(150)
    # opened again: the offer to carry on; then the run sheet with the slide still up
    ipad(t); t.evaluate("__W.render()"); opn(t); t.click("#slSec [data-id=s1]"); t.wait_for_timeout(300); yield View(t, "slides/carry-on-T", looks=True)
    ipad(t); t.evaluate("__W.render()"); t.click("header [data-a=sw-to][data-v=sheet]"); t.wait_for_timeout(200); yield View(t, "slides/bar-sheet")
    ipad(t); t.evaluate("__W.render()"); t.click("[data-a=nav-games]"); t.wait_for_timeout(200); yield View(t, "slides/bar-lesson", looks=True)
    ipad(t); t.evaluate("__W.render()"); t.click("[data-a=sw-return]"); t.wait_for_timeout(100); t.evaluate("() => { __T.UI.sl.mode = 'full'; __W.render(); }"); yield View(t, "slides/joined", side="s", game=True, looks=True)
    ipad(t); t.evaluate("__W.render()"); t.click("[data-a=sw-close]"); t.wait_for_timeout(150)
    s.close(); t.wait_for_timeout(400); t.evaluate("() => { __T.LIVE.peers = 0; __W.render(); }")
    opn(t); t.click("#slSec [data-id=s1]"); t.wait_for_timeout(300); yield View(t, "slides/alone", side="s", game=True, looks=True)
    ipad(t); t.evaluate("__W.render()"); t.click("[data-a=sw-peek]"); t.wait_for_timeout(100); yield View(t, "slides/alone-peek", game=True, looks=True)
WALKS = {"slides":w_slides, "desk":w_desk, "lesson":w_lesson, "edit":w_edit, "play1":w_play(0), "play2":w_play(1), "play3":w_play(2), "student":w_student, "live":w_live}
