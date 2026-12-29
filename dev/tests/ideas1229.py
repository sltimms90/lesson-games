"""29 Dec: Memory pairs with sentences get fewer, wider tiles (short words as before). The "Marked" message covers no button, stays 3 seconds, and its undo works."""
from lg import *
SENT = ["My grandmother tells me stories about the village where she grew up", "We always eat dinner together at the big table by the window", "The dog runs into the garden as soon as somebody opens the door", "I never forget to turn the light off when I leave the kitchen"]
def pairs(n, long): return "\n".join("word%d = %s" % (i, (SENT[i % 4] if long else "thing %d" % i)) for i in range(n))
G = [{"id":"%s%d" % ("l" if lg else "s", n), "type":"match", "title":"Pairs %d %s" % (n, "long" if lg else "short"), "block":pairs(n, lg), "options":{"mode":"pairs"}} for n in (4, 8, 12) for lg in (0, 1)]
G += [{"id":"fc", "type":"cards", "title":"Flash Cards", "block":"you cook here = kitchen\nyou sleep here = bedroom", "options":{}}]
pack = {"id":"ida-lp1", "student":"Ida", "lp":1, "title":"Ida · LP1", "date":"2026-12-29", "updatedAt":"x", "games":G}
GEO = """() => { const t = [...document.querySelectorAll('.mp-tile')].map(e => e.getBoundingClientRect()), o = [...document.querySelectorAll('.mp-tile.open')].map(e => { const r = e.getBoundingClientRect(); return [r.width / r.height, e.scrollWidth <= e.clientWidth + 1 && e.scrollHeight <= e.clientHeight + 1]; });
  return { cols:new Set(t.map(r => Math.round(r.left))).size, open:o, scroll:document.documentElement.scrollHeight - innerHeight, w:t[0].width / t[0].height }; }"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"]); errs = []
    ctx = b.new_context(viewport={"width":1180, "height":820}, has_touch=True); t = teacher(ctx, seed_db([pack]), errs); go_lesson(t, "Ida · LP1"); t.wait_for_timeout(300)
    for g in G[:-1]:
        t.set_viewport_size({"width":1180, "height":820}); t.click("[data-a=play][data-g=%s]" % g["id"]); t.wait_for_selector(".mp-grid"); t.wait_for_timeout(150)
        i = t.evaluate("__T.UI.run.st.tiles.findIndex(t => t.side)"); t.click(".mp-tile >> nth=%d" % i); t.wait_for_timeout(120)
        for name, w, h in (("iPad", 1180, 820), ("desktop", 1440, 900), ("phone", 390, 844)):
            t.set_viewport_size({"width":w, "height":h}); t.wait_for_timeout(200); q = t.evaluate(GEO); long = g["id"][0] == "l"; ok = q["scroll"] <= 1
            if long: ok = ok and all(r > 1.2 and fits for r, fits in q["open"]) and (name == "phone" or 4 <= q["cols"] <= 5)
            else: ok = ok and abs(q["w"] - 4 / 3) < .05 and (name == "phone" or q["cols"] == 6)
            check(ok and len(q["open"]) == 1, "%s, %s: %s, nothing cut, no scrolling %s" % (name, g["title"], "wide tiles in few columns" if long else "tiles as before", q))
        t.set_viewport_size({"width":1180, "height":820}); t.click("[data-a=finish-ask]"); t.click("[data-a=discard]"); t.wait_for_timeout(200)
    # "Marked" in a game and on the results the last mark opens
    HIT = """() => { const x = document.querySelector('.toast.undo'); if (!x) return null; const two = x.classList.contains('two'), bs = two ? [...x.children] : [x];
      const over = [...document.querySelectorAll('#app button, #app a[href], #app textarea, #app summary')].filter(e => { const q = e.getBoundingClientRect(); return q.width && bs.some(b => { const r = b.getBoundingClientRect(); return r.left < q.right && r.right > q.left && r.top < q.bottom && r.bottom > q.top; }); }).map(e => e.dataset.a || e.tagName);
      const u = x.querySelector('button').getBoundingClientRect(); return { view:__T.UI.view, over, undo: u.width >= 44 && u.height >= 44 && document.elementFromPoint(u.left + u.width / 2, u.top + u.height / 2).dataset.a === 'undo-toast' }; }"""
    for name, w, h in (("iPad", 1180, 820), ("phone", 390, 844), ("small phone", 360, 640), ("split view", 590, 820)):
        t.set_viewport_size({"width":w, "height":h}); t.evaluate("window.scrollTo(0, 0)"); t.click("[data-a=play][data-g=fc]"); t.wait_for_selector("[data-a=fc-flip]"); t.click("[data-a=fc-flip]"); t.click("[data-a=fc-ok]"); t.wait_for_timeout(120)
        q = t.evaluate(HIT); check(q == {"view":"play", "over":[], "undo":True}, "%s, in a game: the Marked message is over no button and ↶ can be tapped %s" % (name, q))
        t.click("[data-a=undo-toast]"); t.wait_for_timeout(150); check(t.evaluate("__T.UI.run.st.log.length") == 0, "%s: ↶ takes the mark back" % name)
        t.click("[data-a=fc-ok]") if t.locator("[data-a=fc-ok]").count() else (t.click("[data-a=fc-flip]"), t.click("[data-a=fc-ok]")); t.wait_for_timeout(100)
        t.click("[data-a=fc-flip]"); t.click("[data-a=fc-ok]"); t.wait_for_timeout(150); q = t.evaluate(HIT)
        t.screenshot(path=HERE + "/shots/marked-%s.png" % name.replace(" ", "-")); check(q and t.locator("main [data-a=fc-flip]").count() == 0 and t.locator("main button").count() > 0 and q["over"] == [] and q["undo"], "%s, results after the last mark: over no button, ↶ can be tapped %s" % (name, q))
        t.evaluate("window.scrollTo(0, 9999)"); t.wait_for_timeout(100); q = t.evaluate(HIT); check(q and q["over"] == [], "%s, results scrolled down: still over no button %s" % (name, q))
        t.wait_for_timeout(2300); a = t.locator(".toast.undo").count(); t.wait_for_timeout(700); check(a == 1 and t.locator(".toast.undo").count() == 0, "%s: shown for the same 3 seconds" % name)
        t.evaluate("window.scrollTo(0, 0)"); t.click("[data-a=finish-ask]"); t.click("[data-a=discard]"); t.wait_for_timeout(200)
    check(not errs, "no page errors %s" % errs[:2])
done()
