"""30 Dec: "Show it" slides (packs.data.slides). Sam's screen moves them, the student's screen follows.
  - the lesson page's Presentation entry, above the games; no slides (no key, empty, junk) = the page exactly as before
  - class link and iPad seat: a grammar slide one move per tap, Back undoes one tap, the student follows; Next goes on to the
    next slide, Back to the one before, any slide by name; ✕ puts back what was there (waiting screen, a game, a result);
    a student's reload, a dropped seat, a teacher's reload and a second teacher tab all end up on the right screen
  - the student's screen can't move anything: only the sound tiles answer a tap
  - say, part, source, img.source, img.search and unknown fields: in no message, nowhere on the student's page or its storage
  - Sam alone: full screen, right half on, left half back, arrow keys, the ⋯ corner peeks at his lines without moving
  - pictures: a dead link never makes a broken picture; Find a picture; a pasted link shows at once, survives a re-save of the
    lesson and a reload, and can be taken back; data:, http: and web-page links; YouTube and other clips
  - the plan's "Show it — [title]" and the run sheet's "slide" key open the right slide and tick nothing
  - the results row: which were shown and first when, and in no score, history, points, missed word or Phase B
  - 1 Jan 2027: the plan and run sheet with the slide still up (same step, a bar with the way back), and carrying on a slide opened
    again; the student's page says when its picture failed (slp); a double tap stops at the next slide; a look before the lesson
    isn't "shown"; a button when a student joins a full-screen slide; grammar steps one under the other
  - guests and homework links; fit in fit.py, poisoned messages in hostile.py"""
import json, os, re, datetime
import lg
lg.APP = lg.APP.replace("var SL_GRACE = 8000", "var SL_GRACE = 1200", 1).replace("var SEAT_HOLD = 90000;", "var SEAT_HOLD = 1500;", 1)
lg.APP = lg.APP.replace("window.__T={", "window.__T={get SLLOG(){return SLLOG},slPub:slPub,slBeats:slBeats,slClip:slClip,slUrl:slUrl,slPasted:slPasted,slLetters:slLetters,slStress:slStress,backupData:backupData,lessonResultsText:lessonResultsText,lessonPoints:lessonPoints,pbSignal:pbSignal,getPack:getPack,get RAW(){return RAW},scopeApply:scopeApply,", 1)
HOP = "Date.now() - SLP.hop.at < SL_HOP"; assert lg.APP.count(HOP) == 1 and "SL_HOP = 400" in lg.APP
lg.APP = lg.APP.replace(HOP, "Date.now() - SLP.hop.at < (window.__hop || 0)", 1)   # off, so the other checks can tap quickly; the real 400 ms in its own section
assert lg.APP.count("var FOLD = {};") == 1; lg.APP = lg.APP.replace("var FOLD = {};", "var FOLD = { slAll:true };", 1)   # the lesson page's list of slides, opened out (shut at first: slides_taps.py)
from lg import *
TODAY = datetime.date.today().isoformat(); TOMORROW = (datetime.date.today() + datetime.timedelta(days=1)).isoformat()
ROOM = "c" * 32; SHOTS = os.path.join(HERE, "shots"); os.makedirs(SHOTS, exist_ok=True)
S1 = {"id":"s1", "layout":"grammar", "title":"One of us or all of us?", "part":"PARTSECRET 1A", "say":["SAYSECRET count the people.", "SAYSECRET whose is it?"], "note":"NOTESECRET",
      "examples":["I love my stadium. Dad helps me.", "We love our stadium. Dad helps us."], "moves":["I → We", "my → our", "me → us"], "right":"Coach Lin helps us.", "wrong":"Coach Lin helps we.",
      "zh":{"zh":"教練幫我們。", "en":"我們 = we / us", "why":"NOTESECRET"}, "edge":{"test":"A blank after a verb: us, never we.", "key":"NOTESECRET"}}
S2 = {"id":"s2", "layout":"word", "title":"A new word", "part":"2A", "say":["SAYSECRET a canal."], "word":"canal", "stress":"ca**NAL**", "img":{"url":"https://pics.example.org/ok.jpg", "source":"SOURCESECRET", "search":"SEARCHSECRET canal boat"}, "sentence":"Boats go along the canal."}
S3 = {"id":"s3", "layout":"word", "title":"A dead picture", "say":["SAYSECRET"], "word":"lighthouse", "stress":"LIGHThouse", "img":{"url":"https://pics.example.org/dead.jpg", "source":"SOURCESECRET", "search":"SEARCHSECRET lighthouse"}, "sentence":"It helps ships."}
S4 = {"id":"s4", "layout":"sound", "title":"Two letters, one sound", "say":[], "letters":"oa", "words":["boat", "coat", "road", "toast"]}
S5 = {"id":"s5", "layout":"topic", "title":"Bangkok's water roads", "say":["SAYSECRET look."], "img":{"url":"https://pics.example.org/ok2.jpg", "source":"SOURCESECRET"}, "ask":"What are they selling?", "story":["Long ago, Bangkok had more canals than roads.", "People went to school by boat."], "source":"https://example.org/SOURCESECRET"}
S6 = {"id":"s6", "layout":"skill", "title":"Give a reason", "say":["SAYSECRET listen."], "why":"A reason is a conversation.", "turn":["I like the garden best.", "It’s quiet."], "tip":"Then ask back."}
S7 = {"id":"s7", "layout":"edge", "title":"Before you go", "page":"SB P.25", "say":"SAYSECRET one string.", "edge":{"watch":{"right":"There are two lamps.", "wrong":"There have two lamps."}, "real":"There’s two lamps.", "test":"Look at the noun."}}
SLIDES = [S1, S2, S3, S4, S5, S6, S7]
SECRETS = ["SAYSECRET", "SOURCESECRET", "SEARCHSECRET", "NOTESECRET", "PARTSECRET", "TAPE"]
SHEET = {"student":"Mia", "lp":9, "date":TODAY, "start":"00:00", "length":40, "format":"online", "blocks":[
  {"label":"0 Arrival", "mins":10, "lines":[{"type":"cue", "label":"0A Hello"}, {"type":"cue", "label":"0B Gone", "slide":"s99"}]},
  {"label":"1 Grammar", "mins":20, "lines":[{"type":"cue", "label":"1A One of us", "slide":"s1"}, {"type":"cue", "label":"1B Words", "slide":"s2"}, {"type":"app", "label":"1B Castle words", "game":"g1"}, {"type":"box", "text":"tip given", "slide":"s7"}]}]}
GAMES = [{"id":"g1", "type":"hangman", "title":"Castle words", "block":"cat | a pet that says meow\ndog | a pet that barks", "options":{}}, {"id":"g2", "type":"cards", "title":"Rooms", "block":"you cook here = kitchen\nyou sleep here = bedroom", "options":{}}]
MIA = {"id":"mia-lp9", "student":"Mia", "lp":9, "title":"Mia · LP9", "date":TODAY, "updatedAt":"x", "games":GAMES, "slides":SLIDES, "runsheet":SHEET, "plan":{"docId":"1PlanOfTheSlidesTest_0000001"}, "liveRoom":ROOM}
PLAIN = {"id":"ben-lp2", "student":"Ben", "lp":2, "title":"Ben · LP2", "date":TODAY, "updatedAt":"x", "games":GAMES}
PLAN = ("<h1>LP9 · Mia</h1><h2>SEGMENT 1 — GRAMMAR (~20 min, 17:10–17:30)</h2><h3>1A · Show it — One of us or all of us? (5 min)</h3><p>Say it slowly.</p>"
  "<h3>1B · Words (5 min)</h3><p>First: <strong>Show it</strong> — A new <em>word</em>. Then the sheet.</p><p>Show it – “Bangkok’s water roads”, and Show it - Give a reason</p>"
  "<ul><li>Show it — Not a slide at all</li><li>Lesson Games “Castle words”</li></ul>")
def guest(ctx, db, errs):
    """A guest's page: signed in as an email on the guest list (mock-supabase.js copies the database's guest rules)."""
    pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append("G: " + str(e))); route(pg)
    pg.add_init_script("window.__MOCK = %s;" % json.dumps({"session":{"user":{"email":"friend@example.com"}}, "teacher":False, "guest":True, "db":db})); pg.goto("https://sltimms90.github.io/lesson-games/app/"); return pg
def ev(pg, js, arg=None): return pg.evaluate(js, arg) if arg is not None else pg.evaluate(js)
PICS = []
def pics(pg):
    """The slides' pictures: ok*.jpg load, everything else on that host is a 404; YouTube and Google answer with a blank page."""
    def h(r):
        u = r.request.url; PICS.append((u, dict(r.request.headers)))
        if "/ok" in u or "/pasted" in u: return r.fulfill(body=JPG, content_type="image/jpeg")
        return r.fulfill(status=404, body="gone", content_type="text/html")
    pg.route("https://pics.example.org/**", h)
    pg.route(re.compile(r"https://www\.youtube-nocookie\.com/.*"), lambda r: r.fulfill(body="<title>v</title>", content_type="text/html"))
    pg.route("**/functions/v1/plan-doc", lambda r: r.fulfill(body=json.dumps({"html":PLAN, "name":"plan.docx", "modified":"2026-12-30T01:00:00Z"}), content_type="application/json"))
    return pg
REC = """() => { window.__msgs = window.__msgs || []; const ch = __T.LIVE.chan; if (!ch || ch.__rec) return; ch.__rec = 1; const o = ch.send.bind(ch); ch.send = m => { if (m.payload) window.__msgs.push(JSON.parse(JSON.stringify(m.payload))); return o(m); }; }"""
def view(pg): return ev(pg, "[__T.UI.view, __T.UI.sl ? (__T.UI.sl.s ? __T.UI.sl.s.id : __T.UI.sl.id) : null, __T.UI.sl ? __T.UI.sl.step : null]")
def wait(pg, sid, step, ms=4000):
    try: pg.wait_for_function("([i, n]) => __T.UI.view === 'show' && __T.UI.sl && (__T.UI.sl.s ? __T.UI.sl.s.id : __T.UI.sl.id) === i && __T.UI.sl.step === n && document.querySelector('.sw')", arg=[sid, step], timeout=ms); return True
    except Exception: return False
