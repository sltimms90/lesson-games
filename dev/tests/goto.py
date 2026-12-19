"""Spelling Test: no double Enter, and the teacher sends the student to any word (18 Dec brief).
Part 1, the student's screen: a blank box (or only spaces) never submits; a second submit within 1 s is ignored.
Part 2, the teacher's watching screen: every word numbered (done ✓ / ✗, current with the draft, still to come grey); tap →
"Go to word N?" → Go. The student's screen jumps there with an empty box; that word's old answer is cleared (kept in
`redone`); after the submit the test goes to the next word with no answer (forward, then round from the start), and ends only
when every word has one. Undo takes a jump back. The go-to message is a number only; in "At the end" mode nothing the
teacher's screen sends holds a mark. One screen only: ⚙ Settings → Go to word, not on the student's screen."""
import json, os
import lg
lg.APP = lg.APP.replace("window.__T={", "window.__T={set spSub(v){SP_SUB=v},get render(){return render},", 1)
from lg import *
room = "0123456789abcdef0123456789abcdef"
W = ["apple", "bridge", "castle", "dragon", "eagle", "forest", "garden", "harbour", "island", "jungle"]
games = [{"id":"sp1", "type":"spelling", "title":"Spelling", "block":"\n".join(W), "options":{"feedback":"end"}},
         {"id":"sp2", "type":"spelling", "title":"Spelling two", "block":"\n".join(W), "options":{"feedback":"end"}},
         {"id":"sp3", "type":"spelling", "title":"Practice", "block":"\n".join(W[:4]), "options":{"feedback":"each"}}]
pack = {"id":"lily-lp8", "student":"Lily Brown", "lp":8, "title":"Lily · LP8", "date":"2026-12-18", "updatedAt":"x", "games":games, "liveRoom":room}
REC = """() => { window.__msgs = []; const ch = __T.LIVE.chan, o = ch.send.bind(ch); ch.send = m => { if (m.payload) window.__msgs.push(JSON.parse(JSON.stringify(m.payload))); return o(m); }; }"""
def ev(pg, js, arg=None): return pg.evaluate(js, arg)
def st(pg): return ev(pg, "() => JSON.parse(JSON.stringify(__T.UI.run.st))")
def word_no(pg): return ev(pg, "() => __T.UI.run.st.i + 1")
def sub(pg, typed, wait=500):
    ev(pg, "() => { __T.spSub = 0; }"); pg.fill("#spIn", typed); pg.click("[data-a=sp-submit]"); pg.wait_for_timeout(wait)
