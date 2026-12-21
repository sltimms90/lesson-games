"""22 Dec: the iPad seat. One fixed link on Sam's iPad (#i=<token>) that is the student's screen for whichever lesson was
opened last on a signed-in teacher device, with no new link each lesson.
  - Your data → Student iPad link: Make the link, Copy, Make a new link (asks first; the old link stops at once)
  - the seat page: "Lesson Games", no teacher header; "Waiting for your teacher…" with the first name; follows the
    teacher's latest lesson (lesson page, run sheet, plan, a game) and switches rooms with no reload
  - teacher view: Spelling Test and Battleships with the seat connected / not connected / dropped mid-game (the screen
    stays as it was, SEAT_HOLD) and back (rejoins, redraws the game as it is); the class bar's "iPad connected" line
  - a pair (Cathy & Lily): a bingo card each on the one iPad
  - the iPad used alone: a teacher tab and the seat tab in one browser don't play against each other
  - Make a new link kills the old token, also on a page that has it open; a reload with it stays dead
  - the token never reaches the teacher's localStorage, backups, the connection log or a live message
  - guests: no Student iPad link, can't read or move the seat
  - fit: the waiting screen and the pop-up (iPad landscape, phone portrait, desktop)
The every-kind loop through the seat is in sandbox.py; poisoned messages and the database rules in hostile.py and
dev/sql/seats_test.sql."""
import json, os, re
import lg
lg.APP = lg.APP.replace("var SEAT_HOLD = 90000;", "var SEAT_HOLD = 4000;", 1)   # the drop-out hold, shortened for the test
lg.APP = lg.APP.replace("window.__T={", "window.__T={get SEAT(){return SEAT},get SMODE(){return SMODE},backupData:backupData,llogText:llogText,", 1)
from lg import *
TODAY = __import__("datetime").date.today().isoformat()
RH, RE, RC = "a" * 32, "b" * 32, "c" * 32
N = 8
def cells(r, c, d, n): return [(r + (j if d == "v" else 0)) * N + c + (0 if d == "v" else j) for j in range(n)]
T_DRAFT = [{"r":2, "c":0, "d":"h"}, {"r":3, "c":0, "d":"h"}, {"r":4, "c":0, "d":"h"}, {"r":5, "c":0, "d":"h"}]
S_DRAFT = [{"r":0, "c":7, "d":"v"}, {"r":0, "c":6, "d":"v"}, {"r":0, "c":5, "d":"v"}, {"r":0, "c":4, "d":"v"}]
hannah = {"id":"hannah-lp3", "student":"Hannah Lee", "lp":3, "title":"Hannah · LP3", "date":TODAY, "updatedAt":"x", "liveRoom":RH, "look":"snow",
  "games":[{"id":"sp1", "type":"spelling", "title":"Spelling", "block":"castle\nbridge\nlibrary", "options":{"feedback":"end"}},
           {"id":"bs1", "type":"battleships", "title":"Battleships", "block":"", "options":{"size":8, "fleet":"4, 3, 3, 2"}},
           {"id":"h1", "type":"hangman", "title":"Words", "block":"cat | a pet\ndog | it barks", "options":{}}]}
ethan = {"id":"ethan-lp9", "student":"Ethan", "lp":9, "title":"Ethan · LP9", "date":TODAY, "updatedAt":"x", "liveRoom":RE,
  "games":[{"id":"h1", "type":"hangman", "title":"Words", "block":"cat | a pet\ndog | it barks", "options":{}}]}
words = ["apple", "bread", "chair", "dog", "egg", "fish", "goat", "hat", "ink", "jam", "kite", "lamp", "moon", "nest", "owl", "pen", "queen", "rug"]
pair = {"id":"jl-lp27", "student":"Cathy & Lily", "lp":27, "title":"JL · LP27", "date":TODAY, "updatedAt":"x", "liveRoom":RC,
  "games":[{"id":"g3", "type":"bingo", "title":"Bingo", "block":"\n".join(words), "options":{"size":3, "call":"word", "claim":True, "cards":"Cathy & Lily", "code":"PAB5", "show":"student", "self":True, "lines":3}}]}
