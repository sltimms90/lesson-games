"""Watching the student live (5 Dec brief): the teacher's screen while the student plays on their own device.
Spelling Test: the word to say, what they're typing (sent at most every ~300 ms), the words done with ✓ / ✗ (marked on
the teacher's side even in "At the end" mode; the student's screen shows no marks and nothing new is sent to it), no
input box on the teacher's side while connected, and the usual box with nobody connected.
Tower Defence: a still map on the status screen (towers in their slots and levels, rough enemy dots, capped), drawn
only when a status arrives (no animation frames on the teacher's side); taps on it do nothing."""
import json, os
import lg
lg.APP = lg.APP.replace("window.__T={", "window.__T={tdGeo:tdGeo,tdStep:tdStep,TD_COL:TD_COL,saveRun:saveRun,get render(){return render},", 1)
from lg import *
room = "0123456789abcdef0123456789abcdef"
games = [{"id":"sp1", "type":"spelling", "title":"Spelling", "block":"castle\ncolour / color\nlibrary", "options":{"feedback":"end"}},
         {"id":"sp2", "type":"spelling", "title":"Spelling practice", "block":"castle\nbridge", "options":{"feedback":"each"}},
         {"id":"td1", "type":"td", "title":"Tower Defence", "block":"", "options":{"pick":False, "auto":False}}]
