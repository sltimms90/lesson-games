"""Screen-fit sweep: every game type with long content at landscape iPad, desktop and phone.
Nothing may scroll or spill off screen. Screenshots go to dev/tests/shots/ (not committed).
Also the class-link bar (#clsBar) on the lesson page and run sheet, from phone to wide desktop:  python3 fit.py clsbar
The guest stripe and the Guests list (27 Nov), at the same sizes:  python3 fit.py guest
The time cues (23 Dec): run sheet, plan and a game with each cue showing:  python3 fit.py cues
The end check's carried button (27 Dec), one student and a pair:  python3 fit.py carried
The "Show it" slides (30 Dec), every layout at its limits and a little over:  python3 fit.py slides
The teacher watching a student on their own device (5 Dec): Spelling Test and Tower Defence (map):  python3 fit.py watch
(18 Dec) the Spelling Test watch screen lists every word of a 20-word test (tap one to send the student to it): the list scrolls
on its own, the current word near its top, rows at least 44 px tall; phone portrait (Sam's screen in person) must fit too."""
import os, sys
from lg import *
LONG = "internationalisation"
S = "My grandmother always tells me wonderful stories about the old fishing village where she grew up"
blocks = {
 "bingo": "\n".join(["castle", "uncomfortable", "responsibility", "photographer", "extraordinary", "temperature", "environment", "neighbourhood", "comfortable", "dangerous", "vegetables", "playground", "basketball", "strawberry", "helicopter", "thunderstorm", "earthquake", "dinosaur", "butterfly", "television", "restaurant", "supermarket", "underground", "fireworks", LONG]),
 "hangman": LONG + " | the act of making something work in many different countries all around the world\nresponsibility | a job or duty that you must do\ncastle",
 "anagrams": LONG + " | the act of making something work in many different countries all around the world\nresponsibility | a job you must do",
 "cards": S + " = " + S + "\n" + LONG + " = " + LONG + "\nshort = long",
 "typeit": S + " (grow) = she grew up in the old fishing village by the sea\nthe past of go = went",
 "build": S + ".\nWhere did your grandmother grow up when she was a little girl? | make a question",
 "listen": S + ".\n" + S + ". = " + " | ".join([S, S + " again", "My " + LONG + " grandmother", LONG]),
 "spot": "My grandmother always tell me wonderful stories about the old fishing village where she grow up. = My grandmother always tells me wonderful stories about the old fishing village where she grew up.\nShe don't like apples. = She doesn't like apples.",
 "match": "\n".join(["%s%d = %s" % (LONG, i, S) for i in range(8)]),
 "odd": "responsibility, temperature, *" + LONG + ", neighbourhood, photographer | " + S + "\napple, banana, *carrot, grape | carrot is a vegetable",
 "phon": "a_e: " + ", ".join(["cake", "name", "gate", "lake", "grape", "snake", "plane", "skate"]) + "\nai: " + ", ".join(["rain", "train", "paint", "snail", "waist", "complaint", "explain", "Spain"]) + "\nay: " + ", ".join(["day", "play", "stay", "tray", "yesterday", "birthday", "holiday", "crayon"]) + "\neigh: eight, weigh, neighbour, sleigh",
 "whack": "Hit the words that are spelled correctly in British English, please!\nHIT: " + ", ".join(["responsibility", "neighbourhood", "colourful", "temperature", "extraordinary", "photographer"]) + "\nMISS: " + ", ".join(["responsability", "neighborhod", "colorfull", "temprature", "extrordinary", "fotographer"]),
 "cross": "\n".join(["%s %d = %s" % (S[:50], i, w) for i, w in enumerate(["responsibility", "temperature", "neighbourhood", "photographer", "extraordinary", "environment", "dangerous", "comfortable", "playground", "basketball", "strawberry", "helicopter"])]),
 "snakes": "Maximilian-Alexander\nTeacher",
 "hilo": "Maximilian-Alexander\nTeacher",
 "wheel": "\n".join([S + "?"] * 3 + ["What is the most " + LONG + " thing you know?"] * 9),
 "slot": "SLOT REELS\nWHO: my extraordinary grandmother | the photographer | a dragon\nVERB: " + LONG + " | climb | borrow\nWHERE: at the underground station | in the kitchen",
 "dice": "\n".join(["responsibility", "temperature", "neighbourhood", "photographer", "extraordinary", "environment", LONG]),
 "quiz": "\n\n".join([S + "?\n" + S + "\n*" + S + " again\n" + LONG + "\n" + LONG + " too"] * 4),
 "taboo": "TABOO CARDS\nTARGET: " + LONG + "\nFORBIDDEN: responsibility, temperature, neighbourhood, photographer, extraordinary, environment",
 "auction": "1. " + S + ". [CORRECT]\n2. " + S.replace("tells", "tell") + ". [WRONG — tells]\n3. My sister is taller than me. [CORRECT]",
 "spelling": LONG + "\nresponsibility\ncolour / color",
 "typhoon": "Maximilian-Alexander\nCharlotte-Elisabeth\nTeacher",
 "battleships": "Maximilian-Alexander\nTeacher",
 "td": "",
}
VIEWS = [("ipad", 1180, 820), ("desktop", 1440, 860), ("phone", 390, 844), ("phonel", 844, 390)]
only = sys.argv[1:]  # e.g. python3 fit.py quiz taboo
games = [{"id":"g_" + t, "type":t, "title":t.title() + " with a very long title for " + LONG, "block":b, "options":({"boardId":"b1"} if t == "snakes" else {"show":"all", "cards":"Maximilian-Alexander", "tk":0} if t == "bingo" else {})} for t, b in blocks.items() if not only or t in only]
pack = {"id":"fit","student":"Maximilian-Alexander","lp":3,"title":"Fit","date":"2026-11-14","updatedAt":"x","games":games}
os.makedirs(os.path.join(HERE, "shots"), exist_ok=True)
def fit_check(view, ok, msg):
    """iPad and desktop must fit (Sam's rule). Phones get as close as half size allows: reported, not failed."""
    if view.startswith("phone"):
        print(("PASS " if ok else "NOTE ") + msg[:160])
    else: check(ok, msg)