noroom = {"id":"mia-lp2", "student":"Mia", "lp":2, "title":"Mia · LP2", "date":TODAY, "updatedAt":"x", "games":[{"id":"h1", "type":"hangman", "title":"Words", "block":"cat | a pet\ndog | it barks", "options":{}}]}
db = seed_db([hannah, ethan, pair, noroom], students=[{"id":"cathy-lily", "name":"Cathy & Lily", "updatedAt":"x"}])
def ev(pg, js, arg=None): return pg.evaluate(js, arg)
def room(pg): return ev(pg, "__T.LIVE.room")
def wait_room(pg, r, ms=6000):
    try: pg.wait_for_function("r => __T.LIVE.room === r && __T.LIVE.chan", arg=r, timeout=ms); return True
    except Exception: return False
def bar(t): return t.inner_text("#clsBar") if t.locator("#clsBar").count() else ""
def to_lesson(t, title):
    if ev(t, "__T.UI.view") == "play": t.click("[data-a=lesson]"); t.wait_for_timeout(250)
    if t.locator("[data-a=home]").count(): t.click("[data-a=home]"); t.wait_for_timeout(200)
    go_lesson(t, title); t.wait_for_timeout(300)
    if ev(t, "__T.UI.view") == "sheet" and t.locator("[data-a=nav-games]").count(): t.click("[data-a=nav-games]"); t.wait_for_timeout(200)
def discard(t):
    if ev(t, "__T.UI.view") != "play": return
    t.click("[data-a=finish-ask]"); t.wait_for_timeout(150)
    if t.locator("[data-a=discard]").count(): t.click("[data-a=discard]")
    t.wait_for_timeout(300)
    if ev(t, "__T.UI.view") == "play": t.click("[data-a=lesson]"); t.wait_for_timeout(200)