pack = {"id":"lily-lp7", "student":"Lily Brown", "lp":7, "title":"Lily · LP7", "date":"2026-11-26", "updatedAt":"x", "games":games, "liveRoom":room}
def ev(pg, js, arg=None): return pg.evaluate(js, arg)
REC = """() => { window.__msgs = []; const ch = __T.LIVE.chan, o = ch.send.bind(ch); ch.send = m => { if (m.payload) window.__msgs.push(JSON.parse(JSON.stringify(m.payload))); return o(m); }; }"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = b.new_context(viewport={"width":1180, "height":820}); errs = []
    t = teacher(ctx, seed_db([pack]), errs); go_lesson(t, "Lily · LP7"); t.wait_for_timeout(300)
    # ---- with nobody connected: the teacher types for an online student, as now
    t.click("[data-a=play][data-g=sp2]"); t.wait_for_selector("#spIn")
    t.fill("#spIn", "castle"); t.click("[data-a=sp-submit]"); t.wait_for_timeout(200)
    check("Right!" in t.inner_text("#app") and t.locator(".sp-watch").count() == 0, "nobody connected: the teacher's input box works as before (castle → Right!)")
    t.click("[data-a=finish-ask]"); t.click("[data-a=discard]"); t.wait_for_timeout(300)
    # ---- class link: the student types on their own screen
    t.click("#clsBar [data-a=clink]"); t.wait_for_selector("#slinkUrl"); url = t.input_value("#slinkUrl"); t.click("[data-a=clink-close]")
    s = student(ctx, url, errs); s.wait_for_timeout(900)
    t.click("[data-a=play][data-g=sp1]"); s.wait_for_selector("#spIn", timeout=6000); t.wait_for_timeout(600)
    ev(t, REC); ev(s, REC)
    check(t.locator("#spIn").count() == 0 and t.locator(".sp-watch").count() == 1, "student connected: no input box on the teacher's screen")
    w = t.inner_text(".sp-watch")
    check("Word 1 of 3" in w and t.inner_text(".sp-say") == "castle" and "(nothing yet)" in w, "teacher: “Word 1 of 3”, castle, big; “(nothing yet)”")
    s.click("#spIn"); s.keyboard.type("cas", delay=40); t.wait_for_timeout(900)
    check(t.locator(".sp-draft .sp-typed").count() == 1 and t.inner_text(".sp-draft .sp-typed") == "cas" and "(typing…)" in t.inner_text(".sp-draft"), "the student types “cas”: the teacher sees “cas (typing…)” within a second")
    ev(s, "() => { window.__msgs = []; }")
    s.keyboard.type("slexyz", delay=50); s.wait_for_timeout(500)
    n = ev(s, "() => window.__msgs.filter(m => m.t === 'st').length")
    check(1 <= n <= 3, "typing 6 letters in 0.3 s: %d messages, not one a keystroke (at most every ~300 ms)" % n)
    for _ in range(6): s.keyboard.press("Backspace")
    s.keyboard.type("sle"); s.wait_for_timeout(100); s.click("[data-a=sp-submit]"); t.wait_for_timeout(900)
    rows = t.locator(".sp-all .sprow.ok, .sp-all .sprow.no")
    check(rows.count() == 1 and " ".join(rows.first.inner_text().split()) == "1 castle cassle ✗", "submit: the teacher's list shows “1 castle · cassle ✗” (%s)" % (rows.first.inner_text().replace("\n", " ") if rows.count() else ""))
    sa = s.inner_text("#app")
    check("✗" not in sa and "✓" not in sa and s.locator(".verdict").count() == 0 and "Not quite" not in sa, "…while the student's page shows no mark (At the end mode)")
    check("Word 2 of 3" in t.inner_text(".sp-watch") and t.inner_text(".sp-say") == "colour / color", "the current word moves on: “Word 2 of 3”, “colour / color” (both spellings)")
    s.wait_for_timeout(300); s.fill("#spIn", "color"); s.click("[data-a=sp-submit]"); t.wait_for_timeout(900)
    tops = [" ".join(r.split()) for r in t.locator(".sp-all .sprow").all_inner_texts()]
    check(tops == ["1 castle cassle ✗", "2 colour color ✓", "3 library now"], "every word in test order (18 Dec: was newest first), ✓ for the accepted spelling, the last still to come %s" % tops)
    o = overflow(t); check(not o, "the watching screen fits the iPad %s" % o); t.screenshot(path=os.path.join(HERE, "shots", "watch-spelling-ipad.png"))
    # leak: what the teacher's screen sent to the student's page before the review
    sent = ev(t, "() => window.__msgs")
    own = ev(s, "() => JSON.parse(JSON.stringify(__T.UI.run.st.log))")
    def logs_ok(m):
        L = (m.get("st") or {}).get("log") or []
        return all(x in own for x in L) and "✓" not in json.dumps(m, ensure_ascii=False) and "✗" not in json.dumps(m, ensure_ascii=False)
    check(all(logs_ok(m) for m in sent), "leak check: nothing the teacher's screen sent before the review has a mark the student's page didn't make itself (%d messages)" % len(sent))
    s.wait_for_timeout(300); s.fill("#spIn", "libary"); s.click("[data-a=sp-submit]"); t.wait_for_timeout(900)
    check(s.locator(".sprow").count() == 3 and t.locator("[data-a=sp-flip]").count() == 3, "the review screen as before on both sides")
    t.click("[data-a=finish-ask]"); t.click("[data-a=discard]"); t.wait_for_timeout(500)
    # ---- Tower Defence: the still map on the teacher's status screen
    ev(t, "() => { window.__raf = 0; const r = window.requestAnimationFrame.bind(window); window.requestAnimationFrame = f => { window.__raf++; return r(f); }; }")
    t.click("[data-a=play][data-g=td1]"); s.wait_for_selector("#tdCv", timeout=6000); t.wait_for_timeout(700)
    check(t.locator(".td-status").count() == 1 and t.locator("#tdWatch").count() == 1 and t.locator("#tdCv").count() == 0, "teacher: the status screen with a map (a still picture), no game map to play")
    def px(pg, cv, sl, dx, dy):
        return ev(pg, """([id, sl, dx, dy]) => { const c = document.getElementById(id), g = __T.tdGeo(__T.UI.run.st.map).slots[sl], k = c.width / 16;
            return Array.from(c.getContext('2d').getImageData(Math.round((g.c + .5 + dx) * k), Math.round((g.r + .5 + dy) * k), 1, 1).data).slice(0, 3); }""", [cv, sl, dx, dy])
    def hexrgb(h): h = h.lstrip("#"); return [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    def near(a, b2): return all(abs(x - y) <= 12 for x, y in zip(a, b2))
    basic = hexrgb(ev(t, "__T.TD_COL.basic")); yellow = hexrgb("#FFD43B")
    def tap(pg, i):
        xy = ev(pg, "i => { const s = __T.tdGeo(__T.UI.run.st.map).slots[i]; const r = document.getElementById('tdCv').getBoundingClientRect(); return [r.left + (s.c + .5) * r.width / 16, r.top + (s.r + .5) * r.height / 10]; }", i)
        pg.mouse.click(xy[0], xy[1]); pg.wait_for_timeout(120)
    check(not near(px(t, "tdWatch", 3, 0, -.3), basic), "slot 4 empty on the teacher's map to begin with")
    tap(s, 3); s.click("#tdMenu [data-a=td-build][data-k=basic]"); t.wait_for_timeout(900)
    check(near(px(t, "tdWatch", 3, 0, -.3), basic) and near(px(t, "tdWatch", 3, 0, .42), yellow) and not near(px(t, "tdWatch", 3, -.1, .42), yellow), "the student builds a Basic tower in slot 4: the teacher's map shows it there, level 1 (one dot)")
    tap(s, 3); s.click("#tdMenu [data-a=td-up]"); t.wait_for_timeout(900)
    check(near(px(t, "tdWatch", 3, -.1, .42), yellow) and near(px(t, "tdWatch", 3, .1, .42), yellow), "…upgraded: level 2 (two dots) on the teacher's map")
    ev(t, "() => { window.__raf = 0; }")
    s.click("[data-a=td-start]"); t.wait_for_timeout(4800)
    eo = ev(t, "() => __T.UI.run.st.eo || []")
    check(0 < len(eo) <= 40 and all(len(e) == 2 for e in eo), "during a wave: enemy dots from the student's 2-second status (%d, capped at 40)" % len(eo))
    raf = ev(t, "() => window.__raf")
    check(raf < 30, "no frame loop on the teacher's side while watching a wave (%d one-off layout frames in 5 s; the student's screen runs about 150)" % raf)
    check(ev(t, "() => !document.getElementById('tdCv')"), "…and no game canvas to animate")
    # the teacher's coin controls while watching: − (take away) and the number pad, not only +5 … +50
    s.click("header [data-a=pause]"); t.wait_for_timeout(700); c0 = ev(s, "() => __T.UI.run.st.coins")
    t.click(".td-status [data-a=spad-neg]"); t.wait_for_timeout(200)
    check(t.locator(".td-status [data-a=td-coins][data-v='-5']").count() == 1, "watching: − turns the quick buttons into −5 … −50")
    t.click(".td-status [data-a=td-coins][data-v='-5']"); s.wait_for_timeout(900)
    check(ev(s, "() => __T.UI.run.st.coins") == c0 - 5, "…and −5 takes 5 coins from the student (%d → %d)" % (c0, ev(s, "() => __T.UI.run.st.coins")))
    t.click(".td-status [data-a=spad-open]"); t.wait_for_selector(".spad"); t.click(".spad [data-a=spad-key][data-v='7']"); t.click(".spad [data-a=spad-op][data-v=add]"); s.wait_for_timeout(900)
    if t.locator(".spad").count(): t.click(".spad-hd [data-a=spad-close]")
    check(ev(s, "() => __T.UI.run.st.coins") == c0 + 2, "the coin number pad works while watching: 7, + Add (%d)" % ev(s, "() => __T.UI.run.st.coins"))
    s.click("[data-a=td-resume]"); s.wait_for_timeout(300)
    t.locator("#tdWatch").click(force=True); t.wait_for_timeout(200)
    check(t.locator("#tdMenu").count() == 0 and ev(t, "() => __T.UI.view") == "play", "tapping the teacher's map does nothing")
    t.screenshot(path=os.path.join(HERE, "shots", "watch-td-ipad.png"))
    o = overflow(t); check(not o, "iPad: map left, status and controls right, no scrolling %s" % o)
    side = ev(t, "() => { const a = document.getElementById('tdWatch').getBoundingClientRect(), b = document.querySelector('.td-watch .td-status').getBoundingClientRect(); return [a.right <= b.left + 1, a.width > 400]; }")
    check(side == [True, True], "iPad: the map is on the left, beside the status %s" % side)
    t.set_viewport_size({"width":390, "height":844}); t.wait_for_timeout(500); ev(t, "() => __T.render()"); t.wait_for_timeout(300)
    lay = ev(t, "() => { const a = document.getElementById('tdWatch').getBoundingClientRect(), b = document.querySelector('.td-watch .td-status').getBoundingClientRect(), c = document.querySelector('.td-watch').getBoundingClientRect(); return [a.bottom <= b.top + 1, Math.round(a.width), Math.round(c.width)]; }")
    check(lay[0] and lay[1] >= lay[2] - 2, "phone: the map on top, the full width, controls below %s" % lay)
    t.screenshot(path=os.path.join(HERE, "shots", "watch-td-phone.png"))
    check(not errs, "no page errors %s" % errs[:3])
    ctx.close()
done()