def gone(pg, v, ms=4000):
    try: pg.wait_for_function("v => __T.UI.view === v && !document.querySelector('.sw')", arg=v, timeout=ms); return True
    except Exception: return False
def seen(pg): return ev(pg, "(document.querySelector('.sw') || {}).innerText || ''")
def clean(pg):
    x = ev(pg, "document.documentElement.outerHTML.replace(/<script[\\s\\S]*?<\\/script>/g, '') + JSON.stringify(localStorage) + JSON.stringify(sessionStorage) + JSON.stringify(__T.UI) + JSON.stringify(__T.PACKS)")
    return [k for k in SECRETS if k in x]
def lesson(t, title="Mia · LP9"):
    if t.locator("[data-a=backlesson]").count(): t.click("[data-a=backlesson]"); t.wait_for_timeout(200)
    go_lesson(t, title); t.wait_for_timeout(250)
    if ev(t, "__T.UI.view") != "pack": t.click("[data-a=nav-games]"); t.wait_for_timeout(200)
def class_url(t):
    t.click("#clsBar [data-a=clink]"); t.wait_for_function("(document.getElementById('slinkUrl') || {}).value"); u = t.input_value("#slinkUrl"); t.click("[data-a=clink-close]"); return u
def peers(t, n):
    try: t.wait_for_function("n => __T.LIVE.peers === n", arg=n, timeout=6000); return True
    except Exception: return False
def pick(t, sid):
    """A slide from the remote's list, brought to the middle first (the Back / Next bar stays put at the bottom)."""
    ev(t, "i => document.querySelector(`.sw-list [data-id=${i}]`).scrollIntoView({ block:'center' })", sid); t.click(".sw-list [data-id=%s]" % sid)
