"""22 Dec (b): the iPad seat in class.
  - Spelling Test with a Student iPad link made but the iPad not open: "iPad not connected yet — …" over the one-screen
    test (input box still there) with an iPad link button that opens the pop-up over the game; the iPad opens → the
    watching view by itself, no notice. No notice without a seat link, nor on the iPad's own screen
  - the class bar's ● / ○ iPad pill is a button: it opens the Student iPad link pop-up on a lesson page, a run sheet and
    in a game (the pop-up is drawn on any teacher screen, not only home)
  - QR codes: in the Student iPad link and Class link pop-ups, black squares on a white box (also with a dark Look),
    the three finder squares where they belong; a link too long for the code → no code, the link and Copy as before
  - fit: both pop-ups at phone 390×844, iPad 1180×820, desktop; the token stays out of localStorage, backups, the log
seat.py keeps the seat itself; sandbox.py / hostile.py the seat's other checks."""
import os, re
import lg
lg.APP = lg.APP.replace("window.__T={", "window.__T={get RUN(){return UI.run},backupData:backupData,llogText:llogText,qrSvg:qrSvg,", 1)
from lg import *
TODAY = __import__("datetime").date.today().isoformat()
RH = "f" * 32
hannah = {"id":"hannah-lp6", "student":"Hannah", "lp":6, "title":"Hannah · LP6", "date":TODAY, "updatedAt":"x", "liveRoom":RH, "look":"chalk",
  "games":[{"id":"sp1", "type":"spelling", "title":"Spelling", "block":"castle\nbridge\nlibrary", "options":{"feedback":"end"}}],
  "runsheet":{"start":"16:00", "length":30, "format":"in person", "blocks":[{"mins":30, "label":"1 Spelling", "lines":[{"game":"sp1", "type":"app", "label":"Spell"}]}]}}
db = seed_db([hannah])
PHONE, IPAD, DESK = {"width":390, "height":844}, {"width":1180, "height":820}, {"width":1440, "height":900}
def ev(pg, js, arg=None): return pg.evaluate(js, arg)
def wait_room(pg, r, ms=6000):
    try: pg.wait_for_function("r => __T.LIVE.room === r && __T.LIVE.chan", arg=r, timeout=ms); return True
    except Exception: return False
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
def qr_cells(pg, sel):
    """The dark squares of the QR code in the open pop-up, from its one path ("M x y h1v1h-1z" each), and its size."""
    d = ev(pg, "s => { const p = document.querySelector(s + ' svg.qr path'); return p ? p.getAttribute('d') : ''; }", sel)
    vb = ev(pg, "s => { const v = document.querySelector(s + ' svg.qr'); return v ? v.getAttribute('viewBox') : ''; }", sel)
    cells = set((int(x) - 4, int(y) - 4) for x, y in re.findall(r"M(\d+) (\d+)h1v1h-1z", d))
    return cells, (int(vb.split()[2]) - 8 if vb else 0)
def finders_ok(cells, n):
    """The three 7×7 finder squares (dark ring, light ring, dark 3×3 middle) and the light separator round each."""
    if n < 21 or (n - 17) % 4: return False
    for ox, oy in [(0, 0), (n - 7, 0), (0, n - 7)]:
        for dy in range(-1, 8):
            for dx in range(-1, 8):
                x, y = ox + dx, oy + dy
                if not (0 <= x < n and 0 <= y < n): continue
                dd = max(abs(dx - 3), abs(dy - 3))
                if ((x, y) in cells) != (dd in (0, 1, 3)): return False
    return all(((i, 6) in cells) == (i % 2 == 0) for i in range(8, n - 8))   # the timing line between them
def qr_look(pg, sel):
    return ev(pg, """s => { const v = document.querySelector(s + ' svg.qr'); if (!v) return null; const r = v.getBoundingClientRect();
      return { w: Math.round(r.width), h: Math.round(r.height), rect: v.querySelector('rect').getAttribute('fill'), path: v.querySelector('path').getAttribute('fill'),
               bg: getComputedStyle(v).backgroundColor, imgs: document.querySelectorAll(s + ' img').length }; }""", sel)