def steps(pg, t):
    """A couple of taps into each game, so later screens are checked too."""
    tap = {"hangman":["[data-a=hm-show]"], "anagrams":["[data-a=an-show]"], "cards":["[data-a=fc-flip]"], "quiz":["[data-a=qz-ans]"],
           "taboo":["[data-a=tb-show]"], "wheel":["[data-a=wh-spin]"], "dice":["[data-a=sd-roll]"], "spot":["[data-a=se-tap]"], "odd":["[data-a=od-tap]"],
           "build":["[data-a=bd-put]"], "match":["[data-a=mu-tile]"], "auction":["[data-a=au-mark]"], "hilo":["[data-a=hl-call]"], "bingo":["[data-a=bg-next]"], "snakes":["[data-a=sn-roll]"],
           "typhoon":["[data-a=tp-unlock]", "[data-a=tp-pick]"], "battleships":["[data-a=bs-random]", "[data-a=bs-ready]"], "td":["[data-a=td-go]", "[data-a=td-start]"]}.get(t, [])
    for s in tap:
        if pg.locator(s).count():
            try: pg.locator(s).first.click(timeout=1500)
            except Exception: pass
            pg.wait_for_timeout(2600 if t in ("wheel", "snakes", "dice", "slot") else 350)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    for name, w, h in VIEWS:
        ctx = b.new_context(viewport={"width":w, "height":h}, has_touch=name.startswith("phone"))
        errs = []; pg = teacher(ctx, seed_db([pack]), errs)
        go_lesson(pg, "Fit", "Maximilian"); pg.wait_for_timeout(300)
        for g in games:
            pg.evaluate("UI => 0", None)
            pg.click("[data-a=play][data-g=%s]" % g["id"]); pg.wait_for_timeout(450)
            if pg.evaluate("__T.UI.view") != "play":
                check(False, "%s %s didn't start: %s" % (name, g["type"], pg.evaluate("(document.querySelector('.toast')||{}).textContent"))); continue
            o = overflow(pg); pg.screenshot(path=os.path.join(HERE, "shots", "%s-%s-1.png" % (name, g["type"])))
            fit_check(name, not o, "%s %s start fits %s" % (name, g["type"], o))
            steps(pg, g["type"]); o = overflow(pg); pg.screenshot(path=os.path.join(HERE, "shots", "%s-%s-2.png" % (name, g["type"])))
            fit_check(name, not o, "%s %s after a move fits %s" % (name, g["type"], o))
            pg.evaluate("UI => { __T.UI.finishAsk=false; __T.UI.settingsOpen=false; }")
            if pg.evaluate("__T.UI.view") == "play":
                pg.click("[data-a=finish-ask]"); pg.wait_for_timeout(150); pg.click("[data-a=discard]"); pg.wait_for_timeout(250)
            elif pg.locator("[data-a=backlesson]").count(): pg.click("[data-a=backlesson]"); pg.wait_for_timeout(250)
        check(not errs, "%s no page errors %s" % (name, errs[:3]))
        ctx.close()
    # Class-link bar (19 Nov: "In person · class link only if needed" became a one-word column over the run sheet,
    # a laptop at half width): full width, text and Class link on one line or the button cleanly below, nothing overlapping.
    if not only or "clsbar" in only:
        rs = {"student":"Maximilian-Alexander", "lp":3, "date":"2026-11-14", "start":"17:00", "length":20, "format":"in person",
              "blocks":[{"label":"0 Arrival", "mins":10, "lines":[{"type":"cue", "label":"0A Warm-up chat"}]}, {"label":"1 Game", "mins":10, "lines":[{"type":"cue", "label":"1A Hangman"}]}]}
        cpacks = [dict(pack, id="cls-in", title="Bar in person", runsheet=rs, games=games[:2]),
                  dict(pack, id="cls-on", title="Bar online", runsheet=dict(rs, format="online · Google Meet"), games=games[:2])]
        BAR = """() => { const b = document.getElementById('clsBar'); if (!b) return { err: 'no bar' };
          const R = e => e.getBoundingClientRect(), br = R(b), par = b.parentElement, pc = getComputedStyle(par);
          const inner = par.clientWidth - parseFloat(pc.paddingLeft) - parseFloat(pc.paddingRight);
          const sp = R(b.querySelector(':scope > span')), bt = R(b.querySelector(':scope > button')), nx = b.nextElementSibling ? R(b.nextElementSibling) : null;
          const inside = r => r.left >= br.left - 1 && r.right <= br.right + 1 && r.top >= br.top - 1 && r.bottom <= br.bottom + 1;
          const sameRow = bt.top < sp.bottom && sp.top < bt.bottom, below = bt.top >= sp.bottom - 1;
          const out = [];
          if (br.width < inner - 2) out.push('bar ' + Math.round(br.width) + ' of ' + Math.round(inner) + ' wide');
          if (!inside(sp) || !inside(bt)) out.push('content spills out of the bar');
          if (sameRow ? bt.left < sp.right - 1 : !below) out.push('text and button overlap');
          if (sp.width < Math.min(200, br.width - 40)) out.push('text squeezed to ' + Math.round(sp.width) + 'px');
          if (nx && nx.top < br.bottom - 1) out.push('overlaps what follows');
          return { out, rows: sameRow ? 1 : 2, h: Math.round(br.height) }; }"""
        for w in (320, 390, 480, 560, 640, 720, 820, 1024, 1180, 1440):
            ctx = b.new_context(viewport={"width":w, "height":800}); errs = []; pg = teacher(ctx, seed_db(cpacks), errs)
            for cp in cpacks:
                go_lesson(pg, cp["title"], "Maximilian"); pg.wait_for_selector(".rs-blk"); pg.wait_for_timeout(150)
                for where in ("run sheet", "lesson page"):
                    if where == "lesson page": pg.click("[data-a=nav-games]"); pg.wait_for_selector(".head h2"); pg.wait_for_timeout(150)
                    r = pg.evaluate(BAR)
                    check(not r.get("err") and not r["out"], "class-link bar, %s, %s, %dpx: %s" % (("in person" if cp["id"] == "cls-in" else "online"), where, w, r.get("err") or r["out"] or "fits (%d row%s, %dpx tall)" % (r["rows"], "s" if r["rows"] > 1 else "", r["h"])))
                    if w in (390, 720): pg.screenshot(path=os.path.join(HERE, "shots", "clsbar-%s-%s-%d.png" % (cp["id"], where.split()[0], w)))
                pg.click("header.nav [data-a=student]") if pg.locator("header.nav [data-a=student]").count() else None
            check(not errs, "class-link bar sweep %dpx: no page errors %s" % (w, errs[:2]))
            ctx.close()
    # 22 Dec: the iPad seat. Its waiting screen (a long pair name), the Student iPad link pop-up on home, and the class bar
    # with the "iPad connected / not connected" line (in person and online), each at iPad landscape, phone and desktop.
    if not only or "seat" in only:
        SROOM = "fedcba9876543210fedcba9876543210"
        spk = [dict(pack, id="seat-in", title="Seat in person", student="Maximilian-Alexander & Josephine-Henrietta", liveRoom=SROOM, games=games[:2],
                    runsheet={"student":"Maximilian-Alexander", "lp":3, "date":"2026-11-14", "start":"17:00", "length":10, "format":"in person", "blocks":[{"label":"0 Arrival", "mins":10, "lines":[{"type":"cue", "label":"0A Warm-up chat"}]}]}),
               dict(pack, id="seat-on", title="Seat online", student="Bartholomew-Fitzgerald", games=games[:2])]
        SPILL2 = "() => { const W = innerWidth, out = []; if (document.documentElement.scrollWidth > W + 1) out.push('page wide'); document.querySelectorAll('#app *, .overlay .pop *').forEach(e => { const r = e.getBoundingClientRect(); if (r.width && (r.right > W + 2 || r.left < -2)) out.push((e.className || e.tagName) + ' ' + Math.round(r.left) + '-' + Math.round(r.right)); }); return out.slice(0, 4); }"
        BAR2 = """() => { const b = document.getElementById('clsBar'); if (!b) return ['no bar']; const R = e => e.getBoundingClientRect(), br = R(b), out = [];
          const kids = [...b.children], st = b.querySelector('#seatSt'); if (!st) out.push('no iPad line');
          kids.forEach(k => { const r = R(k); if (r.left < br.left - 1 || r.right > br.right + 1 || r.bottom > br.bottom + 1) out.push('spills: ' + k.className); });
          for (let i = 0; i < kids.length; i++) for (let j = i + 1; j < kids.length; j++) { const a = R(kids[i]), c = R(kids[j]); if (a.left < c.right - 1 && c.left < a.right - 1 && a.top < c.bottom - 1 && c.top < a.bottom - 1) out.push('overlap'); }
          if (st && R(st).height > Math.max(30, parseFloat(getComputedStyle(st).minHeight) || 0) + 2) out.push('iPad line wraps');   /* (22 Dec) a button now: 34 px, 44 on a touchscreen */ return out; }"""
        for name, w, h in VIEWS:
            ctx = b.new_context(viewport={"width":w, "height":h}, has_touch=name.startswith("phone")); errs = []
            pg = teacher(ctx, seed_db(spk), errs); seat = make_seat(pg)
            pg.click("[data-a=seat-open]"); pg.wait_for_selector("#seatUrl"); pg.wait_for_timeout(100)
            o = pg.evaluate(SPILL2); pg.screenshot(path=os.path.join(HERE, "shots", "%s-seat-popup.png" % name))
            fit_check(name, not o, "%s Student iPad link pop-up fits: %s" % (name, o))
            pg.click("[data-a=seat-new]"); pg.wait_for_timeout(100); o = pg.evaluate(SPILL2)
            fit_check(name, not o and pg.locator("[data-a=seat-new-go]").count() == 1, "%s Make a new link's question fits: %s" % (name, o)); pg.click("[data-a=seat-new-no]"); pg.click("[data-a=seat-close]")
            for cp in spk:
                go_lesson(pg, cp["title"], cp["student"].split()[0][:10]); pg.wait_for_timeout(300)
                if pg.evaluate("__T.UI.view") == "sheet": pg.click("[data-a=nav-games]"); pg.wait_for_timeout(200)
                o = pg.evaluate(BAR2); pg.screenshot(path=os.path.join(HERE, "shots", "%s-seat-bar-%s.png" % (name, cp["id"])))
                fit_check(name, not o, "%s class bar with the iPad line (%s) fits: %s" % (name, cp["id"], o))
                pg.click("[data-a=home]"); pg.wait_for_timeout(150)
            go_lesson(pg, "Seat in person", "Maximilian"); pg.wait_for_timeout(300)
            sp = seat_device(ctx, seat, errs); sp.wait_for_function("document.body.innerText.includes('Waiting for your teacher')", timeout=6000); sp.wait_for_timeout(300)
            o = overflow(sp); sp.screenshot(path=os.path.join(HERE, "shots", "%s-seat-wait.png" % name))
            fit_check(name, not o and "Hi Maximilian-Alexander & Josephine" in sp.inner_text("body"), "%s seat waiting screen (long pair name, cut at 40 like the class link) fits: %s" % (name, o))
            pg.wait_for_timeout(500); o = pg.evaluate(BAR2)
            fit_check(name, not o and "iPad connected" in pg.inner_text("#seatSt"), "%s class bar with ● iPad connected fits: %s" % (name, o))
            check(not errs, "%s seat fit: no page errors %s" % (name, errs[:2]))
            ctx.close()
    # 27 Nov: the guest stripe (home, run sheet, a game screen; Reset demo's inline question) and Sam's Guests list (long
    # emails, the inline Remove). Seen through Preview as guest, which draws exactly what a guest gets.  python3 fit.py guest
    if not only or "guest" in only:
        SPILL = "() => { const W = innerWidth, out = []; if (document.documentElement.scrollWidth > W + 1) out.push('page wide'); document.querySelectorAll('#app *').forEach(e => { const r = e.getBoundingClientRect(); if (r.width && (r.right > W + 2 || r.left < -2) && !e.closest('.overlay')) out.push((e.className || e.tagName) + ' ' + Math.round(r.left) + '-' + Math.round(r.right)); }); return out.slice(0, 4); }"
        EMAILS = ["friend@example.com", "a.very.long.name.for.a.guest.account@some-long-school-domain.example.org", "x@y.io"]
        for name, w, h in VIEWS:
            ctx = b.new_context(viewport={"width":w, "height":h}, has_touch=name.startswith("phone")); errs = []
            pg = teacher(ctx, seed_db([pack]), errs)
            pg.route("**/functions/v1/guest-account", lambda r: r.fulfill(body='{"ok":true,"created":true}', content_type="application/json"))
            pg.wait_for_selector("#stuSec", timeout=8000); pg.click("[data-a=tst-open-page]"); pg.wait_for_selector("[data-a=tst-sc-reset]", timeout=4000)
            pg.click("[data-a=tst-sc-reset]"); pg.click("[data-a=tst-sc-go]")
            pg.wait_for_function("Object.keys(__MOCK.db.packs).filter(k => k.startsWith('~sc-')).length === 16", timeout=8000)
            for e in EMAILS:
                pg.fill("#gstEmail", e); pg.click("[data-a=tst-g-add]"); pg.wait_for_function("e => (__MOCK.guests || []).includes(e)", arg=e, timeout=3000); pg.wait_for_timeout(150)
            o = pg.evaluate(SPILL); pg.locator(".sc-sec").screenshot(path=os.path.join(HERE, "shots", "%s-guests.png" % name))
            check(not o and pg.locator(".gl-row").count() == 3, "%s Guests list (3, one very long email) fits: %s" % (name, o))
            pg.click(".gl-row:nth-child(2) [data-a=tst-g-ask]"); pg.wait_for_timeout(120)
            o = pg.evaluate(SPILL); check(not o, "%s Guests list's inline Remove fits: %s" % (name, o)); pg.click("[data-a=tst-g-no]"); pg.wait_for_timeout(100)
            pg.click("[data-a=tst-preview]"); pg.wait_for_selector(".gst-stripe", timeout=3000); pg.wait_for_timeout(200)
            sh = pg.evaluate("document.querySelector('.gst-stripe').getBoundingClientRect().height")
            o = pg.evaluate(SPILL); pg.screenshot(path=os.path.join(HERE, "shots", "%s-guest-home.png" % name))
            check(not o and sh <= (60 if name == "phone" else 34), "%s guest stripe on home fits, %dpx tall: %s" % (name, sh, o))
            pg.click("[data-a=gst-reset]"); pg.wait_for_timeout(120); o = pg.evaluate(SPILL)
            check(not o and pg.locator(".gst-ask").count() == 1, "%s Reset demo's inline question fits: %s" % (name, o)); pg.click("[data-a=gst-reset-no]"); pg.wait_for_timeout(100)
            pg.click("text=Leo · LP23"); pg.wait_for_selector(".rs-blk", timeout=4000); pg.wait_for_timeout(150)
            o = pg.evaluate(SPILL); pg.screenshot(path=os.path.join(HERE, "shots", "%s-guest-sheet.png" % name))
            check(not o and pg.locator(".gst-stripe").count() == 1, "%s guest stripe on the run sheet fits: %s" % (name, o))
            pg.click("[data-a=nav-games]"); pg.wait_for_timeout(250); pg.click("[data-a=play][data-g=g2]"); pg.wait_for_timeout(450)
            o = overflow(pg); pg.screenshot(path=os.path.join(HERE, "shots", "%s-guest-play.png" % name))
            fit_check(name, pg.locator(".gst-stripe").count() == 1 and not o, "%s a game screen with the guest stripe fits %s" % (name, o))
            check(not errs, "%s guest fit: no page errors %s" % (name, errs[:2]))
            ctx.close()