def nxt(t, n=1):
    for _ in range(n): t.click("[data-a=sw-next]"); t.wait_for_timeout(60)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"]); errs = []
    # ---------------- what a slide is ----------------
    ctx = b.new_context(viewport={"width":390, "height":844}); t = pics(teacher(ctx, seed_db([MIA, PLAIN]), errs)); lesson(t); ev(t, REC)
    pub = ev(t, "s => s.map(x => __T.slPub(x))", SLIDES)
    check(not [k for k in SECRETS if k in json.dumps(pub)] and pub[1]["img"] == "https://pics.example.org/ok.jpg", "the student's copy of every layout has none of the teacher's fields")
    check(set(pub[0]) == {"id","layout","title","examples","moves","right","wrong","zh","edge"} and set(pub[4]) == {"id","layout","title","ask","story","img"}, "…and exactly the student's: %s · %s" % (sorted(pub[0]), sorted(pub[4])))
    check([len(x) for x in ev(t, "s => s.map(x => __T.slBeats(__T.slPub(x)))", SLIDES)] == [6, 0, 0, 0, 2, 3, 2], "taps per layout: grammar 3 moves + pair + Chinese + 1 tip, topic one a sentence, skill one a line and the tip, tips-only opens on its first")
    cl = ev(t, """() => ['https://www.youtube.com/watch?v=jNQXAC9IVRw&t=1m5s', 'https://youtu.be/jNQXAC9IVRw?t=9', 'https://m.youtube.com/shorts/jNQXAC9IVRw', 'https://vimeo.com/123', 'https://evil.com/watch?v=jNQXAC9IVRw', 'https://youtube.com.evil.com/watch?v=jNQXAC9IVRw', 'https://youtu.be/"><script>', 'javascript:alert(1)'].map(u => { const c = __T.slClip({ url:u, end:80 }); return c && [c.v, c.s, c.e]; })""")
    check(cl == [["jNQXAC9IVRw", 65, 80], ["jNQXAC9IVRw", 9, 80], ["jNQXAC9IVRw", 0, 80], None, None, None, None, None], "clips: YouTube in its forms, nothing else: %s" % cl)
    us = ev(t, "() => ['http://a.org/x.jpg', 'https://a.org/x.jpg', 'data:image/png;base64,AA', 'javascript:alert(1)', 'https://u:p@a.org/x', 'blob:https://a.org/1', '//a.org/x.jpg', 'https://localhost/x', '', null].map(u => __T.slUrl(u))")
    check(us == ["https://a.org/x.jpg", "https://a.org/x.jpg"] + [""] * 8, "picture links: https only (http asked for over https): %s" % us)
    lt = ev(t, "() => [['boat', 'oa'], ['cake', 'a_e'], ['snow', 'oa / ow'], ['cat', 'igh'], ['night', '-igh-'], ['a<b', 'a']].map(x => __T.slLetters(x[0], x[1]))")
    check(lt == ["b<mark>oa</mark>t", "c<mark>a</mark>k<mark>e</mark>", "sn<mark>ow</mark>", "cat", "n<mark>igh</mark>t", "<mark>a</mark>&lt;b"], "letters found in a word, split ones too: %s" % lt)

    # ---------------- no slides: as before ----------------
    base = {}
    for name, extra in (("no key", {}), ("empty", {"slides":[]}), ("junk", {"slides":"x"}), ("junk list", {"slides":[None, 5, {"title":"no id"}]})):
        ev(t, "x => { const p = __T.getPack('ben-lp2'); delete p.slides; Object.assign(p, x); }", extra); lesson(t, "Ben · LP2")
        base[name] = re.sub(r"\d\d:\d\d", "", ev(t, "document.getElementById('app').innerHTML"))
    check(t.locator("#slSec").count() == 0 and "Presentation" not in t.inner_text("#app") and len(set(base.values())) == 1, "a lesson with no slides, an empty list or junk: the lesson page has nothing new")

    # ---------------- the lesson page ----------------
    lesson(t); names = t.locator("#slSec .item b").all_inner_texts()
    check(names == [x["title"] for x in SLIDES], "Presentation lists the slides in order: %s" % names)
    check(ev(t, "(document.getElementById('slSec').compareDocumentPosition(document.querySelector('.game:not(#slSec)')) & 4) === 4"), "…above the games")
    check(t.locator("#slSec small", has_text="shown").count() == 0, "nothing marked shown yet")
    t.screenshot(path=SHOTS + "/slides-lesson.png")

    # ---------------- class link: reveal, follow, close ----------------
    url = class_url(t); s = pics(student(ctx, url, errs)); s.set_viewport_size({"width":1180, "height":820}); peers(t, 1); ev(t, REC)
    check("Waiting for your teacher" in s.inner_text("#app"), "student waits")
    t.click("#slSec [data-id=s1]"); check(wait(s, "s1", 0), "one tap opens the slide on the student's screen %s" % view(s))
    say = t.inner_text("#slSay"); check("count the people" in say and "whose is it" in say, "Sam's phone shows every line he says")
    check(t.locator(".sw-prev .sw").count() == 1 and "6 taps left" in t.inner_text("#slLeft") and "Then 2A · A new word" in t.inner_text("#slNext"), "…a preview, the taps left and the next title: %s / %s" % (t.inner_text("#slLeft"), t.inner_text("#slNext")))
    ns = ev(t, "() => { const r = document.querySelector('[data-a=sw-next]').getBoundingClientRect(), q = document.getElementById('slSay').getBoundingClientRect(), v = document.querySelector('.sw-prev').getBoundingClientRect(); return [q.top < v.top, v.bottom < r.top, r.bottom <= innerHeight]; }")
    check(ns == [True, True, True], "lines on top, preview under them, Next in reach without scrolling on the phone %s" % ns)
    t0 = seen(s); check("I love my stadium" in t0 and "→" not in t0 and "Coach" not in t0, "only the examples at first: %r" % t0)
    want = [("I → We", "my → our"), ("my → our", "me → us"), ("me → us", "Coach"), ("Coach Lin helps we.", "教練"), ("教練幫我們。", "In the test")]
    for i, (has, no) in enumerate(want):
        nxt(t); ok = wait(s, "s1", i + 1); x = seen(s)
        check(ok and has in x and no not in x and "I love my stadium" in x, "tap %d brings %s and nothing more; what was there stays" % (i + 1, has))
        check(re.sub(r"\s+", "", seen(t)) == re.sub(r"\s+", "", x), "…and the preview is the same as her screen")
    s.screenshot(path=SHOTS + "/slides-grammar.png"); t.screenshot(path=SHOTS + "/slides-remote.png")
    nxt(t); wait(s, "s1", 6); check("In the test" in seen(s) and "us, never we" in seen(s) and "One of us" in seen(s) and "is finished" in t.inner_text("#slLeft"), "the tip comes after the slide's own content")
    t.click("[data-a=sw-back]"); wait(s, "s1", 5); check("In the test" not in seen(s) and "教練" in seen(s), "Back undoes one tap")
    t.click("[data-a=sw-back]"); wait(s, "s1", 4); check("教練" not in seen(s) and "Coach" in seen(s), "…and one more")
    nxt(t, 2); wait(s, "s1", 6); check(t.locator("[data-a=sw-next]").is_disabled() and t.locator("[data-a=sw-part]").count() == 1, "at the end of its part Next stops, and a button of its own goes on (more: slides_parts.py)")
    t.wait_for_timeout(450); t.click("[data-a=sw-part]"); check(wait(s, "s2", 0) and "Boats go along" in seen(s), "…which opens the next slide")
    check(t.inner_text("[data-a=sw-next]") == "Next slide", "inside a part the button says Next slide")
    s.wait_for_selector(".sw-pic img"); check(s.inner_text(".sw-word") == "caNAL" and s.inner_text(".sw-word b") == "NAL", "a word slide: picture, the word with its stress, the sentence")
    r = ev(s, "() => ['.sw-pic img', '.sw-word', '.sw-ex'].map(q => document.querySelector(q).getBoundingClientRect().toJSON()).map(x => [Math.round(x.top), Math.round(x.height)])")
    check(r[0][0] < r[1][0] < r[2][0] and r[0][1] > 300, "…in that order, the picture large (%s)" % r)
    s.screenshot(path=SHOTS + "/slides-word.png")
    t.click("[data-a=sw-back]"); check(wait(s, "s1", 6), "Back from the start of a slide returns to the end of the one before")
    pick(t, "s5"); check(wait(s, "s5", 0) and "What are they selling?" in seen(s) and "Long ago" not in seen(s), "any slide by its name: a topic opens with its picture and question")
    nxt(t); wait(s, "s5", 1); check("Long ago" in seen(s) and "by boat" not in seen(s) and s.locator(".sw-pic").count() == 0, "the next tap: the story takes the picture's place, its first sentence only"); nxt(t); wait(s, "s5", 2); fs = ev(s, "parseFloat(getComputedStyle(document.querySelector('.sw-lines p')).fontSize)")
    check("Long ago" in seen(s) and "by boat" in seen(s) and fs >= 40, "…then the second, the first staying, readable from a metre (%d px)" % fs)
    pick(t, "s6"); wait(s, "s6", 0); nxt(t, 3); wait(s, "s6", 3); check(all(x in seen(s) for x in ["A reason is", "I like the garden", "It’s quiet", "Then ask back"]) and s.locator(".sw-turn").count() == 1, "a speaking skill: after its three taps all of it is up, Sam's turn as a bubble")
    s.screenshot(path=SHOTS + "/slides-skill.png")
    pick(t, "s7"); wait(s, "s7", 0); x0 = seen(s); nxt(t); wait(s, "s7", 1); x1 = seen(s); nxt(t); wait(s, "s7", 2); x2 = seen(s)
    check("SB P.25" in x0 and "Watch out" in x0 and "Real English" not in x0 and "Real English" in x1 and "In the test" not in x1 and "In the test" in x2 and "Watch out" in x2, "tips only: Watch out, Real English, In the test, one tap each, each staying")
    check(t.locator("[data-a=sw-next]").is_disabled() and "Last slide" in t.inner_text("#slNext") and "one string" in t.inner_text("#slSay"), "the last slide says so; say as one plain string works")
    # ---- the student can't move anything
    pick(t, "s4"); wait(s, "s4", 0); s.click(".sw-tile >> nth=0"); s.wait_for_timeout(150)
    check(s.locator(".sw-tile.on mark").all_inner_texts() == ["oa"], "a sound tile answers a tap: the letters light up")
    s.click(".sw-tile >> nth=2"); check(s.locator(".sw-tile.on").count() == 1 and s.inner_text(".sw-tile.on") == "road", "…one at a time")
    s.screenshot(path=SHOTS + "/slides-sound.png")
    check(ev(s, "[...document.querySelectorAll('#app [data-a]')].map(e => e.dataset.a).filter(a => a !== 'sw-tile')") == [], "no other control on the student's screen")
    n0 = ev(t, "__msgs.length"); s.mouse.click(1100, 780); s.mouse.click(60, 780); [s.keyboard.press(k) for k in ("ArrowRight", " ", "PageDown", "Escape")]
    ev(s, "() => { for (const a of ['sw-next', 'sw-back', 'sw-close', 'sw-open', 'sw-go', 'sw-pic', 'sw-peek']) { const e = document.createElement('button'); e.dataset.a = a; e.dataset.id = 's1'; document.getElementById('app').append(e); e.click(); e.remove(); } }")
    s.wait_for_timeout(300); check(view(s) == ["show", "s4", 0] and view(t) == ["show", "s4", 0] and ev(t, "__msgs.length") == n0, "taps, keys and made-up buttons on the student's page move nothing on either screen")
    # ---- reload on her side; on his
    s.reload(); check(wait(s, "s4", 0, 6000), "the student reloads: the slide is still there"); peers(t, 1)
    nxt(t); check(wait(s, "s5", 0), "…and still follows")
    # ---- ✕
    t.click("header [data-a=sw-close]"); check(gone(s, "sready") and "Waiting for your teacher" in s.inner_text("#app"), "✕: the student is back on the waiting screen")
    check(ev(t, "__T.UI.view") == "pack" and t.locator("#slSec small", has_text="shown").count() >= 6, "…and Sam on the lesson page, with the slides ticked as shown")
    msgs = ev(t, "__msgs"); check(len([m for m in msgs if m["t"] == "sl"]) > 20 and not [k for k in SECRETS if k in json.dumps(msgs)], "%d live messages: none carries a line, a source, a part or an unknown field" % len(msgs))
    check(not clean(s), "nor does anything on the student's page, in its storage or its memory: %s" % clean(s))

    # ---------------- over a game ----------------
    t.click("[data-a=play][data-g=g1]"); s.wait_for_selector(".keys", timeout=5000); s.click("[data-a=hm-key][data-c=a]"); t.wait_for_timeout(400)
    ck = ev(s, "__T.UI.run.st.guessed.length")
    t.click("header [data-a=lesson]"); t.wait_for_timeout(200); t.click("#slSec [data-id=s6]"); check(wait(s, "s6", 0) and s.locator(".keys").count() == 0, "a slide goes over the game she is in")
    a0 = ev(s, "__T.UI.run.act"); s.wait_for_timeout(1200); check(ev(s, "__T.UI.run.act") == a0 and ev(s, "__T.UI.run.left") is True, "…whose clock stops")
    s.reload(); wait(s, "s6", 0, 6000); peers(t, 1); t.wait_for_timeout(300)
    t.click("header [data-a=sw-close]"); check(gone(s, "play") and s.locator(".keys").count() == 1 and ev(s, "__T.UI.run.st.guessed.length") == ck, "✕: her game is back as it was, also after a reload in between")
    s.click("[data-a=hm-key][data-c=t]"); s.wait_for_timeout(200); check(ev(s, "__T.UI.run.st.guessed.length") == ck + 1, "…and plays on")
    t.click("#slSec [data-id=s6]"); wait(s, "s6", 0)
    t.click("header [data-a=sw-close]"); gone(s, "play"); t.click("[data-a=play][data-g=g2]"); s.wait_for_selector("[data-a=fc-flip]", timeout=5000)
    check(ev(s, "__T.UI.run.gameId") == "g2" and ev(s, "!__T.UI.sl"), "the next game opens as usual")
    for _ in range(2): s.click("[data-a=fc-flip]"); s.wait_for_timeout(250); t.click("[data-a=fc-ok]"); s.wait_for_timeout(500)
    if ev(s, "__T.UI.view") == "play": t.click("[data-a=finish-ask]"); t.click(".overlay [data-a=finish]"); s.wait_for_timeout(500)
    was = ev(s, "__T.UI.view"); lesson(t); t.click("#slSec [data-id=s6]"); wait(s, "s6", 0); t.click("header [data-a=sw-close]")
    check(was == "sdone" and gone(s, "sdone") and "Well done" in s.inner_text("#app"), "over a finished game: ✕ goes back to Well done (%s)" % was)
    # ---- a teacher's reload, a second tab
    t.click("#slSec [data-id=s1]"); wait(s, "s1", 0); nxt(t, 2); wait(s, "s1", 2); rev = ev(s, "__T.UI.sl.rev")
    tab = lambda x: ev(x, "[__T.UI.view, __T.LIVE.away]"); UP = ["show", "s1", 2]
    def front(a, *o):
        for x in o: hide(x); ev(x, "window.dispatchEvent(new Event('blur'))")
        hide(a, False); ev(a, "window.dispatchEvent(new Event('focus'))"); a.wait_for_timeout(500)
    hide(t); t2 = pics(teacher(ctx, seed_db([MIA, PLAIN]), errs)); t2.wait_for_timeout(900)
    check(tab(t2) == ["pack", True] and tab(t) == ["show", False] and view(s) == UP, "a tab opened while the slides are up in another: on the lesson page, and the slide stays (%s)" % tab(t2))
    t2.click("[data-a=home]"); t2.wait_for_timeout(400); check(view(s) == UP, "…also when that tab goes Home"); t2.click("[data-a=open][data-id=mia-lp9] >> nth=0"); t2.wait_for_timeout(300)
    for v, a in (("plan", "pl-open"), ("sheet", "rs-open")):
        if tab(t2)[0] != v: t2.click("[data-a=%s] >> nth=0" % a); t2.wait_for_timeout(300)
        ok = view(s) == UP
        for _ in range(2): front(t, t2); ok = ok and view(s) == UP and tab(t) == ["show", False]; front(t2, t); ok = ok and view(s) == UP and tab(t2) == [v, True]
        check(ok, "slide tab and %s tab, back and forth: her screen never changes" % v)
        t2.reload(); t2.wait_for_timeout(1000); check(tab(t2) == [v, True] and view(s) == UP and tab(t) == ["show", False], "the %s tab reloads on its own page, not on the slide (%s)" % (v, tab(t2)))
    t2.click("[data-a=nav-games]"); t2.wait_for_timeout(200)
    front(t, t2); t.reload(); check(wait(t, "s1", 2, 8000) and peers(t, 1), "the slide tab reloads on its slide with the other tab open"); t.wait_for_timeout(500); check(tab(t) == ["show", False] and view(s) == UP, "…still the live one")
    d = ctx.new_page(); d.add_init_script("if (!sessionStorage.getItem('lessonGames.tab')) sessionStorage.setItem('lessonGames.tab', %s); window.__MOCK = %s;" % (json.dumps(ev(t, "sessionStorage.getItem('lessonGames.tab')")), json.dumps({"db":seed_db([MIA, PLAIN]), "session":{"user":{"email":"t@x"}}})))
    pics(d); route(d); d.goto("https://sltimms90.github.io/lesson-games/app/"); d.wait_for_timeout(900); check(tab(d) == ["pack", True] and tab(t) == ["show", False] and view(s) == UP, "the slide tab duplicated: the copy opens on the lesson page"); d.close(); ev(t, REC)
    check(view(s) == ["show", "s1", 2], "a second teacher tab on the lesson leaves the slide alone")
    t2.click("#slSec [data-id=s4]"); check(wait(s, "s4", 0), "…until a slide is opened there"); t.wait_for_timeout(300)
    check("another tab" in t.inner_text("#app") and t.locator("[data-a=live-here]").count() == 1, "the first tab says the slides are live in the other one")
    t.click("[data-a=live-here]"); check(wait(s, "s1", 2), "Use this tab takes them back"); t2.close(); t.wait_for_timeout(500)
    nxt(t); check(wait(s, "s1", 3), "…and carries on")
    ev(t, "__MOCK.db"); t.reload(); check(wait(t, "s1", 3, 8000) and peers(t, 1) and t.locator("#slSay").count() == 1, "Sam's page reloads on the same slide, still as the remote %s" % view(t))
    nxt(t); check(wait(s, "s1", 4), "…and still moves her screen")
    ev(t, "() => { document.querySelector('[data-a=sw-close]').click(); }"); check(gone(s, "sdone"), "closed after a reload too")
    s.close(); ctx.close()

    # ---------------- Sam alone: full screen, peek, pictures ----------------
    ctx = b.new_context(viewport={"width":1180, "height":820}); t = pics(teacher(ctx, seed_db([MIA]), errs)); lesson(t); t.click("#slSec [data-id=s1]"); t.wait_for_selector("#slStage")
    check(t.locator("header, #slSay, .sw-prev").count() == 0 and "SAYSECRET" not in t.inner_text("body") and not overflow(t), "no student device: the slide fills the screen, without his lines %s" % overflow(t))
    sayin = ev(t, "document.getElementById('app').innerHTML.includes('SAYSECRET')"); check(not sayin, "…they aren't even on the page")
    xb = ev(t, "() => { const r = document.querySelector('.sw-x').getBoundingClientRect(); return [innerWidth - r.right < 30, r.top < 30, document.querySelector('.sw-x').textContent, r.width >= 44]; }"); check(xb == [True, True, "✕", True], "✕ top right, icon only")
    t.mouse.click(900, 400); check(view(t)[2] == 1, "right half: on"); t.mouse.click(900, 700); t.mouse.click(200, 400); check(view(t)[2] == 1, "left half: back")
    t.click("[data-a=sw-peek]"); check("count the people" in t.inner_text("#slSay") and view(t)[2] == 1, "the ⋯ corner shows his lines without moving the slide")
    t.screenshot(path=SHOTS + "/slides-peek.png"); t.mouse.click(900, 100); check(t.locator("#slSay").count() == 0 and view(t)[2] == 1, "a tap on the slide puts them away, and only that")
    t.keyboard.press("ArrowRight"); t.keyboard.press(" "); check(view(t)[2] == 3, "arrow keys and space on a computer"); t.keyboard.press("ArrowLeft"); check(view(t)[2] == 2, "…and back")
    t.keyboard.press("End"); [t.keyboard.press("ArrowRight") for _ in range(5)]; check(view(t) == ["show", "s1", 6], "past the end of the part: it stays"); t.wait_for_timeout(450); t.click("[data-a=sw-part]"); check(view(t) == ["show", "s2", 0], "…its button opens the next slide")
    t.screenshot(path=SHOTS + "/slides-full.png")
    # dead picture
    t.keyboard.press("ArrowRight"); t.wait_for_selector(".sw-nopic"); wb = ev(t, "() => { const r = document.querySelector('.sw-word').getBoundingClientRect(); return [document.querySelectorAll('.sw img').length, r.height > 100, Math.abs((r.left + r.right) / 2 - innerWidth / 2) < 3]; }")
    check(wb == [0, True, True], "a dead picture: no picture at all on the page, the word large and centred %s" % wb)
    check("Find a picture" not in t.inner_text("body"), "…and nothing about it on the slide"); t.screenshot(path=SHOTS + "/slides-dead.png")
    t.click("[data-a=sw-peek]"); href = t.get_attribute("#slFind", "href")
    check(href.startswith("https://www.google.com/search?udm=2&q=SEARCHSECRET%20lighthouse") and t.get_attribute("#slFind", "target") == "_blank" and "noopener" in t.get_attribute("#slFind", "rel"), "Find a picture searches for img.search in a new tab: %s" % href)
    for bad, why in (("hello", "isn’t a link"), ("data:image/png;base64,AAAA", "isn’t a link"), ("https://pics.example.org/page.html", "No picture came"), ("", "Paste the picture")):
        t.fill("#slPic", bad); t.click("[data-a=sw-pic]"); t.wait_for_function("w => (document.getElementById('slPicMsg') || {}).textContent.includes(w)", arg=why, timeout=4000)
        check(t.locator(".sw-nopic").count() == 1 and t.input_value("#slPic") == bad, "a bad paste (%s) says why and changes nothing" % (bad or "empty"))
    t.fill("#slPic", "https://www.google.com/imgres?imgurl=http%3A%2F%2Fpics.example.org%2Fpasted.jpg&imgrefurl=x"); t.click("[data-a=sw-pic]"); t.wait_for_selector(".sw-pic img", timeout=4000)
    check(t.get_attribute(".sw-pic img", "src") == "https://pics.example.org/pasted.jpg", "a pasted link (even Google's page around it) shows at once")
    row = ev(t, "__MOCK.db.results['mia-lp9_slides'].data"); check(row["pics"]["s3"]["u"].endswith("/pasted.jpg") and "pasted" not in json.dumps(ev(t, "__MOCK.db.packs['mia-lp9']")), "…kept in the lesson's slides row, not in the lesson")
    check(all("referer" not in h for u, h in PICS), "pictures are asked for without saying where from")
    t.keyboard.press("Escape"); check(ev(t, "__T.UI.view") == "show" and t.locator(".sw-peek").count() == 0, "Esc puts the lines away first"); t.keyboard.press("Escape"); check(ev(t, "__T.UI.view") == "pack", "…then closes")
    # the planning chat saves the lesson again
    ev(t, "s => { const M = __MOCK.db.packs['mia-lp9'].data; const p = JSON.parse(JSON.stringify(M)); p.slides = s; p.updatedAt = 'y'; return __T.STORE.savePack(p); }", [dict(x, title=x["title"] + "!") for x in SLIDES]); t.wait_for_timeout(500)
    dbx = ev(t, "JSON.parse(JSON.stringify(__MOCK.db))"); t.close(); t = pics(teacher(ctx, dbx, errs)); lesson(t)
    check(t.locator("#slSec .item b").nth(2).inner_text() == "A dead picture!" and t.locator("#slSec small", has_text="shown").count() == 3, "the lesson is saved again and the page opened afresh: new titles, still ticked as shown")
    t.click("#slSec [data-id=s3]"); t.wait_for_selector(".sw-pic img", timeout=4000); check(t.get_attribute(".sw-pic img", "src").endswith("/pasted.jpg"), "…and Sam's picture is still there")
    t.click("[data-a=sw-peek]"); t.click("#slTool > summary"); t.click("[data-a=sw-picx]"); t.wait_for_selector(".sw-nopic", timeout=4000); check(True, "Back to the plan’s picture takes it away again")
    # a lesson saved while a slide is up; a picture pasted on the other device
    ev(t, "s => { const p = JSON.parse(JSON.stringify(__T.getPack('mia-lp9'))); p.slides[2].word = 'beacon'; p.slides[2].stress = ''; __T.RAW.packs = [p]; return __T.STORE.savePack(p); }"); t.wait_for_timeout(500)
    check("beacon" in seen(t), "a re-save while the slide is up shows without closing it: %r" % seen(t))
    # clips
    clip = lambda u, **k: dict({"id":"c1", "layout":"topic", "title":"Zoo", "say":["x"], "ask":"What is long?", "clip":dict({"url":u, "title":"TAPE"}, **k)})
    for u, k, want in (("https://www.youtube.com/watch?v=jNQXAC9IVRw", {"start":1, "end":18}, "https://www.youtube-nocookie.com/embed/jNQXAC9IVRw?rel=0&playsinline=1&start=1&end=18"), ("https://vimeo.com/123", {}, None)):
        t.click("[data-a=sw-close]"); ev(t, "s => { __T.getPack('mia-lp9').slides = [s]; }", clip(u, **k)); t.click("[data-a=nav-games]"); t.click("#slSec [data-id=c1]"); t.wait_for_selector("#slStage")
        if want:
            check(t.get_attribute(".sw iframe", "src") == want and t.get_attribute(".sw iframe", "referrerpolicy") == "strict-origin-when-cross-origin", "a YouTube clip plays in the slide, from start to end, on the no-cookie address")
            ev(t, "() => { document.querySelector('.sw iframe').__same = 1; }"); t.click("[data-a=sw-peek]"); t.click("[data-a=sw-peek]"); check(ev(t, "document.querySelector('.sw iframe').__same === 1"), "…and goes on playing through a peek"); check("TAPE" not in seen(t), "")
        else: check(t.locator(".sw iframe").count() == 0 and t.get_attribute(".sw-ext a", "href") == u and t.get_attribute(".sw-ext a", "target") == "_blank", "any other clip: a button that opens it in a new tab")
    ctx.close()

    # ---- the student's video, played from Sam's screen (a stand-in for YouTube's player that speaks its messages)
    YT = """<title>v</title><body style="margin:0;background:#222"><script>var M = '%s', st = 5, log = [];
      function say(o){ parent.postMessage(JSON.stringify(Object.assign({ channel:'widget' }, o)), '*'); }
      function go(n){ st = n; say({ event:'infoDelivery', info:{ playerState:n } }); }
      onmessage = function(e){ var d = JSON.parse(e.data); log.push(d.func || d.event); if(M === 'dead') return;
        if(d.event === 'listening') say({ event:'initialDelivery', info:{ playerState:st } });
        if(d.func === 'playVideo'){ if(M === 'blocked') go(-1); else { go(3); setTimeout(go, 50, 1); } } if(d.func === 'pauseVideo') go(2); };
      onclick = function(){ M = 'ok'; go(1); };</script>"""
    def tube(pg, mode): pg.unroute(re.compile(r"https://www\.youtube-nocookie\.com/.*")); pg.route(re.compile(r"https://www\.youtube-nocookie\.com/.*"), lambda r: r.fulfill(body=YT % mode, content_type="text/html"))
    def vid(t, txt, ms=3000):
        try: t.wait_for_function("x => ((document.getElementById('slVid') || {}).innerText || '').includes(x)", arg=txt, timeout=ms); return True
        except Exception: return False
    CV = {"id":"v1", "layout":"topic", "title":"Zoo", "say":["SAYSECRET"], "ask":"What is long?", "story":["He likes them.", "They are big."], "clip":{"url":"https://www.youtube.com/watch?v=jNQXAC9IVRw", "start":1, "end":18, "title":"TAPE Zoo"}}
    ctx = b.new_context(viewport={"width":390, "height":844}); t = pics(teacher(ctx, seed_db([dict(MIA, slides=[CV, S4])]), errs)); lesson(t); url = class_url(t); s = pics(student(ctx, url, errs)); tube(s, "ok"); peers(t, 1); ev(t, REC)
    yt = lambda: [f for f in s.frames if "youtube-nocookie" in f.url][0]
    t.click("#slSec [data-id=v1]"); wait(s, "v1", 0); check(vid(t, "Ready on Mia") and t.get_attribute("#slVid a", "href") == "https://www.youtube.com/watch?v=jNQXAC9IVRw&t=1s" and t.get_attribute("#slVid a", "target") == "_blank", "a video slide: Play for the student, and a link to open it on Sam's own screen")
    check("enablejsapi=1" in s.get_attribute(".sw iframe", "src") and "&start=1&end=18" in s.get_attribute(".sw iframe", "src"), "the student's player takes his messages, same start and end")
    t.screenshot(path=os.path.join(SHOTS, "slides-video-remote.png")); t.click("[data-a=sw-vid]"); check(vid(t, "Playing on Mia") and yt().evaluate("st") == 1, "Play starts it on her screen")
    t.click("[data-a=sw-vid]"); check(vid(t, "Paused on Mia") and yt().evaluate("st") == 2, "Pause stops it")
    s.frame_locator(".sw iframe").locator("body").click(); check(vid(t, "Playing on Mia"), "she taps it herself: his screen says it is playing")
    yt().evaluate("go(0)"); check(vid(t, "Finished on Mia") and "Play again" in t.inner_text("#slVid"), "it ends: Play again"); t.click("[data-a=sw-vid]"); check(vid(t, "Playing on Mia") and "seekTo" in yt().evaluate("log"), "…from its start, not the video's")
    t.reload(); wait(t, "v1", 0, 8000); peers(t, 1); check(vid(t, "Playing on Mia") and yt().evaluate("st") == 1, "Sam's page reloads: it goes on playing, and his screen knows"); ev(t, REC)
    nxt(t, 2); wait(s, "v1", 2); check(t.locator("#slVid").count() == 0 and s.locator("iframe").count() == 0, "on to the story: no video, no buttons"); t.click("[data-a=sw-back]"); t.click("[data-a=sw-back]"); wait(s, "v1", 0); check(vid(t, "Ready on Mia"), "back: ready again")
    tube(s, "blocked"); s.reload(); wait(s, "v1", 0, 6000); peers(t, 1); vid(t, "Ready on Mia"); t.click("[data-a=sw-vid]"); check(vid(t, "needs one tap first", 7000), "a browser that wants a tap first: his screen says so"); t.screenshot(path=os.path.join(SHOTS, "slides-video-tap.png"))
    s.frame_locator(".sw iframe").locator("body").click(); check(vid(t, "Playing on Mia"), "…and after her tap it plays"); t.click("[data-a=sw-vid]"); vid(t, "Paused"); t.click("[data-a=sw-vid]"); check(vid(t, "Playing on Mia"), "…and he can play it from then on")
    tube(s, "dead"); s.reload(); wait(s, "v1", 0, 6000); peers(t, 1); t.wait_for_timeout(300); ev(t, "() => { __T.UI.sl.id; }"); t.locator("[data-a=sw-vid][data-v=pause]").count() and t.click("[data-a=sw-vid]"); t.reload(); wait(t, "v1", 0, 8000); peers(t, 1); t.click("[data-a=sw-vid]"); check(vid(t, "needs one tap first", 7000), "a player that never answers: the same advice")
    s.close(); peers(t, 0); check(t.locator("[data-a=sw-vid]").count() == 0 and t.locator("#slVid a").count() == 1, "no student there: only the link to open it here")
    ctx.close()

    # ---------------- a student joins late; the device changes role ----------------
    ctx = b.new_context(viewport={"width":390, "height":844}); t = pics(teacher(ctx, seed_db([MIA]), errs)); lesson(t); url = class_url(t); t.click("#slSec [data-id=s1]"); t.wait_for_selector("#slStage"); t.wait_for_timeout(1400)
    s = pics(student(ctx, url, errs)); check(wait(s, "s1", 0, 6000), "a student who joins with a slide up gets it"); peers(t, 1); t.wait_for_timeout(200)
    check(t.locator("#slStage").count() == 1 and "SAYSECRET" not in t.inner_text("body"), "his lines don't come up by themselves on a full-screen slide")
    t.click("[data-a=sw-peek]"); t.click("[data-a=sw-mode][data-v=remote]"); check(t.locator("#slSay").count() == 1 and t.locator("[data-a=sw-next]").count() == 1, "…⋯ → Use this screen as the remote does it"); nxt(t); check(wait(s, "s1", 1), "and it drives her screen")
    s.close(); peers(t, 0); t.wait_for_timeout(300); check("No student screen" in t.inner_text("#slSt") and t.locator("#slSay").count() == 1, "she leaves: the remote stays a remote and says so")
    t.click("[data-a=sw-mode][data-v=full]"); check(t.locator("#slStage").count() == 1 and t.locator("#slSay").count() == 0, "Show it on this screen fills it")
    t.click("[data-a=sw-close]"); s = pics(student(ctx, url, errs)); s.wait_for_timeout(900); check(ev(s, "__T.UI.view") == "sready", "closed: a student who joins afterwards waits as usual")
    # an off that got lost: she comes back and is told
    t.click("#slSec [data-id=s4]"); wait(s, "s4", 0); hide(s); ev(s, "() => { __T.LIVE.chan.unsubscribe(); }"); s.wait_for_timeout(100); t.click("[data-a=sw-close]"); t.wait_for_timeout(200); s.reload(); check(gone(s, "sready", 6000), "she was offline when he closed the slides: back online, they close")
    ctx.close()

    # ---------------- the iPad seat ----------------
    ctx = b.new_context(viewport={"width":390, "height":844}); t = pics(teacher(ctx, seed_db([MIA, PLAIN]), errs)); t.wait_for_selector("#stuSec", timeout=8000); link = make_seat(t); lesson(t)
    s = pics(seat_device(ctx, link, errs)); s.set_viewport_size({"width":1180, "height":820}); peers(t, 1); ev(t, REC)
    t.click("#slSec [data-id=s1]"); check(wait(s, "s1", 0), "the fixed iPad link shows the slide too"); nxt(t, 2); check(wait(s, "s1", 2), "…and follows")
    check(t.locator("#slSay").count() == 1 and not clean(s) and not [k for k in SECRETS if k in json.dumps(ev(t, "__msgs"))], "his phone is the remote; nothing of his on the iPad")
    hide(s); peers(t, 0); t.wait_for_timeout(200); check("dropped out" in t.inner_text("#slSt") and t.locator("#slSay").count() == 1, "the iPad sleeps: the phone stays the remote: %s" % t.inner_text("#slSt")[:60])
    nxt(t); hide(s, False); check(wait(s, "s1", 3, 6000), "it wakes: the slide as it is now"); peers(t, 1)
    t.click("header [data-a=sw-close]"); check(gone(s, "sready"), "✕: the iPad is back on the waiting screen")
    t.click("#slSec [data-id=s2]"); wait(s, "s2", 0); s.reload(); check(wait(s, "s2", 0, 6000), "the iPad reloads on the slide"); peers(t, 1)
    lesson2 = lambda: (t.click("header [data-a=sw-close]"), lesson(t, "Ben · LP2")); ev(t, "() => { __T.UI.sl.ret = 'pack'; }"); lesson2()
    check(gone(s, "sready", 9000), "another lesson: the slide is gone from the iPad")
    ctx.close()

    # ---------------- the plan and the run sheet ----------------
    ctx = b.new_context(viewport={"width":1180, "height":820}); t = pics(teacher(ctx, seed_db([MIA]), errs)); lesson(t)
    t.click("[data-a=pl-open]"); t.wait_for_selector("#plDoc h2", timeout=6000); t.wait_for_timeout(200)
    ch = ev(t, "[...document.querySelectorAll('#plDoc [data-a=pl-show]')].map(e => [e.dataset.g, e.textContent, e.parentElement.closest('h3,p,li').tagName])")
    check(ch == [["s1", "Presentation — One of us or all of us?", "H3"], ["s2", "Presentation — A new word", "P"], ["s5", "Presentation — Bangkok's water roads", "P"], ["s6", "Presentation — Give a reason", "P"]], "the plan's Show it — [title] labels are links, in a heading, in bold, in quotes, two on a line: %s" % ch)
    check("Then the sheet." in t.inner_text("#plDoc") and "Show it — Not a slide at all" in t.inner_text("#plDoc") and t.locator("#plDoc [data-a=pl-play]").count() == 1, "the words round them, a title that isn't a slide, and the game's link stay as they were")
    t.click("#plDoc h3 [data-a=pl-show]"); check(wait(t, "s1", 0), "in a heading: opens the slide, not the run sheet"); t.keyboard.press("Escape"); check(ev(t, "__T.UI.view") == "plan", "✕ goes back to the plan")
    t.wait_for_selector("#plDoc [data-g=s5]"); t.focus("#plDoc h3 [data-a=pl-show]"); t.keyboard.press("Enter"); check(wait(t, "s1", 0), "…from the keyboard too"); t.keyboard.press("Escape")
    t.wait_for_selector("#plDoc [data-g=s5]"); t.click("#plDoc [data-g=s5]"); check(wait(t, "s5", 0), "the right slide for each label"); t.keyboard.press("Escape")
    t.click("#plDoc h3.pl-rs >> nth=1"); t.wait_for_timeout(300); check(ev(t, "__T.UI.view") == "sheet", "headings still open the run sheet")
    sh = ev(t, "[...document.querySelectorAll('.rs [data-a=sw-open]')].map(e => [e.dataset.id, e.closest('.rs-ln').textContent.trim().slice(0, 40)])")
    check([x[0] for x in sh] == ["s1", "s2", "s7"], "a run sheet line with a slide has a Show button (also one merged with its game's line, and a tick box): %s" % sh)
    check("slide not found" in t.inner_text(".rs [data-sc='0B']") and t.locator("[data-sc='0B'] button:has-text('Show')").count() == 0, "a slide that isn't there says so, no button")
    m0 = ev(t, "JSON.stringify((__MOCK.db.sheets['mia-lp9'] || {data:{marks:{}}}).data.marks || {})"); t.screenshot(path=SHOTS + "/slides-sheet.png")
    t.click(".rs [data-a=sw-open][data-id=s2]"); check(wait(t, "s2", 0), "Show opens that slide"); t.keyboard.press("Escape"); t.wait_for_timeout(900)
    check(ev(t, "__T.UI.view") == "sheet" and t.locator(".rs-tk.y, .rs-tk.n").count() == 0 and ev(t, "JSON.stringify((__MOCK.db.sheets['mia-lp9'] || {data:{marks:{}}}).data.marks || {})") == m0, "✕ goes back to the run sheet, and nothing is ticked")

    # ---------------- the record ----------------
    row = ev(t, "__MOCK.db.results['mia-lp9_slides'].data")
    check([x["id"] for x in row["shown"]] == ["s1", "s5", "s2"] and row["packId"] == "mia-lp9" and row["type"] == "slides" and row["score"] is None and all(re.match(r"\d{4}-", x["at"]) for x in row["shown"]), "one results row for the lesson: which slides, in the order first shown, when: %s" % [x["id"] for x in row["shown"]])
    check(row["summary"].startswith("Slides shown: One of us or all of us? (") and "Not shown: A dead picture" in row["summary"], "…with a line a planning chat can read: %r" % row["summary"][:90])
    a1 = row["shown"][0]["at"]; t.click(".rs [data-a=sw-open][data-id=s1]"); t.wait_for_timeout(200); t.keyboard.press("Escape"); check(ev(t, "__MOCK.db.results['mia-lp9_slides'].data.shown[0].at") == a1, "shown again: the first time stays")
    g = ev(t, "() => { const p = __T.getPack('mia-lp9'); return [__T.RESULTS.length, __T.lessonPoints(p.id), __T.pbSignal(p), JSON.stringify(__T.backupData()).includes('mia-lp9_slides'), __T.lessonResultsText(p)]; }")
    check(g[0] == 0 and g[1] == 0 and g[2] == "" and g[3] is True and "Slides shown" in g[4], "not a game's result: no points, no history, not taught by it; in backups and Copy lesson results %s" % g[:4])
    t.click("[data-a=home]"); t.wait_for_timeout(200); t.click("#stuSec > summary"); t.click("#stuSec [data-a=student]:has-text('Mia')"); t.wait_for_timeout(300); check("Slides shown" not in t.inner_text("#app") and "Show it slides" not in t.inner_text("#app"), "the student's page doesn't list it as a game")
    ctx.close()
    # a look the day before, then the lesson
    ctx = b.new_context(viewport={"width":1180, "height":820}); y = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=2)).isoformat().replace("+00:00", "Z")
    old = {"id":"mia-lp9_slides", "packId":"mia-lp9", "student":"Mia", "type":"slides", "gameId":"slides", "title":"Show it slides", "at":y, "summary":"x", "score":None, "items":[], "shown":[{"id":"s1", "title":"One", "at":y}, {"id":"s2", "title":"Two", "at":y}], "pics":{}}
    t = pics(teacher(ctx, seed_db([MIA], results=[old]), errs)); lesson(t); t.click("#slSec [data-id=s1]"); t.wait_for_timeout(300); sh = {x["id"]:x["at"] for x in ev(t, "__MOCK.db.results['mia-lp9_slides'].data.shown")}
    check(sh["s1"][:10] >= (datetime.datetime.now(datetime.timezone.utc)).date().isoformat() and sh["s2"] == y, "looked through two days before, shown in the lesson: the lesson's time counts")
    # two devices: an older copy arriving late loses nothing
    ev(t, "r => { __T.RAW.results = [r]; __T.scopeApply(); }", old); t.mouse.click(900, 400); [t.keyboard.press("ArrowRight") for _ in range(8)]; t.wait_for_timeout(450); t.click("[data-a=sw-part]"); [t.keyboard.press("ArrowRight") for _ in range(2)]; t.wait_for_timeout(300)
    check({"s1", "s2", "s3"} <= {x["id"] for x in ev(t, "__MOCK.db.results['mia-lp9_slides'].data.shown")}, "an older copy of the row arriving late loses nothing")
    ctx.close()

    # ================ 1 Jan 2027: six fixes ================
    # ---- 1. the plan and run sheet with the slide still up
    ctx = b.new_context(viewport={"width":390, "height":844}); t = pics(teacher(ctx, seed_db([MIA, PLAIN]), errs)); lesson(t); url = class_url(t); s = pics(student(ctx, url, errs)); peers(t, 1); ev(t, REC)
    t.click("#slSec [data-id=s1]"); wait(s, "s1", 0); nxt(t, 2); wait(s, "s1", 2); gen = ev(s, "__T.UI.sl.gen")
    def same(w): s.wait_for_timeout(250); return view(s) == ["show", "s1", 2] and ev(s, "__T.UI.sl.gen") == gen and w
    t.click("header [data-a=sw-to][data-v=sheet]"); t.wait_for_selector("main.rs"); check(same("Mia" in t.inner_text("#slBar") and "screen" in t.inner_text("#slBar")), "run sheet from the slide: her slide stays at the same step, and a bar says so: %r" % t.inner_text("#slBar"))
    t.click(".rs-tk >> nth=0"); t.wait_for_timeout(200); check(same(t.locator(".rs-tk.y").count() == 1 and t.locator("#slBar").count() == 1), "ticking a line leaves it alone")
    t.click("[data-a=pl-open]"); t.wait_for_selector("#plDoc h2", timeout=6000); check(same(t.locator("#slBar").count() == 1), "on to the plan: still up")
    t.screenshot(path=SHOTS + "/slides-held.png"); t.reload(); t.wait_for_selector("#slBar", timeout=8000); peers(t, 1); t.wait_for_timeout(500); check(same(True), "Sam's page reloads on the plan: still up"); ev(t, REC)
    t.evaluate("scrollTo(0, document.documentElement.scrollHeight)"); br = ev(t, "() => { const a = document.getElementById('slBar').getBoundingClientRect(), l = [...document.querySelectorAll('#plDoc *')].pop().getBoundingClientRect(); return [Math.round(a.bottom) === innerHeight, l.bottom <= a.top + 1, document.documentElement.scrollWidth <= innerWidth]; }"); check(br == [True] * 3, "the bar hides nothing at the end of the page %s" % br)
    t.click("[data-a=sw-return]"); check(wait(t, "s1", 2) and t.locator("#slSay").count() == 1 and t.locator("#slBar").count() == 0 and same(True), "Back to slide: the same step, as the remote"); nxt(t); check(wait(s, "s1", 3), "…and it moves on from there")
    t.click("header [data-a=sw-to][data-v=plan]"); t.wait_for_selector("#plDoc [data-g=s5]"); t.click("#plDoc [data-g=s1]"); check(wait(t, "s1", 3), "the slide's own link in the plan goes back to it too, at its step")
    t.click("header [data-a=sw-to][data-v=plan]"); t.wait_for_selector("#plDoc [data-g=s5]"); t.click("#plDoc [data-g=s5]"); check(wait(s, "s5", 0) and ev(s, "__T.UI.sl.gen") == gen, "another slide's link changes the slide without a waiting screen in between")
    t.click("header [data-a=sw-to][data-v=sheet]"); t.wait_for_selector("#slBar"); s2 = s; s2.reload(); check(wait(s, "s5", 0, 6000), "the student reloads while he is on the run sheet: still the slide"); peers(t, 1)
    t.click("[data-a=nav-games]"); t.wait_for_timeout(300); check(view(s)[:2] == ["show", "s5"] and t.locator("#slSec .item.on").count() == 1, "the lesson page: still up, and marked in the list")
    t.click("#slBar [data-a=sw-close]"); check(gone(s, "sready") and ev(t, "__T.UI.view") == "pack" and t.locator("#slBar").count() == 0, "✕ on the bar clears her screen")
    t.click("#slSec [data-id=s2]"); wait(s, "s2", 0); t.click("header [data-a=sw-to][data-v=sheet]"); t.click("[data-a=nav-games]"); t.click("[data-a=play][data-g=g1]"); s.wait_for_selector(".keys", timeout=5000); check(ev(s, "!__T.UI.sl") and t.locator("#slBar").count() == 0, "starting a game closes the slide")
    t.click("header [data-a=lesson]"); t.wait_for_timeout(200); t.click("#slSec [data-id=s2]"); wait(s, "s2", 0); t.click("header [data-a=sw-to][data-v=sheet]"); t.click("[data-a=home]"); check(gone(s, "play") and t.locator("#slBar").count() == 0, "leaving the lesson closes it")
    check(not [k for k in SECRETS if k in json.dumps(ev(t, "__msgs"))] and not clean(s), "still nothing of his in any message or on her page")
    # a second tab on the plan, the slide in the first: as before
    t.click("text=Mia · LP9 >> nth=0"); t.wait_for_timeout(300); t.click("header [data-a=lesson]") if ev(t, "__T.UI.view") == "play" else None; t.wait_for_timeout(200); lesson(t); t.click("#slSec [data-id=s6]"); wait(s, "s6", 0); t2 = pics(teacher(ctx, seed_db([MIA, PLAIN]), errs)); t2.wait_for_timeout(900); t2.click("[data-a=sw-close]") if t2.locator("[data-a=sw-close]").count() else None; lesson(t2); t.bring_to_front(); t.click("[data-a=live-here]") if t.locator("[data-a=live-here]").count() else None; wait(s, "s6", 0)
    t2.click("[data-a=pl-open]"); t2.wait_for_selector("#plDoc h2"); t2.click("[data-a=rs-open]"); t2.wait_for_timeout(400); check(view(s) == ["show", "s6", 0] and t2.locator("#slBar").count() == 0, "the plan and run sheet in a second tab don't disturb the slide")
    t.click("header [data-a=sw-to][data-v=sheet]"); t.wait_for_selector("#slBar"); t2.click("[data-a=nav-games]"); t2.click("#slSec [data-id=s4]"); check(wait(s, "s4", 0), "a slide opened in the second tab takes over"); t.wait_for_timeout(300); check(t.locator("#slBar").count() == 0, "…and the first tab's bar goes")
    t2.close(); ctx.close()
    # carry on from where it was
    ctx = b.new_context(viewport={"width":390, "height":844}); t = pics(teacher(ctx, seed_db([MIA]), errs)); lesson(t); url = class_url(t); s = pics(student(ctx, url, errs)); peers(t, 1)
    t.click("#slSec [data-id=s1]"); nxt(t, 4); wait(s, "s1", 4); t.click("[data-a=sw-close]"); gone(s, "sready"); t.click("#slSec [data-id=s1]"); check(wait(s, "s1", 0) and "Carry on from tap 4 of 6" in t.inner_text(".sw-was"), "opened again: from its start, with the offer to carry on")
    t.click("[data-a=sw-was]"); check(wait(s, "s1", 4) and t.locator("[data-a=sw-was]").count() == 0, "Carry on goes to that step")
    t.click("[data-a=sw-close]"); t.click("#slSec [data-id=s1]"); nxt(t); check(wait(s, "s1", 1) and t.locator("[data-a=sw-was]").count() == 0, "starting over instead puts the offer away"); t.click("[data-a=sw-close]")
    t.click("#slSec [data-id=s2]"); check(wait(s, "s2", 0) and t.locator("[data-a=sw-was]").count() == 0, "a slide not opened before has no offer"); t.click("[data-a=sw-close]"); s.close(); peers(t, 0)
    t.click("#slSec [data-id=s1]"); t.wait_for_selector("#slStage"); check("Carry on from tap 1 of 6" in t.inner_text(".sw-chip"), "full screen: a small button offers it"); t.click(".sw-chip"); check(view(t) == ["show", "s1", 1] and t.locator(".sw-chip").count() == 0, "…and only that button, not a tap on the slide")
    t.click("[data-a=sw-peek]"); t.click(".sw-peek [data-v=plan]"); t.wait_for_selector("#slBar"); check("Slide still open" in t.inner_text("#slBar"), "alone: the plan from the ⋯ panel"); t.click("[data-a=sw-return]"); check(wait(t, "s1", 1) and t.locator("#slStage").count() == 1 and t.locator("#slSay").count() == 0, "…and back to the full-screen slide, without his lines"); t.click("[data-a=sw-peek]"); t.click(".sw-peek [data-v=sheet]"); t.wait_for_selector("#slBar")
    t.evaluate("() => { __T.UI.sl.t0 -= 7 * 3600e3; }"); t.click(".rs-tk >> nth=0"); t.click("[data-a=pl-open]"); t.wait_for_selector("#plDoc h2"); t.reload(); t.wait_for_selector("#plDoc h2", timeout=8000); check(t.locator("#slBar").count() == 0, "a slide left up hours ago is gone when the app is opened again"); ctx.close()

    # ---- 2. the picture fails on the student's screen only
    ctx = b.new_context(viewport={"width":390, "height":844}); t = pics(teacher(ctx, seed_db([MIA]), errs)); lesson(t); url = class_url(t); s = pics(student(ctx, url, errs)); s.route("https://pics.example.org/ok*", lambda r: r.fulfill(status=429, body="slow down")); peers(t, 1); ev(s, REC)
    t.click("#slSec [data-id=s5]"); wait(s, "s5", 0); t.wait_for_function("document.querySelector('#slTool.warn')", timeout=5000)
    check("on Mia’s screen" in t.inner_text("#slTool") and "without the picture" in t.inner_text("#slSt") and t.locator("#slFind").count() == 1 and t.locator(".sw-prev img").count() == 1 and s.locator(".sw img").count() == 0, "fails only on her side: his page says so and offers Find a picture: %r" % t.inner_text("#slTool")[:60])
    ms = [m for m in ev(s, "__msgs") if m["t"] == "slp"]; check(ms and all(set(m) <= {"t", "gen", "sid", "h", "v", "from", "r", "b"} and re.match(r"^[0-9a-f]{1,8}$", m["h"]) for m in ms) and len(ms) <= 3, "her page sends only the slide's id and ok / bad, no address (%d)" % len(ms))
    t.click("header [data-a=sw-to][data-v=sheet]"); check("without the picture" in t.inner_text("#slBar"), "the bar says it too"); t.click("[data-a=sw-return]"); t.wait_for_selector("#slTool.warn")
    t.reload(); wait(t, "s5", 0, 8000); peers(t, 1); ok = True
    try: t.wait_for_selector("#slTool.warn", timeout=5000)
    except Exception: ok = False
    check(ok, "his page reloads: told again")
    t.fill("#slPic", "https://pics.example.org/pasted2.jpg"); t.click("[data-a=sw-pic]"); s.wait_for_selector(".sw-pic img", timeout=5000); t.wait_for_timeout(400); check(t.locator("#slTool.warn").count() == 0 and "without" not in t.inner_text("#slSt"), "a pasted picture that does load there clears the notice")
    pick(t, "s2"); wait(s, "s2", 0); t.wait_for_selector("#slTool.warn"); s.close(); peers(t, 0); t.wait_for_timeout(200); check(t.locator("#slTool.warn").count() == 0, "she leaves: no notice about a screen that isn't there"); ctx.close()

    # ---- 3. a double tap stops at the next slide
    ctx = b.new_context(viewport={"width":390, "height":844}); t = pics(teacher(ctx, seed_db([dict(MIA, slides=[dict(S5, story=S5["story"][:1], part="1A"), dict(S1, part="1A"), S6])]), errs)); lesson(t); url = class_url(t); s = pics(student(ctx, url, errs)); peers(t, 1); ev(t, "window.__hop = 400")
    t.click("#slSec [data-id=s5]"); wait(s, "s5", 0); t.dblclick("[data-a=sw-next]"); t.wait_for_timeout(60); check(view(t) == ["show", "s1", 0], "a double tap over the end of a slide stops at the start of the next %s" % view(t))
    t.wait_for_timeout(420); t.dblclick("[data-a=sw-next]"); check(view(t) == ["show", "s1", 2], "within a slide both taps count"); t.click("[data-a=sw-back]"); t.click("[data-a=sw-back]"); t.dblclick("[data-a=sw-back]"); check(view(t) == ["show", "s5", 1], "backwards too %s" % view(t))
    s.close(); peers(t, 0); t.click("[data-a=sw-mode][data-v=full]"); t.wait_for_timeout(420); t.keyboard.press("ArrowRight"); t.keyboard.press("ArrowRight"); check(view(t) == ["show", "s1", 0], "the arrow keys too"); t.wait_for_timeout(420); t.keyboard.press("ArrowLeft"); t.wait_for_timeout(420); t.mouse.dblclick(350, 400); check(view(t) == ["show", "s1", 0], "…and taps on the full-screen slide"); ctx.close()

    # ---- 4. shown = used in the lesson
    def clock(pg, hhmm, day=TODAY): pg.clock.set_fixed_time(datetime.datetime.fromisoformat("%sT%s:00" % (day, hhmm)).astimezone())
    NINE = dict(MIA, runsheet=dict(SHEET, start="09:30")); R = "(__MOCK.db.results['mia-lp9_slides'] || {data:{shown:[]}}).data.shown.map(x => [x.id, new Date(x.at).toTimeString().slice(0, 5)])"
    ctx = b.new_context(viewport={"width":1180, "height":820}); t = pics(teacher(ctx, seed_db([NINE]), errs)); lesson(t); clock(t, "08:15"); t.click("#slSec [data-id=s1]"); t.wait_for_selector("#slStage"); t.keyboard.press("ArrowRight"); t.keyboard.press("Escape")
    check(ev(t, R) == [] and t.locator("#slSec small", has_text="shown").count() == 0, "a look on the morning of the lesson isn't recorded")
    clock(t, "09:21"); t.click("#slSec [data-id=s1]"); t.wait_for_selector("#slStage"); check(ev(t, R) == [["s1", "09:21"]], "just before the start, with no student screen: recorded %s" % ev(t, R)); t.keyboard.press("Escape")
    clock(t, "10:10"); t.click("#slSec [data-id=s2]"); t.wait_for_selector("#slStage"); t.keyboard.press("Escape"); check(ev(t, R) == [["s1", "09:21"], ["s2", "10:10"]], "in the lesson: recorded, the first time kept"); ctx.close()
    ctx = b.new_context(viewport={"width":1180, "height":820}); t = pics(teacher(ctx, seed_db([NINE]), errs)); lesson(t); url = class_url(t); clock(t, "08:15"); t.click("#slSec [data-id=s1]"); t.wait_for_selector("#slStage"); s = pics(student(ctx, url, errs)); wait(s, "s1", 0, 6000); peers(t, 1); t.wait_for_timeout(200); check(ev(t, R) == [["s1", "08:15"]], "a student's screen joins while it is up: it counts from then")
    clock(t, "09:40"); t.keyboard.press("ArrowRight"); t.wait_for_timeout(100); check(ev(t, R) == [["s1", "09:40"]], "shown again in the lesson itself: the lesson's time counts"); ctx.close()
    ctx = b.new_context(viewport={"width":1180, "height":820}); t = pics(teacher(ctx, seed_db([dict(MIA, runsheet=None)]), errs)); lesson(t); clock(t, "08:15"); t.click("#slSec [data-id=s1]"); t.wait_for_selector("#slStage"); check(ev(t, R) == [["s1", "08:15"]], "no run sheet, so no start time: any time on the day, as before"); ctx.close()

    # ---- 5. a student joins a full-screen slide
    ctx = b.new_context(viewport={"width":390, "height":844}); t = pics(teacher(ctx, seed_db([MIA]), errs)); lesson(t); url = class_url(t); t.click("#slSec [data-id=s1]"); t.wait_for_selector("#slStage"); t.wait_for_timeout(1400); check(t.locator(".sw-chip").count() == 0, "nobody there: no button")
    s = pics(student(ctx, url, errs)); wait(s, "s1", 0, 6000); peers(t, 1); t.wait_for_selector(".sw-chip"); cr = ev(t, "() => { const q = document.querySelector('.sw-chip').getBoundingClientRect(), e = document.querySelector('.sw-eye').getBoundingClientRect(); return [q.height >= 44, q.left >= 0, q.right < e.left - 7, q.bottom <= innerHeight]; }")
    check(t.inner_text(".sw-chip") == "Mia joined · Use as remote" and cr == [True] * 4 and "SAYSECRET" not in t.inner_text("body"), "a button says she joined; his lines stay hidden: %r %s" % (t.inner_text(".sw-chip"), cr)); t.screenshot(path=SHOTS + "/slides-joined.png")
    t.click(".sw-chip"); check(t.locator("#slSay").count() == 1 and view(t) == ["show", "s1", 0], "one tap makes it the remote, without moving the slide"); ctx.close()

    # ---- 6. grammar steps read down, and the first look is fuller
    ctx = b.new_context(viewport={"width":390, "height":844}); t = pics(teacher(ctx, seed_db([MIA]), errs)); lesson(t); url = class_url(t); s = pics(student(ctx, url, errs)); peers(t, 1)
    GEO = "() => { const r = q => [...document.querySelectorAll(q)].map(e => e.getBoundingClientRect()); const m = r('.sw-moves p'), e = r('.sw-ex p'); return { down:m.every((x, i) => !i || x.top >= m[i - 1].bottom && Math.abs(x.left - m[0].left) < 2), lines:[...document.querySelectorAll('.sw-moves p')].map(x => Math.round(x.clientHeight / parseFloat(getComputedStyle(x).lineHeight))), ex:e[0].height, top:e[0].top, bottom:e[e.length - 1].bottom / innerHeight, fs:parseFloat(getComputedStyle(document.querySelector('.sw-ex p')).fontSize) }; }"
    for w, h, least in ((1366, 657, 44), (1180, 820, 44), (820, 1180, 40), (390, 844, 22)):
        s.set_viewport_size({"width":w, "height":h}); t.click("#slSec [data-id=s1]"); wait(s, "s1", 0); s.wait_for_timeout(150); a = ev(s, GEO); t.click("[data-a=sw-next]"); wait(s, "s1", 1); s.wait_for_timeout(100); c = ev(s, GEO); nxt(t, 3); wait(s, "s1", 4); s.wait_for_timeout(100); d = ev(s, GEO)
        check(a["down"] and set(a["lines"]) == {1} and c["fs"] >= least, "%dx%d: the steps stand one under the other, each on one line; examples %d px" % (w, h, c["fs"]))
        check(a["ex"] >= c["ex"] and a["bottom"] > c["bottom"] and a["top"] - c["top"] <= h * .1 + 2 and abs(c["top"] - d["top"]) < 1, "…the examples start larger and lower (to %d%% of the height), settle at the first tap, then nothing moves" % (a["bottom"] * 100)); t.click("[data-a=sw-close]"); gone(s, "sready")
    ctx.close()

    # ---- what his next tap brings, on Sam's screen only (1 Jan 2027: until then always the next slide)
    ctx = b.new_context(viewport={"width":390, "height":844}); t = pics(teacher(ctx, seed_db([MIA]), errs)); lesson(t); url = class_url(t); s = pics(student(ctx, url, errs)); peers(t, 1); ev(t, REC)
    t.click("#slSec [data-id=s1]"); wait(s, "s1", 0); m0 = t.inner_text(".sw-mini"); check("I → We" in m0 and "my → our" not in m0 and "Your next tap" in t.inner_text("#slAfter > p") and "I → We" in t.inner_text("#slAfter > p"), "with taps left it is this slide after the next tap: %r" % m0)
    nxt(t, 6); wait(s, "s1", 6); t.wait_for_selector(".sw-mini img", timeout=5000); mini = t.inner_text(".sw-mini")
    check("caNAL" in mini and "Boats go along" in mini and "A new word" in t.inner_text("#slAfter > p") and "SECRET" not in mini, "at the end, the slide to come with its picture: %r" % mini)
    check("canal" not in seen(s).lower() and s.locator(".sw-mini, #slAfter").count() == 0 and "canal" not in json.dumps([m for m in ev(t, "__msgs") if m["t"] == "sl"]).lower(), "…which never leaves his screen before it is opened")
    t.click("[data-a=sw-back]"); wait(s, "s1", 5); check("caNAL" not in t.inner_text(".sw-mini") and "In the test" in t.inner_text(".sw-mini"), "one tap back: this slide again"); t.mouse.click(*ev(t, "() => { const e = document.querySelector('.sw-mini'); e.scrollIntoView({ block:'center' }); const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }")); s.wait_for_timeout(150); check(view(s) == ["show", "s1", 5], "a tap on it does nothing")
    pick(t, "s4"); wait(s, "s4", 0); check("What are they selling?" in t.inner_text(".sw-mini") and "Long ago" not in t.inner_text(".sw-mini"), "it shows the slide as it opens, not what later taps bring")
    pick(t, "s2"); wait(s, "s2", 0); t.wait_for_selector(".sw-mini .sw-nopic", timeout=5000); check(t.locator("#slTool.warn").count() == 0, "a dead picture on the next slide shows as the student would see it, before he gets there")
    pick(t, "s7"); wait(s, "s7", 0); nxt(t, 2); wait(s, "s7", 2); check(t.locator("#slAfter").count() == 0, "the end of the last slide has none"); check(not clean(s), "nothing of his on her page")
    for w, h in ((390, 844), (844, 390), (1180, 820), (1440, 900)):
        t.set_viewport_size({"width":w, "height":h}); pick(t, "s1"); t.wait_for_timeout(150); g = ev(t, "() => { const a = document.querySelector('.sw-mini'), r = a.getBoundingClientRect(), v = document.querySelector('.sw-prev').getBoundingClientRect(); return [document.documentElement.scrollWidth <= innerWidth, r.width < v.width, r.top >= v.bottom, [...a.querySelectorAll('.sw-in *')].every(x => { const q = x.getBoundingClientRect(); return q.bottom <= r.bottom + 1 && q.right <= r.right + 1; })]; }"); check(g == [True] * 4, "%dx%d: under her screen's preview, smaller than it, whole %s" % (w, h, g)); t.screenshot(path=SHOTS + "/slides-after-%d.png" % w)
    ctx.close()

    # ---------------- homework links and guests ----------------
    ctx = b.new_context(viewport={"width":390, "height":844}); t = pics(teacher(ctx, seed_db([MIA]), errs)); lesson(t); menu_click(t, "[data-a=slink][data-g=g1]"); t.wait_for_function("(document.getElementById('slinkUrl') || {}).value"); hw = t.input_value("#slinkUrl"); t.click("[data-a=slink-close]")
    h = pics(student(ctx, hw, errs)); h.wait_for_selector("[data-a=s-start]"); t.wait_for_timeout(500); t.click("#slSec [data-id=s1]"); h.wait_for_timeout(700)
    check(ev(h, "__T.UI.view") == "sready" and h.locator(".sw").count() == 0 and not clean(h) and t.locator("#slStage").count() == 1, "a homework page never takes a slide, and doesn't count as her screen")
    ctx.close()
    # a guest: slides in a showcase lesson work and are recorded; Sam's own slides, links and record never load
    ctx = b.new_context(viewport={"width":1180, "height":820}); t = pics(teacher(ctx, seed_db([MIA]), errs)); t.wait_for_selector("#stuSec"); t.click("[data-a=tst-open-page]"); t.wait_for_timeout(200)
    t.click("[data-a=tst-sc-reset]"); t.click("[data-a=tst-sc-go]"); t.wait_for_timeout(1500); db = ev(t, "JSON.parse(JSON.stringify(__MOCK.db))"); db["results"]["mia-lp9_slides"] = {"id":"mia-lp9_slides", "data":{"id":"mia-lp9_slides", "packId":"mia-lp9", "student":"Mia", "type":"slides", "shown":[], "pics":{"s2":{"u":"https://pics.example.org/pastedSECRET.jpg", "at":"2026-12-30T00:00:00Z"}}}}; ctx.close()
    sc = [k for k, r in db["packs"].items() if k.startswith("~sc-") and (r["data"].get("slides"))]; check(len(sc) == 1 and len(db["packs"][sc[0]]["data"]["slides"]) == 2, "Reset showcase gives one lesson two slides %s" % sc)
    ctx = b.new_context(viewport={"width":1180, "height":820}); g = pics(guest(ctx, db, errs)); g.wait_for_selector("#stuSec", timeout=8000)
    seen = ev(g, "JSON.stringify([__T.RAW, __T.SLLOG, __T.PACKS])"); check("pastedSECRET" not in seen and "mia-lp9" not in seen and "SAYSECRET" not in seen, "a guest's page never has Sam's slides or a picture link he pasted")
    g.click("text=Leo · LP23"); g.wait_for_timeout(400); g.click("[data-a=nav-games]"); g.wait_for_selector("#slSec"); g.clock.set_fixed_time(datetime.datetime.fromisoformat(TODAY + "T22:00:00").astimezone()); g.click("#slSec [data-id=s1]"); g.wait_for_timeout(400)
    check(ev(g, "__T.UI.view") == "show" and ev(g, "id => !!__MOCK.db.results[id + '_slides']", sc[0]), "a guest opens a showcase slide, and it is recorded under the guest rules"); ctx.close()
    check(not errs, "no page errors %s" % errs[:4])
    b.close()
done()