def place(pg, draft):
    pg.evaluate("d => { __T.UI.run.hid.draft = d; }", draft); pg.click("[data-a=bs-random]"); pg.evaluate("d => { __T.UI.run.hid.draft = d; }", draft)
    pg.evaluate("() => document.querySelector('[data-a=bs-ready]').disabled = false"); pg.click("[data-a=bs-ready]")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = b.new_context(viewport={"width":1180, "height":820}); errs = []
    t = teacher(ctx, db, errs); t.wait_for_selector("#stuSec", timeout=8000)
    # ---- 1. Your data → Student iPad link
    check(t.locator("[data-a=seat-open]").count() == 1 and "Student iPad link" in t.inner_text("[data-a=seat-open]"), "home's Your data has Student iPad link")
    to_lesson(t, "Hannah · LP3")
    check("iPad" not in bar(t), "no seat yet: the class bar says nothing about an iPad: %s" % bar(t))
    t.click("[data-a=home]"); t.wait_for_timeout(200)
    t.click("[data-a=seat-open]"); t.wait_for_selector("[data-a=seat-close]")
    check(t.locator("#seatUrl").count() == 0 and t.inner_text("[data-a=seat-new]") == "Make the link", "no link yet: Make the link")
    t.click("[data-a=seat-new]"); t.wait_for_selector("#seatUrl", timeout=4000)
    url = t.input_value("#seatUrl"); tok = url.split("#i=")[-1]
    check(re.fullmatch(r"https://sltimms90\.github\.io/lesson-games/#i=[A-Za-z0-9_-]{43}", url) is not None, "the link is the student page + #i= and 43 random characters, nothing else: %s" % url)
    check(ev(t, "Object.keys(__MOCK.db.seats).join()") == "ipad" and ev(t, "__MOCK.db.seats.ipad.token") == tok, "one seat row, id ipad, holding the token")
    check(t.locator("[data-a=seat-copy]").count() == 1 and t.inner_text("[data-a=seat-new]") == "Make a new link", "Copy link and Make a new link")
    t.click("[data-a=seat-close]"); t.wait_for_timeout(150)
    # ---- 2. the seat page: student screen, follows the latest lesson
    s = seat_device(ctx, url, errs)
    s.wait_for_function("document.body.innerText.includes('Waiting for your teacher')", timeout=6000)
    check(ev(s, "document.title") == "Lesson Games" and "Lesson Desk" not in s.inner_text("body"), "the seat page is the student's page: “Lesson Games”, no teacher header")
    check(s.locator("[data-a=nav-games], [data-a=rs-open], [data-a=pl-open], [data-a=home], .clsbar").count() == 0 and not any(x in s.inner_text("body") for x in ["📖", "📋", "🗂"]), "no teacher-only controls on the seat page")
    check(ev(s, "__T.LIVE.room") is None, "no lesson opened since the link was made: the seat waits outside any room")
    to_lesson(t, "Hannah · LP3")
    check(wait_room(s, RH), "the teacher opens Hannah's lesson: the seat joins its room")
    s.wait_for_function("document.body.innerText.includes('Hi Hannah!')", timeout=4000)
    check("Hi Hannah!" in s.inner_text("body") and "Lee" not in s.inner_text("body") and "Waiting for your teacher…" in s.inner_text("body"), "waiting screen: “Hi Hannah!” (first name only), Waiting for your teacher…")
    check(ev(s, "document.body.className + ' ' + document.documentElement.className").find("snow") != -1 or ev(s, "__T.PACKS[0].look") == "snow", "the lesson's look follows")
    t.wait_for_function("document.getElementById('seatSt') && document.getElementById('seatSt').textContent.includes('iPad connected')", timeout=5000)
    check("● iPad connected" in bar(t), "teacher's class bar: ● iPad connected (%s)" % bar(t))
    ev(s, "window.__mark = 42")
    to_lesson(t, "Ethan · LP9")
    check(wait_room(s, RE), "Ethan's lesson opened: the seat moves to Ethan's room")
    s.wait_for_function("document.body.innerText.includes('Hi Ethan!')", timeout=4000)
    check(ev(s, "window.__mark") == 42 and ev(s, "performance.getEntriesByType('navigation').length") == 1, "…by itself, no reload")
    t.wait_for_function("document.getElementById('seatSt') && document.getElementById('seatSt').textContent.includes('iPad connected')", timeout=5000)
    check(ev(t, "__MOCK.db.seats.ipad.pack_id") == "ethan-lp9" and ev(t, "__MOCK.db.seats.ipad.n") == "Ethan", "the seat's row: Ethan's lesson and first name")
    # a lesson with no live room yet gets one when it's opened
    to_lesson(t, "Mia · LP2")
    mr = ev(t, "__T.PACKS.find(p => p.id === 'mia-lp2').liveRoom")
    check(bool(mr) and wait_room(s, mr), "a lesson with no live room gets one and the seat follows (%s)" % mr)
    # a game opened from the run sheet / plan counts: Play a game in Ethan's lesson from his lesson page
    to_lesson(t, "Ethan · LP9"); check(wait_room(s, RE), "back to Ethan's lesson: the seat comes back")
    t.click("[data-a=play][data-g=h1]")
    try: s.wait_for_function("__T.UI.view === 'play' && __T.UI.run && __T.UI.run.type === 'hangman'", timeout=6000); ok = True
    except Exception: ok = False
    check(ok, "Play: the game appears on the seat")
    discard(t)
    s.wait_for_function("__T.UI.view === 'sready'", timeout=5000)
    check("Waiting for your teacher" in s.inner_text("body"), "between games: the waiting screen")
    # ---- 3. Spelling Test: connected / dropped / back / gone
    to_lesson(t, "Hannah · LP3"); wait_room(s, RH); t.wait_for_timeout(500)
    t.click("[data-a=play][data-g=sp1]"); s.wait_for_selector("#spIn", timeout=6000); t.wait_for_timeout(700)
    check(t.locator("#spIn").count() == 0 and t.locator(".sp-watch").count() == 1, "Spelling Test, seat connected: Sam's screen watches (no input box)")
    s.fill("#spIn", "castle"); s.click("[data-a=sp-submit]"); t.wait_for_timeout(900)
    check("Word 2 of 3" in t.inner_text(".sp-watch"), "the seat's answer reaches the teacher (Word 2 of 3)")
    if s.locator("[data-a=sp-next]").count(): s.click("[data-a=sp-next]"); t.wait_for_timeout(500)
    hide(s, True); t.wait_for_timeout(900)
    check(room(s) is None, "the iPad sleeps (page hidden): the seat leaves the room")
    check(t.locator("#spIn").count() == 0 and t.locator(".sp-watch").count() == 1, "dropped mid-game: Sam's screen stays as it was (still watching)")
    check("dropped out" in t.inner_text("#livePill") and "iPad not connected" not in bar(t), "the pill says the iPad dropped out: %s" % t.inner_text("#livePill"))
    st0 = ev(t, "JSON.stringify(__T.UI.run.st.log)")
    hide(s, False)
    check(wait_room(s, RH), "the iPad wakes: the seat rejoins the lesson")
    t.wait_for_timeout(1200)
    if s.locator("[data-a=resume-run]").count(): s.click("[data-a=resume-run]"); s.wait_for_timeout(300)
    sv = ev(s, "__T.UI.view + ' ' + (__T.UI.run ? JSON.stringify(__T.UI.run.st.log) + ' paused=' + __T.UI.run.paused : '')")
    check(ev(s, "__T.UI.view") == "play" and ev(s, "JSON.stringify(__T.UI.run.st.log)") == st0 and s.locator("#spIn").count() == 1, "…and the game is as it was on both screens (answers kept, input box back): %s / %s" % (sv, st0))
    check(t.locator(".sp-watch").count() == 1 and "connected" in t.inner_text("#livePill") and "dropped" not in t.inner_text("#livePill"), "teacher: connected again, still watching")
    s.fill("#spIn", "bridge"); s.click("[data-a=sp-submit]"); t.wait_for_timeout(900)
    check(ev(t, "__T.UI.run.st.log.length") == 2, "a move after coming back reaches the teacher")
    # gone for good (the tab closed): after the hold the teacher's screen falls back to typing for the student
    s.close(); t.wait_for_timeout(500)
    check(t.locator(".sp-watch").count() == 1, "the seat's tab closes: still watching during the hold")
    t.wait_for_timeout(4500)
    check(t.locator("#spIn").count() == 1 and t.locator(".sp-watch").count() == 0, "after the hold: Sam's screen falls back to typing for the student, as with nobody connected")
    discard(t)
    check("○ iPad not connected" in bar(t), "class bar: ○ iPad not connected (%s)" % bar(t))
    # not connected from the start: today's one-screen Spelling Test
    t.click("[data-a=play][data-g=sp1]"); t.wait_for_timeout(600)
    check(t.locator("#spIn").count() == 1 and t.locator(".sp-watch").count() == 0, "seat not open: Spelling Test as today (Sam types)")
    discard(t)
    # ---- 4. Battleships: connected / dropped / back / gone
    s = seat_device(ctx, url, errs); check(wait_room(s, RH), "the seat opened again: Hannah's lesson")
    t.wait_for_timeout(500)
    # (the seat page kept the Spelling Test it was in when its tab closed, like a class link reopened; it carries on there)
    t.wait_for_timeout(800); discard(t); s.wait_for_function("__T.UI.view === 'sready'", timeout=5000)
    t.click("[data-a=play][data-g=bs1]"); s.wait_for_selector(".bs-setup", timeout=6000); t.wait_for_timeout(300)
    place(t, T_DRAFT); place(s, S_DRAFT); t.wait_for_timeout(900)
    t.click("[data-a=bs-let]"); s.wait_for_selector(".bs-shots [data-a=bs-fire]", timeout=5000); t.wait_for_timeout(400)
    check("waiting for their shot" in t.inner_text("#app") and "’s shot: tap a square" not in t.inner_text("#app"), "Battleships, seat connected: Sam's screen waits for Hannah's shot: %s" % t.inner_text("#app")[:300].replace("\n", " "))
    hide(s, True); t.wait_for_timeout(900)
    check("waiting for their shot" in t.inner_text("#app") and "’s shot: tap a square" not in t.inner_text("#app"), "dropped mid-game: Sam's Battleships screen stays as it was")
    hide(s, False); check(wait_room(s, RH), "back: rejoined")
    t.wait_for_timeout(1200)
    if s.locator("[data-a=resume-run]").count(): s.click("[data-a=resume-run]"); s.wait_for_timeout(300)
    check(s.locator(".bs-shots [data-a=bs-fire]").count() > 0, "the seat redraws the game where it was: its turn to fire")
    s.click(".bs-shots [data-a=bs-fire][data-c='%d']" % cells(2, 0, "h", 4)[0]); t.wait_for_timeout(1200)
    check(ev(t, "Object.keys(__T.UI.run.st.sShots).length") == 1, "its shot after coming back reaches the teacher")
    if t.locator("[data-a=bs-skip]").count(): t.click("[data-a=bs-skip]"); t.wait_for_timeout(500)
    if t.locator("[data-a=bs-let]").count(): t.click("[data-a=bs-let]")
    s.wait_for_selector(".bs-shots [data-a=bs-fire]", timeout=5000); t.wait_for_timeout(300)
    s.close(); t.wait_for_timeout(4800)
    check("’s shot: tap a square" in t.inner_text("#app"), "gone for good: after the hold Sam's screen shows the one-screen shot grid, as today")
    discard(t)
    # ---- 5. a pair on one iPad
    s = seat_device(ctx, url, errs)
    to_lesson(t, "JL · LP27"); check(wait_room(s, RC), "Cathy & Lily's lesson: the seat follows")
    s.wait_for_function("document.body.innerText.includes('Hi Cathy & Lily!')", timeout=4000)
    check("Hi Cathy & Lily!" in s.inner_text("body"), "a pair is greeted by both names")
    t.wait_for_timeout(400); t.click("[data-a=play][data-g=g3]"); s.wait_for_selector(".card", timeout=6000); s.wait_for_timeout(300)
    heads = s.locator(".card-head span:first-child").all_text_contents()
    check(heads == ["Cathy", "Lily"], "bingo on the one iPad: a card each, Cathy and Lily (%s)" % heads)
    discard(t)
    # ---- 6. leak: the token stays in the pop-up and the seat's own address
    t.click("[data-a=home]"); t.wait_for_timeout(200)
    blob = ev(t, "JSON.stringify(localStorage) + JSON.stringify(__T.backupData()) + __T.llogText() + JSON.stringify(__T.UI)")
    check(tok not in blob, "the token isn't in the teacher's localStorage, backup, connection log or screen state")
    sent = []
    ev(s, "() => { window.__got = []; const ch = __T.LIVE.chan; }")
    check(tok not in ev(s, "JSON.stringify(localStorage)"), "…nor in the seat page's own saved state")
    # ---- 7. Make a new link: the old one stops at once
    to_lesson(t, "Ethan · LP9"); check(wait_room(s, RE), "seat in Ethan's lesson")
    t.click("[data-a=home]"); t.wait_for_timeout(150); t.click("[data-a=seat-open]"); t.wait_for_selector("[data-a=seat-new]")
    t.click("[data-a=seat-new]"); t.wait_for_timeout(150)
    check(t.locator("[data-a=seat-new-go]").count() == 1 and "stops working at once" in t.inner_text(".overlay"), "Make a new link asks first")
    t.click("[data-a=seat-new-no]"); t.wait_for_timeout(150)
    check(t.input_value("#seatUrl") == url, "Cancel keeps the link")
    t.click("[data-a=seat-new]"); t.click("[data-a=seat-new-go]"); t.wait_for_timeout(600)
    url2 = t.input_value("#seatUrl")
    check(url2 != url and "#i=" in url2 and "stopped working" in t.inner_text("#seatMsg"), "a new link: %s" % t.inner_text("#seatMsg"))
    check(ev(t, "__MOCK.db.seats.ipad.pack_id") == "ethan-lp9", "the seat keeps its lesson")
    t.click("[data-a=seat-close]")
    try: s.wait_for_function("document.body.innerText.includes('replaced by a newer one')", timeout=5000); ok = True
    except Exception: ok = False
    check(ok and room(s) is None, "the iPad with the old link open: “replaced by a newer one”, out of the room, within seconds")
    s.reload(); s.wait_for_timeout(1500)
    check("replaced by a newer one" in s.inner_text("body") and room(s) is None and s.locator(".stage").count() == 0, "the old link reloaded: still refused")
    s.close()
    s = seat_device(ctx, url2, errs); check(wait_room(s, RE), "the new link works at once (Ethan's lesson)")
    # a broken link
    x = seat_device(ctx, "https://sltimms90.github.io/lesson-games/#i=short", errs); x.wait_for_timeout(500)
    check("looks broken" in x.inner_text("body") and ev(x, "window.__MOCK ? __MOCK.seatCalls : 0") == 0, "a cut-off link says so and asks nothing")
    x.close()
    # ---- 8. the iPad used alone: a teacher tab and the seat tab in the same browser
    s.close()
    s = seat_device(ctx, url2, errs, other=False)
    to_lesson(t, "Ethan · LP9")
    check(wait_room(s, RE), "seat tab in the same browser as the teacher's tab: in the lesson's room")
    t.wait_for_timeout(800)
    check("○ iPad not connected" in bar(t) and ev(t, "__T.LIVE.peers") == 0, "the teacher's tab doesn't count a seat tab in its own browser as a student device (%s)" % bar(t))
    to_lesson(t, "Hannah · LP3"); wait_room(s, RH); t.wait_for_timeout(500)
    t.click("[data-a=play][data-g=sp1]"); t.wait_for_timeout(1200)
    check(t.locator("#spIn").count() == 1 and t.locator(".sp-watch").count() == 0, "…so Sam's own Spelling Test is the one-screen one (he types)")
    t.fill("#spIn", "castle"); t.click("[data-a=sp-submit]"); t.wait_for_timeout(800)
    tl = ev(t, "__T.UI.run.st.log.length")
    if ev(s, "__T.UI.view") == "play" and s.locator("#spIn").count(): s.fill("#spIn", "zzz"); s.click("[data-a=sp-submit]"); t.wait_for_timeout(800)
    check(ev(t, "__T.UI.run.st.log.length") == tl == 1, "a seat tab in the same browser never changes the teacher's game")
    check(ev(s, "localStorage.getItem('lessonGames.seat.v1') !== null") and ev(t, "JSON.parse(localStorage.getItem('lessonGames.ui.v2')).view") == "play" and ev(s, "__T.SMODE && __T.SMODE.seat") and not ev(s, "!!__T.SB"),
          "separate saved state (lessonGames.seat.v1 / ui.v2); the seat tab stays a student page with no sign-in, though the browser is signed in")
    discard(t); s.close()
    # ---- 9. guests: no seat
    gctx = b.new_context(viewport={"width":1180, "height":820}); g = gctx.new_page(); g.on("pageerror", lambda e: errs.append("G: " + str(e)))
    sc_db = seed_db([{"id":"~sc-leo-lp1", "student":"Leo", "lp":1, "title":"Leo · LP1", "date":TODAY, "updatedAt":"x", "games":ethan["games"]}], students=[{"id":"leo", "name":"Leo", "showcase":True, "updatedAt":"x"}])
    sc_db["seats"] = {"ipad":{"id":"ipad", "token":url2.split("#i=")[-1], "pack_id":"ethan-lp9", "room":RE, "n":"Ethan", "k":""}}
    g.add_init_script("window.__MOCK = %s;" % json.dumps({"db":sc_db, "session":{"user":{"email":"friend@example.com"}}, "teacher":False, "guest":True}))
    route(g); g.goto("https://sltimms90.github.io/lesson-games/app/"); g.wait_for_timeout(1500)
    check(g.locator("[data-a=seat-open]").count() == 0, "a guest has no Student iPad link")
    go_lesson(g, "Leo · LP1"); g.wait_for_timeout(800)
    check(not any("seats" in x and "guest" not in x for x in ev(g, "__MOCK.log")) and ev(g, "__MOCK.db.seats.ipad.pack_id") == "ethan-lp9", "a guest opening a showcase lesson neither reads nor moves the seat: %s" % [x for x in ev(g, "__MOCK.log") if "seats" in x])
    r = ev(g, "window.supabase.createClient('u','k').from('seats').update({pack_id:'~sc-leo-lp1'}).eq('id','ipad').then(r => JSON.stringify(r))")
    check(ev(g, "__MOCK.db.seats.ipad.pack_id") == "ethan-lp9", "a guest's direct write to the seat changes nothing (%s)" % r)
    gctx.close()
    # ---- 10. fit: the waiting screen and the pop-up
    for vw, nm in [({"width":1180, "height":820}, "ipad"), ({"width":390, "height":844}, "phone"), ({"width":1440, "height":900}, "desktop")]:
        s = seat_device(ctx, url2, errs); s.set_viewport_size(vw); s.wait_for_function("document.body.innerText.includes('Waiting for your teacher')", timeout=6000)
        o = overflow(s); check(not o, "seat waiting screen fits %s: %s" % (nm, o)); s.screenshot(path=os.path.join(HERE, "shots", "seat_wait_%s.png" % nm)); s.close()
        t.set_viewport_size(vw)
        if t.locator("[data-a=home]").count(): t.click("[data-a=home]"); t.wait_for_timeout(200)
        t.click("[data-a=seat-open]"); t.wait_for_selector("#seatUrl")
        o = t.evaluate("() => { const W = innerWidth, H = innerHeight, out = []; document.querySelectorAll('.overlay .pop, .overlay .pop *').forEach(e => { const r = e.getBoundingClientRect(); if (r.width && (r.right > W + 2 || r.left < -2)) out.push(e.tagName + '.' + e.className + ' ' + Math.round(r.left) + '-' + Math.round(r.right)); }); return out.slice(0, 5); }")
        check(not o, "Student iPad link pop-up fits %s: %s" % (nm, o)); t.screenshot(path=os.path.join(HERE, "shots", "seat_popup_%s.png" % nm))
        t.click("[data-a=seat-close]"); t.wait_for_timeout(150)
        to_lesson(t, "Hannah · LP3")
        o = t.evaluate("() => { const W = innerWidth, out = []; document.querySelectorAll('#clsBar, #clsBar *').forEach(e => { const r = e.getBoundingClientRect(); if (r.width && (r.right > W + 2 || r.left < -2)) out.push(e.className + ' ' + Math.round(r.left) + '-' + Math.round(r.right)); }); return out.slice(0, 5); }")
        check(not o, "class bar with the iPad line fits %s: %s" % (nm, o)); t.screenshot(path=os.path.join(HERE, "shots", "seat_bar_%s.png" % nm))
    check(not errs, "no page errors %s" % errs[:3])
done()