# Watching (5 Dec): the teacher's screen while the student plays on their own device (class link).
    if not only or "watch" in only:
        wroom = "0123456789abcdef0123456789abcdef"
        wg = [{"id":"w_sp", "type":"spelling", "title":"Spelling with a very long title for " + LONG, "block":LONG + "\nresponsibility\ncolour / color\nneighbourhood\n" + "\n".join(["castle", "uncomfortable", "photographer", "extraordinary", "temperature", "environment", "comfortable", "dangerous", "vegetables", "playground", "basketball", "strawberry", "helicopter", "thunderstorm", "earthquake", "dinosaur"]), "options":{"feedback":"end"}},
              {"id":"w_td", "type":"td", "title":"Tower Defence with a very long title for " + LONG, "block":"", "options":{"pick":False, "auto":False}}]
        wpack = {"id":"wfit", "student":"Maximilian-Alexander", "lp":3, "title":"WFit", "date":"2026-11-14", "updatedAt":"x", "games":wg, "liveRoom":wroom}
        for name, w, h in VIEWS:
            ctx = b.new_context(viewport={"width":w, "height":h}, has_touch=name.startswith("phone")); errs = []
            pg = teacher(ctx, seed_db([wpack]), errs); go_lesson(pg, "WFit", "Maximilian"); pg.wait_for_timeout(300)
            pg.evaluate("() => { const b = document.querySelector('#clsBar [data-a=clink]'); b.click(); }"); pg.wait_for_selector("#slinkUrl"); url = pg.input_value("#slinkUrl"); pg.click("[data-a=clink-close]")
            sp = student(ctx, url, errs); sp.wait_for_timeout(900)
            pg.click("[data-a=play][data-g=w_sp]"); sp.wait_for_selector("#spIn", timeout=6000)
            for word in ("internationalisatoin", "responsibilty"):
                sp.fill("#spIn", word); sp.click("[data-a=sp-submit]"); sp.wait_for_timeout(1050)
            sp.fill("#spIn", "colourful and a very long thing typed by mistake"); sp.dispatch_event("#spIn", "input"); pg.wait_for_timeout(900)
            o = overflow(pg); pg.screenshot(path=os.path.join(HERE, "shots", "%s-watch-spelling.png" % name))
            done2 = pg.locator(".sp-watch .sprow.ok, .sp-watch .sprow.no").count(); nrow = pg.locator(".sp-watch .sprow").count()
            geo = pg.evaluate("""() => { const L = document.getElementById('spAll'), c = L.querySelector('.cur'), a = L.getBoundingClientRect(), r = c.getBoundingClientRect();
                const hs = Array.from(L.querySelectorAll('.sprow')).map(x => x.getBoundingClientRect().height);
                return { vis: r.top >= a.top - 1 && r.bottom <= a.bottom + 1 && a.bottom <= innerHeight + 1, top: Math.round(r.top - a.top), minh: Math.min(...hs), scrolls: L.scrollHeight > L.clientHeight, lh: Math.round(a.height) }; }""")
            ok = done2 == 2 and nrow == 20 and not o and geo["vis"] and geo["top"] < 160 and geo["minh"] >= 44 and geo["lh"] >= 200
            (check if name != "phonel" else lambda c, m: fit_check(name, c, m))(ok, "%s watching a 20-word Spelling Test (word, typing, the numbered list, current word in view near the top) fits %s %s" % (name, o, geo))
            if name == "phone":   # Sam taps a word one-handed: the confirm is in view
                pg.locator(".sp-watch .sprow").nth(0).click(); pg.wait_for_timeout(250)
                cf = pg.evaluate("() => { const e = document.querySelector('.spgo [data-a=sp-go-ok]'); if (!e) return null; const r = e.getBoundingClientRect(); return [r.top >= 0 && r.bottom <= innerHeight, Math.round(r.height)]; }")
                check(cf and cf[0] and cf[1] >= 44, "phone: tap word 1 → “Go to word 1?” with a Go button in view, 44 px+ %s" % cf)
                pg.screenshot(path=os.path.join(HERE, "shots", "phone-watch-spelling-goto.png")); pg.click("[data-a=sp-go-no]")
            pg.click("[data-a=finish-ask]"); pg.click("[data-a=discard]"); pg.wait_for_timeout(400)
            pg.click("[data-a=play][data-g=w_td]"); sp.wait_for_selector("#tdCv", timeout=6000); sp.wait_for_timeout(300)
            sp.evaluate("() => { const r = __T.UI.run; r.st.coins = 900; r.st.cleared = 9; r.st.towers = r.st.towers.map((x, i) => i % 3 ? null : { k:'basic', lv:1 + i % 3, spent:20 }); __T.UI.run.st = r.st; }")
            sp.click("[data-a=td-start]"); pg.wait_for_timeout(4500)
            o = overflow(pg); pg.screenshot(path=os.path.join(HERE, "shots", "%s-watch-td.png" % name))
            fit_check(name, pg.locator("#tdWatch").count() == 1 and not o, "%s watching Tower Defence (map, status, controls) fits %s" % (name, o))
            check(not errs, "%s watch fit: no page errors %s" % (name, errs[:2]))
            ctx.close()
    # Time cues (23 Dec): each cue, and both at once, with the longest flex line a real plan has had (about 170 characters).
    # The strip is whole on screen, clear of the header; the page is no taller or wider; the dot sits on the clock, on no button.
    if not only or "cues" in only:
        import datetime
        FX = "17:55 not yet in 1B → skip 1A word checks, then 1C after the rounds · rounds after 18:15 → Culture corner whole to LP88, Tower Defence stays, " + LONG
        cp = dict(pack, id="cfit", title="CFit", date="2026-12-21", plan={"docId":"1CueFitPlanDocument_00001"}, games=[{"id":"c_sp", "type":"spelling", "title":"Spelling with a very long title for " + LONG, "block":blocks["spelling"], "options":{}}, {"id":"c_bi", "type":"bingo", "title":"Bingo", "block":blocks["bingo"], "options":{"show":"all", "cards":"Maximilian-Alexander", "tk":0}}],
                  runsheet={"student":"Maximilian-Alexander", "lp":3, "start":"17:00", "length":60, "format":"in person", "flex":FX, "blocks":[{"label":"0 Arrival", "mins":10, "lines":[{"type":"cue", "label":"0A Hello"}]}, {"label":"1 SPINE The Circle Case", "mins":40, "lines":[{"type":"cue", "label":"1A Step %d" % i} for i in range(12)]}, {"label":"2 Close", "mins":10, "lines":[{"type":"box", "text":"homework set"}]}]})
        GEO = "() => ({ d:[document.documentElement.scrollHeight, document.documentElement.scrollWidth], cues:[...document.querySelectorAll('#cues .cue')].map(e => { const r = e.getBoundingClientRect(), h = document.querySelector('header.bar').getBoundingClientRect(); return r.left >= 0 && r.right <= innerWidth && r.top > h.bottom && r.bottom <= innerHeight && r.height >= 44 && e.scrollWidth <= e.clientWidth + 1; }), h: ((document.getElementById('cues') || {}).offsetHeight || 0) / innerHeight })"
        DOT = "() => { const d = document.getElementById('cueDot'); if (!d) return null; const r = d.getBoundingClientRect(), i = d.firstElementChild.getBoundingClientRect(); return { inside: i.left >= 0 && i.top >= 0 && i.right <= innerWidth, small: i.width <= 14, over: [...document.querySelectorAll('header.bar button:not(#cueDot)')].filter(b => { const q = b.getBoundingClientRect(); return q.width && q.left < r.right - 1 && q.right > r.left + 1 && q.top < r.bottom && q.bottom > r.top; }).length, text: d.textContent }; }"
        BTN = "() => [...document.querySelectorAll('#app button:not(#cueDot)')].map(e => { const r = e.getBoundingClientRect(); return [r.x, r.y, r.width, r.height].join(); }).join('|')"
        for name, w, h in VIEWS:
            ctx = b.new_context(viewport={"width":w, "height":h}, has_touch=name.startswith("phone")); errs = []
            def at(hh, mm): ctx.clock.set_fixed_time(datetime.datetime(2026, 12, 21, hh, mm)); pg.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_timeout(120)
            ctx.clock.set_fixed_time(datetime.datetime(2026, 12, 21, 17, 5)); pg = teacher(ctx, seed_db([cp]), errs); go_lesson(pg, "CFit", "Maximilian"); pg.wait_for_timeout(300)
            for v, sel in [("rs-open", "main.rs"), ("pl-open", "main.pl")]:
                at(17, 5); pg.click("header.bar [data-a=%s]" % v); pg.wait_for_selector(sel); pg.wait_for_timeout(250); g0 = pg.evaluate(GEO); b0 = pg.evaluate(BTN)
                for cue, hh, mm, n in [("spine", 17, 20, 1), ("amber+spine", 17, 48, 2), ("red+spine", 17, 50, 2)]:
                    at(hh, mm); g = pg.evaluate(GEO); pg.screenshot(path=os.path.join(HERE, "shots", "%s-cues-%s-%s.png" % (name, sel[-2:], cue)))
                    check(g["cues"] == [True] * n and g["d"] == g0["d"] and pg.evaluate(BTN) == b0 and g["h"] < .5, "%s %s %s: whole on screen, nothing moved %s" % (name, sel, cue, g))
            for gid in ("c_sp", "c_bi"):
                at(17, 5); pg.click("header.bar [data-a=nav-games]"); pg.click("[data-a=play][data-g=%s]" % gid); pg.wait_for_timeout(500); b0 = pg.evaluate(BTN); o0 = overflow(pg)
                for cue, hh, mm in [("spine", 17, 20), ("soon", 17, 48), ("now", 17, 50)]:
                    at(hh, mm); d = pg.evaluate(DOT); pg.screenshot(path=os.path.join(HERE, "shots", "%s-cues-%s-%s.png" % (name, gid, cue)))
                    check(d == {"inside":True, "small":True, "over":0, "text":""} and pg.locator(".cue-dot." + cue).count() == 1 and pg.evaluate(BTN) == b0 and overflow(pg) == o0, "%s %s %s dot: small, on no button, nothing moved %s" % (name, gid, cue, d))
                pg.click("header.bar [data-a=lesson]"); pg.wait_for_timeout(200)
                if not pg.locator("header.bar [data-a=nav-games]").count(): pg.click("[data-a=home]")
            check(not errs, "%s cues: no page errors %s" % (name, errs[:2])); ctx.close()
    # The end check's not done · carried (27 Dec), and the Main judge line's met · part · not · carried, alone and in a pair:
    # side by side on one row, thumb-sized, apart, on screen; no button moves when one is tapped.
    if not only or "carried" in only:
        def kp(i, g): return dict(pack, id=i, title="KFit " + i, games=[], runsheet=dict({"student":"Maximilian", "lp":3, "start":"17:00", "length":10, "format":"in person", "blocks":[{"label":"2 Close", "mins":10, "lines":[{"type":"score", "label":"End check WS269 p.2", "tag":"Main · 3+ with item 1 or 3", "n":4}, {"type":"score", "label":"8 End check BOX D (cut BOX B first)", "tag":"Main · 7+, both sentences right", "n":10}, {"type":"judge", "tag":"Main · 3/3 described, no banned word"}, {"type":"box", "text":"homework set"}]}]}, **({"group":["C", "L"]} if g else {})))
        KG = "() => [...document.querySelectorAll('[data-a=rs-car]')].map(c => { const q = c.getBoundingClientRect(), l = c.closest('.rs-ln'), n = l.querySelector('[data-a=rs-nd]'), r = n && n.getBoundingClientRect(); return q.left >= 0 && q.right <= innerWidth && q.height >= 40 && q.height < 48 && q.width >= 44 && (!r || (Math.abs(q.top - r.top) < 1 && r.height < 48 && q.left - r.right >= 8)); })"
        KB = "() => [...document.querySelectorAll('main.rs button')].map(e => { const r = e.getBoundingClientRect(); return [r.x, r.y + scrollY, r.width, r.height].map(Math.round).join(); }).join('|')"
        for name, w, h in VIEWS:
            for i, g in (("one", False), ("pair", True)):
                ctx = b.new_context(viewport={"width":w, "height":h}, has_touch=name.startswith("phone")); errs = []; pg = teacher(ctx, seed_db([kp(i, g)]), errs); go_lesson(pg, "KFit " + i, "Maximilian"); pg.wait_for_selector("main.rs"); pg.wait_for_timeout(250)
                b0 = pg.evaluate(KB); g0 = pg.evaluate(KG); same = True
                for n in range(3): pg.locator("[data-a=rs-car]").nth(n).click(); same = same and pg.evaluate(KB) == b0
                pg.locator("[data-a=rs-car]").first.scroll_into_view_if_needed(); pg.screenshot(path=os.path.join(HERE, "shots", "%s-carried-%s.png" % (name, i)))
                for n in range(2): pg.locator("[data-a=rs-nd]").nth(n).click(); same = same and pg.evaluate(KB) == b0
                wide = pg.evaluate("document.documentElement.scrollWidth > innerWidth")
                check(g0 == [True] * 3 and same and not wide and not errs, "%s carried (%s): side by side, nothing moves or spills %s %s" % (name, i, [g0, same, wide], errs[:1])); ctx.close()
    # "Show it" slides (30 Dec): each layout at the brief's limits and a little over them, every tap, on the student's screen
    # (its class link) at every size, with Sam's phone as the remote; then full screen on Sam's own device.
    if not only or "slides" in only:
        def ln(n, w="We love our stadium because Dad and Coach Lin help all of us there every single week of the year"): return w[:n].rsplit(" ", 1)[0] + "."
        ED = {"watch":{"right":ln(50), "wrong":ln(52)}, "real":ln(60), "test":ln(82)}; PIC = "https://pics.example.org/ok.jpg"; DEAD = "https://pics.example.org/dead.jpg"
        def deck(over):
            c = 62 if over else 50; k = 1 if over else 0
            return [{"id":"s1", "layout":"grammar", "title":"One of us or all of us" + (" at the stadium?" if over else "?"), "say":[ln(80)] * (4 + 4 * k), "examples":[ln(c)] * (3 + k), "moves":[ln(c)] * (3 + k), "right":ln(c), "wrong":ln(c), "zh":{"zh":"教練幫我們，我們的爸爸也幫我們。" * (1 + k), "en":ln(c)}, "edge":ED},
              {"id":"s2", "layout":"skill", "title":"Give a good reason", "say":[ln(60)], "why":ln(80 + 20 * k), "turn":[ln(60 + 15 * k)] * (4 + k), "tip":ln(80 + 20 * k), "edge":ED},
              {"id":"s3", "layout":"word", "title":"A new word", "say":[ln(60)], "word":LONG if over else "responsibility", "stress":"internationali**SA**tion" if over else "responsi**BIL**ity", "img":{"url":PIC, "search":"x"}, "sentence":ln(c)},
              {"id":"s4", "layout":"word", "title":"No picture", "word":LONG if over else "responsibility", "img":{"url":DEAD, "search":"x"}, "sentence":ln(c), "edge":ED},
              {"id":"s5", "layout":"sound", "title":"Two letters, one sound", "letters":"ough" if over else "igh", "words":["night", "bright", "light", "high", "tonight", "frightening"] + ["neighbourhood"] * (2 * k)},
              {"id":"s6", "layout":"topic", "title":"Bangkok's water roads", "img":{"url":PIC, "search":"x"}, "ask":ln(60 + 20 * k), "story":[ln(60 + 15 * k)] * (6 + k), "edge":ED},
              {"id":"s7", "layout":"topic", "title":"A clip", "clip":{"url":"https://youtu.be/jNQXAC9IVRw", "start":1, "end":9}, "ask":ln(60 + 20 * k), "story":[ln(60)] * 4},
              {"id":"s8", "layout":"edge", "title":"Before you go", "page":"SB P.25", "edge":ED}]
        # what spills: a box past the slide's edges, words wider than their box, a cut word; and the smallest and largest text on it
        SLX = """() => { const el = document.querySelector('.sw'), B = el.getBoundingClientRect(), inn = el.firstElementChild, out = [], fs = [];
          inn.querySelectorAll('*').forEach(k => { const q = k.getBoundingClientRect(); if (!q.width) return; if (q.top < B.top - 1 || q.bottom > B.bottom + 1 || q.left < B.left - 1 || q.right > B.right + 1) out.push(k.className || k.tagName);
            if (!/IMG|IFRAME/.test(k.tagName) && k.clientWidth && k.scrollWidth > k.clientWidth + 1) out.push('wide ' + (k.className || k.tagName));
            if ([...k.childNodes].some(n => n.nodeType === 3 && n.data.trim()) && getComputedStyle(k).visibility !== 'hidden') fs.push(parseFloat(getComputedStyle(k).fontSize)); });
          const d = document.documentElement; return { out: out.slice(0, 4), scroll: d.scrollHeight > innerHeight + 1 || d.scrollWidth > innerWidth + 1 || el.scrollHeight > el.clientHeight + 1, min: Math.round(Math.min(...fs) * 10) / 10, brk: el.classList.contains('brk') }; }"""
        def spics(pg): pg.route("https://pics.example.org/**", lambda r: r.fulfill(body=JPG, content_type="image/jpeg") if "/ok" in r.request.url else r.fulfill(status=404, body="")); pg.route("https://www.youtube-nocookie.com/**", lambda r: r.fulfill(body="", content_type="text/html")); return pg
        for over in (False, True):
            pk = dict(pack, title="SFit", games=[], slides=deck(over), liveRoom="d" * 32, runsheet={"student":"Maximilian", "lp":3, "start":"17:00", "length":10, "blocks":[{"label":"1 A", "mins":10, "lines":[{"type":"cue", "label":"1A x", "slide":"s1"}]}]}); what = "a little over" if over else "at the limits"
            ctx = b.new_context(viewport={"width":390, "height":844}); errs = []; t = spics(teacher(ctx, seed_db([pk]), errs)); go_lesson(t, "SFit", "Maximilian"); t.wait_for_timeout(300)
            if not t.locator("#slSec").count(): t.click("[data-a=nav-games]"); t.wait_for_timeout(200)
            t.click("#clsBar [data-a=clink]"); t.wait_for_selector("#slinkUrl"); u = t.input_value("#slinkUrl"); t.click("[data-a=clink-close]"); s = spics(student(ctx, u, errs)); s.wait_for_timeout(900)
            t.evaluate("() => { document.getElementById('slAll').open = true; }"); t.wait_for_timeout(60)   # the slides are folded away at first
            for sl in pk["slides"]:
                t.click("#slSec [data-id=%s]" % sl["id"]); t.wait_for_timeout(500); n = 0; bad = []; mins = {}; rem = []; big1 = {}
                while True:
                    try: s.wait_for_function("([i, n]) => __T.UI.view === 'show' && __T.UI.sl.s.id === i && __T.UI.sl.step === n", arg=[sl["id"], n], timeout=5000)
                    except Exception: bad.append("didn't follow %d" % n); break
                    left = t.inner_text("#slLeft")
                    for name, w, h in VIEWS + [("portrait", 820, 1180)]:
                        s.set_viewport_size({"width":w, "height":h}); s.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(r))))"); x = s.evaluate(SLX)
                        if x["out"] or x["scroll"] or x["brk"]: bad.append((name, n, x))
                        if sl["layout"] == "skill" or sl["layout"] == "topic" and s.locator(".sw-story").count():   # one line per tap: the same text size from the first line to the last
                            if not s.locator(".sw-tips").count(): big1.setdefault(name, set()).add(s.evaluate("getComputedStyle(document.querySelector('.sw')).fontSize"))
                        mins[name] = min(mins.get(name, 99), x["min"])
                        if " left" not in left: s.screenshot(path=os.path.join(HERE, "shots", "%s-slide-%s-%s%s.png" % (name, sl["id"], sl["layout"], "-over" if over else "")))
                    r = t.evaluate("() => { const b = document.querySelector('[data-a=sw-next]').getBoundingClientRect(), d = document.documentElement; return [d.scrollWidth <= innerWidth, b.bottom <= innerHeight + 1 && b.height >= 44]; }")
                    if r != [True, True]: rem.append((n, r))
                    if " left" not in left: break
                    t.click("[data-a=sw-next]"); n += 1; t.wait_for_timeout(120)
                big = mins.get("ipad", 0) >= (14 if over else 18)
                check(not bad and big, "slide %s, %s, %d taps: whole on every screen, no scrolling, no cut word; smallest text %s %s" % (sl["layout"], what, n, mins, bad[:2]))
                if big1: check(all(len(v) == 1 for v in big1.values()), "…and the text keeps its size from the first line to the last %s" % big1)
                check(not rem, "…and on Sam's phone Next is always on screen, thumb-sized %s" % rem[:2])
                t.click("[data-a=sw-close]"); t.wait_for_timeout(200)
            s.close(); t.wait_for_timeout(300)
            for name, w, h in VIEWS:
                t.set_viewport_size({"width":w, "height":h}); t.evaluate("() => { __T.LIVE.peers = 0; }"); bad = []
                for sl in pk["slides"]:
                    t.evaluate("scrollTo(0, 0)"); t.click("#slSec [data-id=%s]" % sl["id"]); t.wait_for_timeout(350)
                    if not t.locator("#slStage").count(): bad.append((sl["id"], "not full screen")); t.keyboard.press("Escape"); continue
                    x = t.evaluate(SLX); xb = t.evaluate("() => { const q = document.querySelector('[data-a=sw-close]').getBoundingClientRect(); return innerWidth - q.right < 24 && q.top < 24 && q.width >= 44 && q.height >= 44; }")
                    # the one button beside a slide: inside the screen, off the slide's own content and off ⋯
                    t.evaluate("() => { __T.LIVE.peers = 1; __T.LIVE.cls = true; __T.LIVE.peerName = 'Maximilian-Alexander'; dispatchEvent(new Event('resize')); __T.LIVE.psync0 = 1; }"); t.click("[data-a=sw-peek]"); t.click("[data-a=sw-peek]"); t.wait_for_timeout(60)
                    chip = t.evaluate("() => { const c = document.querySelector('.sw-chip'); if (!c) return false; const q = c.getBoundingClientRect(), e = document.querySelector('.sw-eye').getBoundingClientRect(), k = Math.max(...[...document.querySelectorAll('.sw-in *')].map(x => x.getBoundingClientRect().bottom)); return q.left >= 0 && q.right <= e.left - 7 && q.bottom <= innerHeight && q.height >= 44 && k <= q.top + 1; }")
                    if not chip: bad.append((sl["id"], "chip"))
                    t.evaluate("() => { __T.LIVE.peers = 0; }"); t.click("[data-a=sw-peek]"); t.wait_for_timeout(60); pk2 = t.evaluate("() => { const q = document.querySelector('.sw-peek').getBoundingClientRect(); return q.left >= 0 && q.right <= innerWidth + 1 && q.top >= 0 && q.bottom <= innerHeight + 1; }")
                    if x["out"] or x["scroll"] or x["brk"] or not xb or not pk2: bad.append((sl["id"], x, xb, pk2))
                    if sl["id"] in ("s1", "s3"): t.screenshot(path=os.path.join(HERE, "shots", "%s-slide-peek-%s%s.png" % (name, sl["id"], "-over" if over else "")))
                    t.keyboard.press("Escape"); t.keyboard.press("Escape"); t.wait_for_timeout(120)
                # the slide kept up behind the run sheet, plan and lesson page: the bar
                t.click("#slSec [data-id=s1]"); t.click("[data-a=sw-peek]"); t.click(".sw-peek [data-v=sheet]") if t.locator(".sw-peek [data-v=sheet]").count() else t.evaluate("() => { document.querySelector('[data-a=sw-close]'); }")
                if t.locator("#slBar").count():
                    hb = t.evaluate("() => { const r = document.getElementById('slBar').getBoundingClientRect(), bs = [...document.querySelectorAll('#slBar .btn')].map(x => x.getBoundingClientRect()); return [Math.round(r.bottom) === innerHeight, document.documentElement.scrollWidth <= innerWidth, bs.every(q => q.height >= 44 && q.right <= innerWidth && q.left >= 0), r.height < 90]; }"); check(hb == [True] * 4, "%s: the bar of a slide still up: on screen, thumb-sized %s" % (name, hb)); t.screenshot(path=os.path.join(HERE, "shots", "%s-slide-bar%s.png" % (name, "-over" if over else ""))); t.click("#slBar [data-a=sw-close]"); t.click("[data-a=nav-games]")
                else: check(False, "%s: no bar" % name); t.keyboard.press("Escape"); t.keyboard.press("Escape")
                t.wait_for_timeout(150)
                check(not bad, "%s, on Sam's own screen (%s): whole, ✕ top right, his lines fit when peeked %s" % (name, what, bad[:2]))
            check(not errs, "slides: no page errors %s" % errs[:2]); ctx.close()
done()