def go_to(t, n):
    t.locator("#spAll .sprow[data-n='%d']" % (n - 1)).click(); t.wait_for_timeout(150)
    t.click(".spgo [data-a=sp-go-ok]")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = b.new_context(viewport={"width":1180, "height":820}); errs = []
    t = teacher(ctx, seed_db([pack]), errs); go_lesson(t, "Lily · LP8"); t.wait_for_timeout(300)
    # ---- Part 1 on one screen (nobody connected): blank Enter, spaces, a double Enter
    t.click("[data-a=play][data-g=sp1]"); t.wait_for_selector("#spIn")
    t.press("#spIn", "Enter"); t.wait_for_timeout(200)
    check(st(t)["log"] == [] and word_no(t) == 1 and "Type the word first" in t.inner_text("#spMsg"), "blank Enter: nothing submitted, still word 1, “Type the word first.”")
    t.click("[data-a=sp-submit]"); t.wait_for_timeout(100)
    check(st(t)["log"] == [] and word_no(t) == 1, "blank, the Next word button: nothing submitted")
    t.fill("#spIn", "   "); t.press("#spIn", "Enter"); t.wait_for_timeout(200)
    check(st(t)["log"] == [] and word_no(t) == 1, "only spaces count as blank")
    t.fill("#spIn", "cas"); t.press("#spIn", "Enter"); t.wait_for_timeout(200); t.fill("#spIn", "x"); t.press("#spIn", "Enter"); t.wait_for_timeout(300)
    check(len(st(t)["log"]) == 1 and word_no(t) == 2, "two Enters 200 ms apart (“cas”, then another word typed fast): one submit, on word 2 (%d answers)" % len(st(t)["log"]))
    t.click("[data-a=finish-ask]"); t.click("[data-a=discard]"); t.wait_for_timeout(300)
    # ---- One screen: ⚙ Settings → Go to word
    t.click("[data-a=play][data-g=sp1]"); t.wait_for_selector("#spIn")
    check(t.locator(".sp-all, [data-a=sp-go]").count() == 0, "one screen: no word list on the game screen")
    for w in ("apple", "brige", "castle"): sub(t, w, 150)
    t.click("header [data-a=settings]"); t.wait_for_timeout(200)
    check(t.locator(".setpop [data-a=sp-pick]").count() == 1 and t.locator(".setpop #spPickL").count() == 0, "⚙ Settings has ↪ Go to word, the list folded")
    t.click(".setpop [data-a=sp-pick]"); t.wait_for_timeout(200)
    rows = [" ".join(x.split()) for x in t.locator("#spPickL .sprow").all_inner_texts()]
    check(len(rows) == 10 and rows[1] == "2 bridge brige ✗" and rows[3] == "4 dragon now" and t.locator("#spPickL .sprow.todo").count() == 6, "…the list: done with ✓ / ✗, the current word, the rest still to come %s" % rows[:4])
    t.click("#spPickL .sprow[data-n='1']"); t.click(".spgo [data-a=sp-go-ok]"); t.wait_for_timeout(300)
    s1 = st(t)
    check(t.locator(".overlay").count() == 0 and word_no(t) == 2 and t.input_value("#spIn") == "" and len(s1["log"]) == 2 and s1["redone"] == [{"i":2, "w":"bridge", "was":"brige"}], "Go → back on word 2, box empty, “brige” cleared into redone")
    check(t.locator(".toast.undo").count() == 1, "an Undo toast for the jump")
    sub(t, "bridge")
    check(word_no(t) == 4, "submit word 2 → on to word 4 (the next with no answer), not 3")
    t.click("header [data-a=settings]"); t.click(".setpop [data-a=undo]"); t.wait_for_timeout(200)
    check(word_no(t) == 2 and len(st(t)["log"]) == 2, "⚙ Undo takes back the answer")
    t.click("header [data-a=settings]"); t.click(".setpop [data-a=undo]"); t.wait_for_timeout(200)
    s2 = st(t)
    check(word_no(t) == 4 and len(s2["log"]) == 3 and not s2.get("redone"), "…and Undo again takes back the jump (word 4, “brige” back)")
    t.click("[data-a=finish-ask]"); t.click("[data-a=discard]"); t.wait_for_timeout(300)
    # ---- Two screens: the student types on their own device
    t.click("#clsBar [data-a=clink]"); t.wait_for_selector("#slinkUrl"); url = t.input_value("#slinkUrl"); t.click("[data-a=clink-close]")
    s = student(ctx, url, errs); s.wait_for_timeout(900)
    t.set_viewport_size({"width":390, "height":844})   # Sam's phone
    t.click("[data-a=play][data-g=sp1]"); s.wait_for_selector("#spIn", timeout=6000); t.wait_for_timeout(600)
    ev(t, REC); ev(s, REC)
    s.press("#spIn", "Enter"); s.wait_for_timeout(200); s.fill("#spIn", " "); s.press("#spIn", "Enter"); s.wait_for_timeout(200)
    check(st(s)["log"] == [] and word_no(s) == 1 and "Type the word first" in s.inner_text("#app"), "student's screen: blank / spaces + Enter submit nothing")
    s.fill("#spIn", "cas"); s.press("#spIn", "Enter"); s.wait_for_timeout(200); s.press("#spIn", "Enter"); s.wait_for_timeout(300)
    check(len(st(s)["log"]) == 1 and word_no(s) == 2, "student's screen: two Enters 200 ms apart on “cas”: one submit")
    for w in ("brige", "castle", "dragon"): sub(s, w, 250)
    ev(s, "() => { __T.spSub = 0; }"); s.fill("#spIn", "e"); s.press("#spIn", "Enter"); s.wait_for_timeout(150)   # word 5 sent half typed by mistake (a while after word 4)
    t.wait_for_timeout(800)
    check(word_no(s) == 6 and word_no(t) == 6, "the student is on word 6 after a slip on word 5")
    cur = " ".join(t.inner_text("#spAll .sprow.cur").split()); todo = t.locator("#spAll .sprow.todo").count()
    check(t.locator("#spAll .sprow").count() == 10 and cur == "6 forest now" and todo == 4, "teacher's phone: 10 rows, word 6 current, 4 still to come (%s)" % cur)
    r5 = " ".join(t.inner_text("#spAll .sprow[data-n='4']").split())
    check(r5 == "5 eagle e ✗", "row 5: eagle · e ✗ on the teacher's side (%s)" % r5)
    ev(t, "() => { window.__msgs = []; }")
    t.locator("#spAll .sprow[data-n='4']").click(); t.wait_for_timeout(200)
    check("Go to word 5?" in t.inner_text(".spgo") and st(s)["i"] == 5, "tap row 5 → “Go to word 5?” inline; nothing sent yet")
    t.click(".spgo [data-a=sp-go-ok]"); s.wait_for_timeout(700)
    gm = [m for m in ev(t, "() => window.__msgs") if m.get("t") == "goto"]
    check(len(gm) == 1 and sorted(gm[0].keys()) == ["b", "from", "g", "gen", "i", "r", "t"] and gm[0]["i"] == 4, "the go-to message: the word's number and nothing else %s" % gm)
    check(word_no(s) == 5 and s.input_value("#spIn") == "" and "Word 5 of 10" in s.inner_text("#app"), "the student's screen: word 5, an empty box")
    sa = s.inner_text("#app")
    check("✓" not in sa and "✗" not in sa and "Not quite" not in sa and "eagle" not in sa and "forest" not in sa, "…no mark and no word text on the student's screen after the jump (a real test)")
    sub(s, "eagle", 800)
    ss = st(s)
    check(word_no(s) == 6 and len(ss["log"]) == 5 and ss["redone"] == [{"i":5, "w":"eagle", "was":"e"}], "submit word 5 → back to word 6 (not 7); 5 answers, one per word; redone keeps “e”")
    check(" ".join(t.inner_text("#spAll .sprow[data-n='4']").split()) == "5 eagle eagle ✓" and word_no(t) == 6, "the teacher's row 5 now: eagle · eagle ✓")
    # Undo a jump: the toast on the teacher's screen
    go_to(t, 2); s.wait_for_timeout(700)
    check(word_no(s) == 2 and len(st(s)["log"]) == 4 and t.locator(".toast.undo").count() == 1, "go to word 2: the student is on 2 (its answer cleared), an Undo toast on the teacher's screen")
    t.click(".toast.undo [data-a=undo-toast]"); s.wait_for_timeout(900)
    check(word_no(s) == 6 and len(st(s)["log"]) == 5 and word_no(t) == 6, "↶ on the toast: the student is back on word 6 with “brige” back (5 answers)")
    # Jump forward: from 6 to 8, finish 8–10 → back to 6, 7, then the end
    go_to(t, 8); s.wait_for_timeout(700)
    check(word_no(s) == 8, "go to word 8 from word 6: skips 6 and 7 for now")
    seen = []
    for w in ("harbour", "island", "jungel", "forest", "garden"):
        seen.append(word_no(s)); sub(s, w, 450)
    check(seen == [8, 9, 10, 6, 7], "after 8, 9, 10 the test comes back to 6, then 7 %s" % seen)
    s.wait_for_timeout(500)
    check(st(s)["phase"] == "review" and word_no(t) and t.locator("[data-a=sp-flip]").count() == 10, "…then ends: the review on both screens, 10 words")
    order = [x["w"] for x in st(s)["log"]]
    check(order == W, "the review is in the test's order %s" % order)
    # leak: everything the teacher's screen sent to the student's page before the review
    sent = ev(t, "() => window.__msgs"); own = st(s)["log"]
    def ok_msg(m):
        j = json.dumps(m, ensure_ascii=False)
        if m.get("t") == "goto": return sorted(m.keys()) == ["b", "from", "g", "gen", "i", "r", "t"] and isinstance(m["i"], int)
        L = (m.get("st") or {}).get("log") or []
        return "✓" not in j and "✗" not in j and "Right!" not in j and "Not quite" not in j
    check(sent and all(ok_msg(m) for m in sent), "leak: %d messages from the teacher's screen: go-tos a number only, none with a mark" % len(sent))
    t.click("[data-a=finish]"); t.wait_for_timeout(1200)
    res = ev(t, "() => __T.RESULTS.filter(r => r.gameId === 'sp1').map(r => JSON.parse(JSON.stringify(r)))")
    r = res[-1] if res else {}
    check(len(r.get("items", [])) == 10 and [x["item"] for x in r["items"]] == W, "saved: one answer per word, in order (%d)" % len(r.get("items", [])))
    check(r.get("detail", {}).get("redone") == [{"i":5, "w":"eagle", "was":"e"}], "saved: the replaced answer in the result's data (detail.redone; the undone jump to 2 left nothing) %s" % r.get("detail", {}).get("redone"))
    sm = r.get("summary", "")
    check(sm.startswith("Spelling Test") and "7/10 right · wrong: apple → “cas”, bridge → “brige”, jungle → “jungel”" in sm and "“e”" not in sm and "eagle" not in sm and "redone" not in sm, "Phase B line: same form, the final answers only, no cleared ones (%s)" % sm)
    missed = [x["item"] for x in r.get("items", []) if x.get("ok") is False]
    check(missed == ["apple", "bridge", "jungle"], "missed words: the final answers only (the cleared “e” for eagle doesn't count) %s" % missed)
    s.wait_for_timeout(500)
    # ---- the student's screen never has Go to word; practice mode: a double Enter doesn't skip the mark
    t.set_viewport_size({"width":1180, "height":820})
    t.click("[data-a=backlesson]"); t.wait_for_timeout(300)
    t.click("[data-a=play][data-g=sp3]"); s.wait_for_selector("#spIn", timeout=6000); s.wait_for_timeout(500)
    has_gear = s.locator("header [data-a=settings]").count() > 0   # (19 Dec audit) no ⚙ on a student screen when it would be empty
    if has_gear: s.click("header [data-a=settings]"); s.wait_for_timeout(200)
    check(s.locator("[data-a=sp-pick], #spPickL, [data-a=sp-go]").count() == 0, "student's screen: ⚙ has no Go to word, no word list anywhere")
    if has_gear: s.click(".setpop [data-a=settings]"); s.wait_for_timeout(200)
    s.fill("#spIn", "aple"); s.press("#spIn", "Enter"); s.wait_for_timeout(150); s.keyboard.press("Enter"); s.wait_for_timeout(300)
    check(st(s)["phase"] == "shown" and "Not quite" in s.inner_text("#app"), "practice: a double Enter leaves “Not quite” on screen (the second Enter doesn't skip it)")
    ev(s, "() => { __T.spSub = 0; }"); s.keyboard.press("Enter"); s.wait_for_timeout(500)
    check(word_no(s) == 2 and st(s)["phase"] == "type", "…a later Enter moves on to word 2")
    go_to(t, 1); s.wait_for_timeout(700)
    check(word_no(s) == 1 and st(s)["phase"] == "type" and len(st(s)["log"]) == 0, "practice: go to word 1 → typing again, its answer cleared")
    check(not errs, "no page errors %s" % errs[:3])
    ctx.close()
done()