def pop_fits(pg):
    return ev(pg, "() => { const W = innerWidth, out = []; document.querySelectorAll('.overlay .pop, .overlay .pop *').forEach(e => { const r = e.getBoundingClientRect(); if (r.width && (r.right > W + 2 || r.left < -2)) out.push(e.tagName + ' ' + Math.round(r.left) + '-' + Math.round(r.right)); }); if (document.documentElement.scrollWidth > W + 1) out.push('page wide'); return out.slice(0, 5); }")

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = b.new_context(viewport=IPAD); errs = []
    # ---- no seat link yet: no notice
    t = teacher(ctx, db, errs); t.wait_for_selector("#stuSec", timeout=8000)
    t.set_viewport_size(PHONE)
    to_lesson(t, "Hannah · LP6"); t.click("[data-a=play][data-g=sp1]"); t.wait_for_selector("#spIn", timeout=5000)
    check(t.locator(".seatwait").count() == 0 and "iPad" not in t.inner_text("#app"), "no Student iPad link made: Spelling Test as before, no iPad notice")
    discard(t)
    check(t.locator("#seatSt").count() == 0, "no seat: no iPad pill in the class bar")
    url = make_seat(t); tok = url.split("#i=")[-1]
    # ---- the pill is a button: lesson page, run sheet
    to_lesson(t, "Hannah · LP6")
    pill = t.locator("#clsBar button#seatSt[data-a=seat-open]")
    check(pill.count() == 1 and "iPad not connected" in pill.inner_text(), "lesson page: the ○ iPad not connected pill is a button (%s)" % (pill.inner_text() if pill.count() else ""))
    hh = ev(t, "document.getElementById('seatSt').getBoundingClientRect().height")
    check(hh >= 30, "…a pill-sized button (%.0f px tall; 44 on a touchscreen)" % hh)
    pill.click(); t.wait_for_selector("#seatPop #seatUrl", timeout=4000)
    check(ev(t, "__T.UI.view") == "pack" and t.input_value("#seatUrl") == url, "lesson page: tapping it opens the Student iPad link pop-up there")
    t.click("[data-a=seat-close]"); t.wait_for_timeout(200)
    check(t.locator("#seatPop").count() == 0, "Close closes it")
    t.click("[data-a=rs-open]"); t.wait_for_timeout(400)
    check(ev(t, "__T.UI.view") == "sheet" and t.locator("#seatSt").count() == 1, "run sheet: the pill is there too")
    t.click("#seatSt"); t.wait_for_selector("#seatPop #seatUrl", timeout=4000)
    check(ev(t, "__T.UI.view") == "sheet", "run sheet: tapping it opens the pop-up on the run sheet")
    t.click("[data-a=seat-close]"); t.wait_for_timeout(200)
    if t.locator("[data-a=nav-games]").count(): t.click("[data-a=nav-games]"); t.wait_for_timeout(250)
    # ---- Spelling Test, the iPad not open yet
    t.click("[data-a=play][data-g=sp1]"); t.wait_for_selector("#spIn", timeout=5000)
    nt = t.locator(".seatwait")
    check(nt.count() == 1 and "iPad not connected yet — open the Student icon on the iPad and this screen will switch to Teacher view automatically." in nt.inner_text(), "Spelling Test: the iPad notice (%s)" % (nt.inner_text() if nt.count() else ""))
    check(t.locator(".seatwait [data-a=seat-open]").inner_text().strip() == "iPad link" and t.locator("#spIn").count() == 1, "…with an iPad link button, and the box to type in below")
    check(ev(t, "document.querySelector('.seatwait').getBoundingClientRect().top < document.getElementById('spIn').getBoundingClientRect().top"), "…at the top, above the box")
    o = overflow(t); check(not o, "phone: the test with the notice fits %s" % o)
    t.screenshot(path=os.path.join(HERE, "shots", "seat1222_sp_wait_phone.png"))
    t.click(".seatwait [data-a=seat-open]"); t.wait_for_selector("#seatPop #seatUrl", timeout=4000)
    check(ev(t, "__T.UI.view") == "play" and t.locator("#seatPop svg.qr").count() == 1, "iPad link: the pop-up opens over the game, with its QR code")
    t.click("[data-a=seat-close]"); t.wait_for_timeout(200)
    check(ev(t, "__T.UI.view") == "play" and t.locator("#seatPop").count() == 0 and t.locator("#spIn").count() == 1, "Close: back to the test")
    t.fill("#spIn", "castle"); t.click("[data-a=sp-submit]"); t.wait_for_timeout(400)
    check(t.locator(".seatwait").count() == 1, "the notice stays while Sam types for the student")
    # the pill also opens it from a game: back to the lesson page with the game running
    t.click(".seatwait [data-a=seat-open]"); t.wait_for_selector("#seatPop #seatUrl", timeout=4000)   # the pop-up open as the iPad arrives
    s = seat_device(ctx, url, errs)
    s.wait_for_selector("#spIn", timeout=8000); t.wait_for_selector(".sp-watch", timeout=6000); t.wait_for_timeout(300)
    check(t.locator("#seatPop").count() == 1 and t.locator("#seatPop [data-a=seat-close].ro, #seatPop [disabled]").count() == 0, "the pop-up open as the iPad connects: still usable over the watching screen")
    t.click("#seatPop [data-a=seat-close]", timeout=4000); t.wait_for_timeout(200)
    check(t.locator("#seatPop").count() == 0, "…and Close closes it")
    check(t.locator(".seatwait").count() == 0 and t.locator("#spIn").count() == 0, "the iPad opens: Sam's screen switches to watching, the notice gone")
    check(s.locator(".seatwait").count() == 0 and "iPad not connected" not in s.inner_text("body"), "the iPad's own screen has no notice")
    s.fill("#spIn", "bridge"); s.click("[data-a=sp-submit]"); t.wait_for_timeout(800)
    check(ev(t, "__T.RUN.st.log.length") == 2, "the iPad's answer reaches Sam's phone")
    t.click("[data-a=lesson]"); t.wait_for_timeout(300)
    t.wait_for_function("document.getElementById('seatSt') && document.getElementById('seatSt').textContent.includes('iPad connected')", timeout=5000)
    t.click("#seatSt"); t.wait_for_selector("#seatPop #seatUrl", timeout=4000)
    check(t.locator("#seatPop").count() == 1, "● iPad connected is a button too")
    # ---- the QR code
    cells, n = qr_cells(t, "#seatPop")
    check(len(cells) > 100 and finders_ok(cells, n), "Student iPad link QR: a %d×%d code, %d dark squares, finder squares and timing line in place" % (n, n, len(cells)))
    lk = qr_look(t, "#seatPop")
    check(lk and lk["rect"] == "#fff" and lk["path"] == "#000" and lk["bg"] in ("rgb(255, 255, 255)",) and lk["imgs"] == 0, "black on a white box (the lesson’s dark Chalkboard Look is on), no <img>: %s" % lk)
    check(lk and 170 <= lk["w"] <= 210 and lk["w"] == lk["h"], "about 200 px square on the phone: %s" % lk)
    o = pop_fits(t); check(not o, "Student iPad link pop-up with the code fits phone %s" % o)
    t.screenshot(path=os.path.join(HERE, "shots", "seat1222_qr_phone.png"))
    t.click("[data-a=seat-close]"); t.wait_for_timeout(200)
    for vw, nm in [(IPAD, "ipad"), (DESK, "desktop")]:
        t.set_viewport_size(vw); t.wait_for_timeout(200); t.click("#seatSt"); t.wait_for_selector("#seatPop svg.qr", timeout=4000)
        o = pop_fits(t); lk = qr_look(t, "#seatPop")
        check(not o and lk and 170 <= lk["w"] <= 210, "Student iPad link pop-up fits %s, code %s px %s" % (nm, lk and lk["w"], o))
        t.screenshot(path=os.path.join(HERE, "shots", "seat1222_qr_%s.png" % nm))
        t.click("[data-a=seat-close]"); t.wait_for_timeout(200)
    # the class link pop-up
    for vw, nm in [(PHONE, "phone"), (IPAD, "ipad")]:
        t.set_viewport_size(vw); t.wait_for_timeout(200)
        t.click("#clsBar [data-a=clink]"); t.wait_for_selector("#slinkUrl", timeout=5000)
        cl = t.input_value("#slinkUrl")
        cells, n = qr_cells(t, ".overlay[aria-label='Class link']")
        lk = qr_look(t, ".overlay[aria-label='Class link']")
        check(finders_ok(cells, n) and lk and lk["rect"] == "#fff" and lk["path"] == "#000", "Class link pop-up (%s): a QR code for the %d-character link, black on white" % (nm, len(cl)))
        o = pop_fits(t); check(not o, "Class link pop-up fits %s %s" % (nm, o))
        t.screenshot(path=os.path.join(HERE, "shots", "seat1222_clink_%s.png" % nm))
        t.click("[data-a=clink-close]"); t.wait_for_timeout(200)
    # too long for a code: nothing, never an error
    check(ev(t, "__T.qrSvg('https://x.example/#c=' + 'A'.repeat(600))") == "" and ev(t, "__T.qrSvg('hi').indexOf('<svg') === 0"), "a link too long for a code gets none (no error); a short one does")
    # ---- the token stays in the pop-up
    t.click("[data-a=home]"); t.wait_for_timeout(200)
    blob = ev(t, "JSON.stringify(localStorage) + JSON.stringify(__T.backupData()) + __T.llogText() + JSON.stringify(__T.UI)")
    check(tok not in blob, "the token isn't in localStorage, the backup, the connection log or the screen state")
    check(t.locator("svg.qr").count() == 0, "no QR code left on the page once the pop-up is closed")
    s.close()
    check(not errs, "no page errors %s" % errs[:3])
done()
