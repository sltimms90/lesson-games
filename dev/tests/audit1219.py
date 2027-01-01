"""19 Dec 2026: fixes from the December code audit (games, student-page controls, tab switching, small UI fixes).
Each section reproduces one finding; the run sheet ticks are in rs_sync.py, escaping in hostile.py.
   python3 audit1219.py [section ...]   (sections: bs td se hm hard wh cw spot ty sp stu tab ui)"""
import json, sys, re
import lg
from lg import *
lg.APP = lg.APP.replace("window.__T={", "window.__T={get UNDO(){return UNDO},TYPES:TYPES,get LIVE(){return LIVE},render:function(){render()},", 1)
WANT = set(sys.argv[1:])
def on(k): return not WANT or k in WANT
def st(pg): return pg.evaluate("JSON.parse(JSON.stringify(__T.UI.run.st))")
def results(pg): return pg.evaluate("JSON.parse(JSON.stringify(Object.values(__MOCK.db.results).map(r => r.data)))")
DATE = "2026-12-19"
def mkpack(pid, games, **kw):
    d = {"id":pid, "student":"Lily", "lp":9, "title":"Lily · LP9", "date":DATE, "updatedAt":"x", "games":games}; d.update(kw); return d
def play(t, gid):
    go_lesson(t, "Lily · LP9"); t.wait_for_timeout(300)
    if t.evaluate("__T.UI.view") == "sheet": t.click("[data-a=nav-games]"); t.wait_for_timeout(300)
    t.click("[data-a=play][data-g=%s]" % gid); t.wait_for_timeout(400)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    def fresh(packs, vp=(1180, 820)):
        ctx = b.new_context(viewport={"width":vp[0], "height":vp[1]}, has_touch=True); errs = []
        t = teacher(ctx, seed_db(packs), errs); return ctx, t, errs

    # ---- Battleships on one screen: after "Place their ships at random" the student's shot can be taken on this screen
    if on("bs"):
        print("== Battleships, one screen")
        ctx, t, errs = fresh([mkpack("lily-lp9", [{"id":"bs1", "type":"battleships", "title":"Battleships", "block":"", "options":{"size":8, "fleet":"4, 3, 3, 2"}}])])
        play(t, "bs1")
        t.click("[data-a=bs-random]"); t.click("[data-a=bs-ready]"); t.wait_for_timeout(200)
        t.click("[data-a=bs-srand]"); t.wait_for_timeout(300)
        s0 = st(t); check(s0["phase"] == "play", "both fleets placed: play starts")
        tf = t.evaluate("JSON.parse(JSON.stringify(__T.UI.run.hid.fleet))")
        t.click("[data-a=bs-let]"); t.wait_for_timeout(300)
        n = t.locator("[data-a=bs-sfire]").count()
        check(n == 64, "Let them fire on one screen: the teacher's sea can be tapped for the student's shot (%d squares)" % n)
        shown = t.evaluate("[...document.querySelectorAll('.bs-c.ship')].length")
        check(shown == 0, "while the student fires, no ship of either fleet is drawn (%d)" % shown)
        if n:
            t.locator("[data-a=bs-sfire]").nth(0).click(); t.wait_for_timeout(300)
            s1 = st(t)
            check(s1["sShots"].get("0") in (0, 1) and s1["turn"] in ("t", "s") and not s1["unlocked"], "the shot is taken, locked again: %s" % json.dumps({k: s1[k] for k in ("sShots", "turn", "unlocked")}))
            check(s1["sShots"]["0"] == (1 if any(0 in c for c in tf) else 0), "hit / miss worked out against the teacher's fleet")
            check(t.locator("[data-a=bs-sfire]").count() == 0, "no more student shots until Let them fire again")
        check(not errs, "no page errors %s" % errs[:2]); ctx.close()

    # ---- ✕ Finish: games that don't keep st.log (Tower Defence, Bingo) must not say "score of 0" after play
    if on("td"):
        print("== ✕ Finish after play: Save is the main button")
        words = ["castle","tower","bridge","market","river","forest","garden","palace","village","harbour"]
        ctx, t, errs = fresh([mkpack("lily-lp9", [{"id":"td1", "type":"td", "title":"Tower Defence", "block":"", "options":{"pick":False}},
            {"id":"bg1", "type":"bingo", "title":"Bingo", "block":"\n".join(words), "options":{"size":3, "call":"word", "claim":True, "lines":3}}])])
        play(t, "td1")
        t.click("[data-a=finish-ask]"); t.wait_for_timeout(200)
        check("score of 0" in t.inner_text(".overlay") and "ghost" not in t.get_attribute(".overlay [data-a=discard]", "class"), "TD nothing played yet: Quit is the main button (as before)")
        t.click("[data-a=finish-cancel]"); t.wait_for_timeout(200)
        t.evaluate("() => { const s = __T.UI.run.st; s.cleared = 19; s.wave = 20; s.kills = 240; }")   # 19 waves played
        t.click("[data-a=finish-ask]"); t.wait_for_timeout(200)
        txt = t.inner_text(".overlay")
        check("score of 0" not in txt, "TD after 19 waves: no 'score of 0' warning")
        check("ghost" not in t.get_attribute(".overlay [data-a=finish]", "class") and "ghost" in t.get_attribute(".overlay [data-a=discard]", "class"), "TD after 19 waves: Save is the main button")
        t.click("[data-a=finish-cancel]"); t.click("[data-a=lesson]"); t.wait_for_timeout(300)
        t.click("[data-a=play][data-g=bg1]"); t.wait_for_timeout(300)
        for _ in range(3):
            if t.locator("[data-a=bg-next]").count(): t.click("[data-a=bg-next]"); t.wait_for_timeout(250)
        check(st(t)["calls"] >= 1, "Bingo: words called (%d)" % st(t)["calls"])
        t.click("[data-a=finish-ask]"); t.wait_for_timeout(200)
        check("score of 0" not in t.inner_text(".overlay") and "ghost" not in t.get_attribute(".overlay [data-a=finish]", "class"), "Bingo after calls: Save is the main button")
        check(not errs, "no page errors %s" % errs[:2]); ctx.close()

    # ---- Spot the Error / Odd One Out: the answer key is never in a student page's HTML (class link)
    if on("se"):
        print("== answer keys stay off the student's screen")
        room = "0123456789abcdef0123456789abcdef"
        ctx, t, errs = fresh([mkpack("lily-lp9", [{"id":"se1", "type":"spot", "title":"Spot", "block":"She dont like apples. = She ZQFIX like apples.", "options":{"fix":"say"}},
            {"id":"od1", "type":"odd", "title":"Odd", "block":"apple, banana, *carrot, grape | SECRETWHY carrot is a vegetable", "options":{}}], liveRoom=room)])
        go_lesson(t, "Lily · LP9"); t.wait_for_timeout(300)
        if t.evaluate("__T.UI.view") == "sheet": t.click("[data-a=nav-games]"); t.wait_for_timeout(300)
        t.click("#clsBar [data-a=clink]"); t.wait_for_selector("#slinkUrl"); url = t.input_value("#slinkUrl"); t.click("[data-a=clink-close]")
        s = student(ctx, url, errs); s.wait_for_timeout(900)
        t.click("[data-a=play][data-g=se1]"); s.wait_for_selector("[data-a=se-tap]", timeout=6000); t.wait_for_timeout(300)
        s.locator("[data-a=se-tap]", has_text="dont").first.click(); t.wait_for_timeout(800)
        check(t.locator(".se-key").count() == 1, "teacher's screen: Spot the Error 'Answer for you' is there")
        check(s.locator(".se-key").count() == 0 and "ZQFIX" not in s.evaluate("document.body.innerHTML"), "student's screen: no Spot the Error answer key in the HTML")
        t.click("[data-a=lesson]"); t.wait_for_timeout(300)
        t.click("[data-a=play][data-g=od1]"); s.wait_for_selector("[data-a=od-tap], .od-tile", timeout=6000); t.wait_for_timeout(300)
        s.locator("[data-a=od-tap]", has_text="carrot").first.click(); t.wait_for_timeout(800)
        check(t.locator(".se-key").count() == 1, "teacher's screen: Odd One Out reason key is there")
        check(s.locator(".se-key").count() == 0 and "SECRETWHY" not in s.evaluate("document.body.innerHTML"), "student's screen: no Odd One Out reason key in the HTML")
        check(not errs, "no page errors %s" % errs[:2]); ctx.close()

    # ---- Hangman: points reach the saved result (a later, older score/items used to replace them); the balloon that pops
    if on("hm"):
        print("== Hangman points and the balloon pop")
        ctx, t, errs = fresh([mkpack("lily-lp9", [{"id":"hm1", "type":"hangman", "title":"Hangman", "block":"cat = a pet\ndog = a pet", "options":{"lives":8, "points":100, "perPop":10}}])])
        play(t, "hm1")
        word = st(t)["words"][0]["w"]
        t.click("[data-a=hm-key][data-c=z]"); t.wait_for_timeout(150)
        pop = t.evaluate("[...document.querySelectorAll('.balloon')].map(e => e.className)")
        check(any("pop" in c.split() and "popped" in c.split() for c in pop) and not any("pop" in c.split() and "popped" not in c.split() for c in pop),
              "a wrong letter: the balloon that animates is the one just popped %s" % [c for c in pop if "pop" in c.split()])
        for ch in sorted(set(c for c in word.lower() if c.isalpha())): t.click("[data-a=hm-key][data-c=%s]" % ch); t.wait_for_timeout(80)
        t.click("[data-a=hm-next]"); t.wait_for_timeout(200)
        word2 = st(t)["words"][1]["w"]
        for ch in sorted(set(c for c in word2.lower() if c.isalpha())): t.click("[data-a=hm-key][data-c=%s]" % ch); t.wait_for_timeout(80)
        t.click("[data-a=hm-next]"); t.wait_for_timeout(300)
        if t.locator("[data-a=finish]").count(): t.click("[data-a=finish]"); t.wait_for_timeout(600)
        rs = [r for r in results(t) if r.get("gameId") == "hm1"]
        check(len(rs) == 1, "one result saved")
        if rs:
            r = rs[0]
            check(r["score"].get("total") == 190 and r["score"].get("max") == 200 and "points" in r["score"].get("text", ""), "the saved score has the points: %s" % r["score"])
            check([i.get("points") for i in r["items"]] == [90, 100], "each word's points are in the saved items: %s" % [i.get("points") for i in r["items"]])
        check(not errs, "no page errors %s" % errs[:2]); ctx.close()

    # ---- Hard mode (options.hard) kept for Hangman and Anagrams from a homework link and from the run sheet
    if on("hard"):
        print("== Hard mode from a homework link and the run sheet")
        import datetime
        today = datetime.date.today().isoformat()
        gs = [{"id":"hm1", "type":"hangman", "title":"Hangman", "block":"castle = a big house\nbridge = over a river", "options":{"hard":True, "lives":8, "chLives":4}},
              {"id":"an1", "type":"anagrams", "title":"Anagrams", "block":"castle\nbridge", "options":{"hard":True}}]
        rs = {"student":"Lily", "lp":9, "start":"19:00", "length":60, "format":"online", "blocks":[{"mins":10, "label":"1 Words", "lines":[{"type":"app", "game":"hm1", "label":"1A Hangman"}, {"type":"app", "game":"an1", "label":"1B Anagrams"}]}]}
        ctx, t, errs = fresh([mkpack("lily-lp9", gs, date=today, runsheet=rs)])
        t.wait_for_selector(".daybar ~ .list .item"); t.click(".daybar ~ .list >> text=Lily · LP9"); t.wait_for_selector("[data-a=rs-play]")
        for gid in ("hm1", "an1"):
            t.click("[data-a=rs-play][data-g=%s]" % gid); t.wait_for_timeout(300)
            check(st(t)["ch"] is True, "%s from the run sheet starts in Hard mode" % gid)
            t.click("[data-a=lesson]"); t.wait_for_timeout(300)
        t.click("[data-a=nav-games]"); t.wait_for_timeout(300)
        urls = {}
        for gid in ("hm1", "an1"):
            menu_click(t, "[data-a=slink][data-g=%s]" % gid); t.wait_for_selector("#slinkUrl"); urls[gid] = t.input_value("#slinkUrl"); t.click("[data-a=slink-close]")
        for gid, u in urls.items():
            s = student(ctx, u, errs); s.wait_for_selector("[data-a=s-start]", timeout=6000); s.click("[data-a=s-start]"); s.wait_for_timeout(300)
            check(st(s)["ch"] is True, "%s from a homework link starts in Hard mode" % gid)
            s.close()
        check(not errs, "no page errors %s" % errs[:2]); ctx.close()

    # ---- Whack-a-Mole: a pause keeps the round's tally; a word's rounds are scored on their own
    if on("wh"):
        print("== Whack-a-Mole: pause / resume and per-round stats")
        ctx, t, errs = fresh([mkpack("lily-lp9", [{"id":"wh1", "type":"whack", "title":"Moles", "block":"Past of go\nHIT: went\nMISS: goed\n\nPast of go again\nHIT: went\nMISS: goed", "options":{"time":30, "speed":8}}])])
        play(t, "wh1")
        TAP = """w => { window.__tapper = setInterval(() => { document.querySelectorAll('.wh-mole.up').forEach(m => { if (!/good|bad/.test(m.className) && (w === '*' || m.textContent.trim() === w)) m.dispatchEvent(new PointerEvent('pointerdown', {bubbles:true, cancelable:true})); }); }, 40); }"""
        STOP = "() => clearInterval(window.__tapper)"
        t.click("[data-a=wh-start]"); t.wait_for_timeout(100)
        t.evaluate(TAP, "*"); t.wait_for_timeout(2500); t.evaluate(STOP)
        before = t.evaluate("(() => { const s = __T.UI.run.st; let h = 0, w = 0; Object.values(s.stats).forEach(x => x.correct ? h += x.hit : w += x.hit); return [h, w]; })()")
        check(sum(before) >= 2, "taps before the pause %s" % before)
        t.click("[data-a=pause]"); t.wait_for_timeout(300); t.click("[data-a=resume-run]"); t.wait_for_timeout(200)
        t.evaluate("__T.UI.run.st.left = 300"); t.wait_for_timeout(1200)
        rl = st(t)["roundLog"]
        check(len(rl) == 1 and [rl[0]["hit"], rl[0]["wrong"]] == before, "the round's tally after pause and resume counts the taps before it: %s vs %s" % (rl[:1], before))
        # round 2: hit "went" every time; round 1 let it go every time
        t.click("[data-a=wh-next]"); t.wait_for_timeout(100); t.click("[data-a=wh-start]"); t.wait_for_timeout(100)
        t.evaluate(TAP, "went"); t.wait_for_timeout(3000); t.evaluate("__T.UI.run.st.left = 100"); t.wait_for_timeout(600); t.evaluate(STOP)
        it = t.evaluate("JSON.parse(JSON.stringify(__T.TYPES.whack.items(__T.UI.run)))")
        went = [x for x in it if x["item"] == "went"]
        check(any(x["ok"] for x in went), "a word hit every time in round 2 counts as right there, whatever happened in round 1: %s" % went)
        check(not errs, "no page errors %s" % errs[:2]); ctx.close()

    # ---- Crossword: "Show the answer when a word is wrong" puts the answer in the grid (not the wrong letters); Retry the misses
    if on("cw"):
        print("== Crossword: show wrong, retry the misses")
        blk = "a room where you cook = kitchen\nyou wash your hands in this = sink\nyou sit on it = chair\nthe opposite of thin = thick"
        ctx, t, errs = fresh([mkpack("lily-lp9", [{"id":"cw1", "type":"cross", "title":"Crossword", "block":blk, "options":{"showWrong":True}}])])
        play(t, "cw1")
        GRID = """() => { const s = __T.UI.run.st, out = {}; s.lay.words.forEach((w, wi) => { const a = s.pairs[w.k].a; out[wi] = { a, got: '' }; });
          const cells = [...document.querySelectorAll('.cw-c:not(.x)')]; return out; }"""
        words = t.evaluate("__T.UI.run.st.lay.words.map((w, wi) => ({wi, a: __T.UI.run.st.pairs[w.k].a, r: w.r, c: w.c, d: w.dir}))")
        cols = t.evaluate("__T.UI.run.st.lay.cols")
        def letters(w):
            return t.evaluate("""([w, cols]) => { const btns = [...document.querySelectorAll('.cw-grid > *, .cw-c')]; const all = [...document.querySelectorAll('.cw-c')];
              let s = ''; for (let i = 0; i < w.a.length; i++) { const R = w.r + (w.d === 'd' ? i : 0), C = w.c + (w.d === 'a' ? i : 0); const e = all[R * cols + C];
              s += (e.textContent || '').replace(/[0-9]/g, '').trim() || '_'; } return s; }""", [w, cols])
        # answer every word wrongly except the last; check
        for w in words[:-1]:
            t.click("[data-a=cw-pick][data-i='%d']" % w["wi"]); t.fill("#cwIn", "Q" * len(w["a"])); t.click("[data-a=cw-enter]"); t.wait_for_timeout(80)
        last = words[-1]; t.click("[data-a=cw-pick][data-i='%d']" % last["wi"]); t.fill("#cwIn", last["a"]); t.click("[data-a=cw-enter]"); t.wait_for_timeout(80)
        t.click("[data-a=cw-check]"); t.wait_for_timeout(200)
        stt = st(t)["state"]
        check(all(stt.get(str(w["wi"])) == "shown" for w in words[:-1]), "wrong words are marked shown %s" % stt)
        bad = [(w["a"], letters(w)) for w in words if letters(w) != w["a"]]
        check(not bad, "every word in the grid shows its answer, no wrong letters left over crossing words %s" % bad)
        if t.locator("[data-a=finish]").count(): t.click("[data-a=finish]")
        else: t.click("[data-a=finish-ask]"); t.click(".overlay [data-a=finish]")
        t.wait_for_selector("[data-a=retry]", timeout=5000)   # the results page
        r = [x for x in results(t) if x.get("gameId") == "cw1"]
        check(len(r) == 1 and sum(1 for i in r[0]["items"] if not i["ok"]) == len(words) - 1, "result saved with %d misses" % (len(words) - 1))
        t.click("[data-a=retry]"); t.wait_for_timeout(400)
        got = sorted(t.evaluate("__T.UI.run.st.pairs.map(p => p.a)"))
        check(got == sorted(w["a"] for w in words[:-1]), "Retry the misses: the crossword has only the missed words %s" % got)
        check(not errs, "no page errors %s" % errs[:2]); ctx.close()

    # ---- Spot the Error: the typed fix is checked case-blind, unless the mistake is only the case
    if on("spot"):
        print("== Spot the Error: case")
        blk = "Him went home. = He went home.\ni went to taipei = I went to Taipei"
        ctx, t, errs = fresh([mkpack("lily-lp9", [{"id":"se1", "type":"spot", "title":"Spot", "block":blk, "options":{"fix":"type"}}])])
        def attempt(tap, typed):
            t.locator("[data-a=se-tap]", has_text=tap).first.click(); t.wait_for_timeout(150)
            t.fill("#seIn", typed); t.click("[data-a=se-check]"); t.wait_for_timeout(150)
            return st(t)["log"][-1]["fixed"]
        play(t, "se1")
        check(attempt("Him", "he") is True, "'he' for 'He' (iPad keyboard, no capital) is right")
        t.click("[data-a=se-next]") if t.locator("[data-a=se-next]").count() else None; t.wait_for_timeout(150)
        check(attempt("taipei", "i went to taipei") is False, "a case-only mistake still needs the capitals")
        t.click("[data-a=finish-ask]"); t.click(".overlay [data-a=discard]"); t.wait_for_timeout(300)
        play(t, "se1"); attempt("Him", "He")
        t.click("[data-a=se-next]") if t.locator("[data-a=se-next]").count() else None; t.wait_for_timeout(150)
        check(attempt("taipei", "I went to Taipei") is True, "and is right with them")
        check(not errs, "no page errors %s" % errs[:2]); ctx.close()

    # ---- Type the Answer: Accept it anyway counts as right in the saved items; a blank / double Enter doesn't submit
    if on("ty"):
        print("== Type the Answer")
        ctx, t, errs = fresh([mkpack("lily-lp9", [{"id":"ty1", "type":"typeit", "title":"Type", "block":"the past of go = went\nthe past of see = saw", "options":{"repeat":False}}])])
        play(t, "ty1")
        t.click("#tyIn"); t.keyboard.press("Enter"); t.wait_for_timeout(150)
        check(len(st(t)["log"]) == 0 and st(t)["phase"] == "type", "a blank Enter doesn't submit")
        t.fill("#tyIn", "   "); t.click("[data-a=ty-check]"); t.wait_for_timeout(150)
        check(len(st(t)["log"]) == 0, "spaces only don't submit either")
        t.fill("#tyIn", "goed"); t.keyboard.press("Enter"); t.keyboard.press("Enter"); t.wait_for_timeout(200)
        check(st(t)["phase"] == "shown" and len(st(t)["log"]) == 1, "a second Enter within a second doesn't skip past the mark")
        t.click("[data-a=ty-accept]"); t.wait_for_timeout(1100); t.click("[data-a=ty-next]"); t.wait_for_timeout(150)
        t.fill("#tyIn", "saw"); t.click("[data-a=ty-check]"); t.wait_for_timeout(1100); t.click("[data-a=ty-next]"); t.wait_for_timeout(200)
        it = t.evaluate("JSON.parse(JSON.stringify(__T.TYPES.typeit.items(__T.UI.run)))")
        check(it and it[0]["ok"] is True and "teacher" in it[0]["note"], "an answer the teacher accepted is ok in the saved items (noted as the teacher's call): %s" % it[:1])
        check(not errs, "no page errors %s" % errs[:2]); ctx.close()

    # ---- Spelling Test is a homework link too (1 Jan 2027: the student's device says the words; listen.py)
    if on("sp"):
        print("== Spelling Test: homework link")
        ctx, t, errs = fresh([mkpack("lily-lp9", [{"id":"sp1", "type":"spelling", "title":"Spell", "block":"kitchen\nbedroom", "options":{}},
                                                  {"id":"hm1", "type":"hangman", "title":"Hangman", "block":"castle = a big house", "options":{}}])])
        go_lesson(t, "Lily · LP9"); t.wait_for_timeout(300)
        check(t.locator("[data-a=slink][data-g=sp1]").count() == 1, "a Homework link in the Spelling Test's ⋯ menu")
        check(t.locator("[data-a=slink][data-g=hm1]").count() == 1, "Hangman still has one")
        check(not errs, "no page errors %s" % errs[:2]); ctx.close()

    # ---- Student screens: no teacher-only taps (Accept it anyway, mark flips, Bingo reveal / keep going / finish, Wheel
    #      choose, an empty ⚙); Bingo's Next call still works for students; the Wheel's spin timer stops when the game is left
    if on("stu"):
        print("== student screens: teacher-only controls")
        room = "0123456789abcdef0123456789abcdef"
        bwords = "castle = a big old house for a king\ntower = a tall building\nbridge = it goes over a river\nmarket = you buy food here\nriver = water that flows\nforest = lots of trees\ngarden = flowers grow here\npalace = a queen lives here\nvillage = a small town\nharbour = boats stay here"
        gs = [{"id":"ty1", "type":"typeit", "title":"Type", "block":"the past of go = went\nthe past of see = saw", "options":{}},
              {"id":"sp1", "type":"spelling", "title":"Spell", "block":"cat\ndog", "options":{"feedback":"end"}},
              {"id":"bg1", "type":"bingo", "title":"Bingo", "block":bwords, "options":{"size":3, "call":"definition", "claim":False, "lines":1, "show":"student", "self":True}},
              {"id":"wh1", "type":"wheel", "title":"Wheel", "block":"one\ntwo\nthree", "options":{}}]
        ctx, t, errs = fresh([mkpack("lily-lp9", gs)])   # homework link: no live room
        go_lesson(t, "Lily · LP9"); t.wait_for_timeout(300)
        if t.evaluate("__T.UI.view") == "sheet": t.click("[data-a=nav-games]"); t.wait_for_timeout(300)
        menu_click(t, "[data-a=slink][data-g=ty1]"); t.wait_for_selector("#slinkUrl"); hw = t.input_value("#slinkUrl"); t.click("[data-a=slink-close]")
        # homework link: Type the Answer
        h = student(ctx, hw, errs); h.wait_for_selector("[data-a=s-start]"); h.click("[data-a=s-start]"); h.wait_for_selector("#tyIn")
        check(h.locator("[data-a=settings]").count() == 0, "homework Type the Answer: no ⚙ (nothing for the student in it)")
        h.fill("#tyIn", "goed"); h.click("[data-a=ty-check]"); h.wait_for_timeout(200)
        check("Not quite" in h.inner_text("main") and h.locator("[data-a=ty-accept]").count() == 0, "homework: no Accept it anyway after a wrong answer")
        h.close(); ctx.close()
        ctx, t, errs = fresh([mkpack("lily-lp9", gs, liveRoom=room)])
        go_lesson(t, "Lily · LP9"); t.wait_for_timeout(300)
        if t.evaluate("__T.UI.view") == "sheet": t.click("[data-a=nav-games]"); t.wait_for_timeout(300)
        t.click("#clsBar [data-a=clink]"); t.wait_for_selector("#slinkUrl"); url = t.input_value("#slinkUrl"); t.click("[data-a=clink-close]")
        s = student(ctx, url, errs); s.wait_for_timeout(900)
        # class link: Type the Answer, wrong answer → the teacher's screen has Accept, the student's doesn't
        t.click("[data-a=play][data-g=ty1]"); s.wait_for_selector("#tyIn", timeout=6000)
        s.fill("#tyIn", "goed"); s.click("[data-a=ty-check]"); t.wait_for_timeout(800)
        check(s.locator("[data-a=ty-accept]").count() == 0, "class link: no Accept it anyway on the student's screen")
        check(t.locator("[data-a=ty-accept]").count() == 1, "class link: the teacher's screen still has it")
        check(s.locator("[data-a=settings]").count() == 0, "class link: no empty ⚙ on the student's screen")
        # Spelling Test review: the marks can't be flipped on the student's screen
        t.click("[data-a=lesson]"); t.wait_for_timeout(300); t.click("[data-a=play][data-g=sp1]"); s.wait_for_selector("#spIn", timeout=6000)
        s.fill("#spIn", "cat"); s.keyboard.press("Enter"); s.wait_for_timeout(1100); s.fill("#spIn", "dgo"); s.keyboard.press("Enter"); s.wait_for_timeout(800)
        check(s.locator(".sprow").count() == 2 and s.locator("[data-a=sp-flip]").count() == 0, "Spelling review: the student sees the marks, can't flip them (%d rows, %d flips)" % (s.locator(".sprow").count(), s.locator("[data-a=sp-flip]").count()))
        check(t.locator("[data-a=sp-flip]").count() == 2, "the teacher can")
        # Bingo live: Next call stays for students; Show the word, Keep going, Finish don't
        t.click("[data-a=lesson]"); t.wait_for_timeout(300); t.click("[data-a=play][data-g=bg1]"); s.wait_for_selector("[data-a=bg-next]", timeout=6000)
        s.click("[data-a=bg-next]"); s.wait_for_timeout(700)
        check(st(s)["calls"] == 1 and st(t)["calls"] == 1, "a student can press Next call (both screens: 1 call)")
        check(t.locator("[data-a=bg-reveal]").count() == 1 and s.locator("[data-a=bg-reveal]").count() == 0, "Show the word: teacher only")
        for pg in (t, s): pg.evaluate("() => { __T.UI.run.st.banner = { k:0, kind:'line' }; __T.render(); }")
        check(t.locator(".overlay [data-a=bg-keep]").count() == 1 and s.locator(".overlay [data-a=bg-keep], .overlay [data-a=finish]").count() == 0, "Bingo! banner: Keep going / Finish on the teacher's screen only")
        for pg in (t, s): pg.evaluate("() => { __T.UI.run.st.banner = null; __T.render(); }")
        # Wheel: Or choose one is the teacher's
        t.click("[data-a=lesson]"); t.wait_for_timeout(300); t.click("[data-a=play][data-g=wh1]"); s.wait_for_selector("[data-a=wh-spin]", timeout=6000)
        check(s.locator("[data-a=wh-pick]").count() == 0, "Wheel: no Or choose one on the student's screen")
        check(not errs, "no page errors %s" % errs[:2]); ctx.close()
        print("== Wheel: leaving mid-spin")
        ctx, t, errs = fresh([mkpack("lily-lp9", [gs[3], gs[0]])])
        play(t, "wh1"); t.click("[data-a=wh-spin]"); t.wait_for_timeout(300); t.click("[data-a=lesson]"); t.wait_for_timeout(300)
        t.evaluate("document.querySelector('#app > main, #app > *:last-child').__mark = 1")
        t.wait_for_timeout(4300)
        check(t.evaluate("!!document.querySelector('#app > main, #app > *:last-child').__mark"), "the spin ending after ‹ doesn't redraw the lesson page")
        t.click("[data-a=play-resume][data-k='lily-lp9|wh1'], [data-a=play][data-g=wh1]"); t.wait_for_timeout(600)
        check(not st(t).get("spinning") and "Spinning" not in t.inner_text("main"), "back in the game: the spin has landed, not stuck on Spinning…")
        check(not errs, "no page errors %s" % errs[:2]); ctx.close()

    # ---- Switching tabs (Google Meet mid-lesson): no Paused pop-up, the clock stops quietly; no full refresh after a short switch;
    #      the Crossword editor's preview waits for a pause in typing
    if on("tab"):
        print("== tab switch")
        HIDE = "h => { Object.defineProperty(document, 'hidden', {value:h, configurable:true}); Object.defineProperty(document, 'visibilityState', {value: h ? 'hidden' : 'visible', configurable:true}); document.dispatchEvent(new Event('visibilitychange')); }"
        ctx = b.new_context(viewport={"width":1180, "height":820}, has_touch=True); errs = []
        t = ctx.new_page(); t.on("pageerror", lambda e: errs.append(str(e)))
        t.add_init_script("window.__MOCK = %s;" % json.dumps({"db":seed_db([mkpack("lily-lp9", [{"id":"hm1", "type":"hangman", "title":"Hangman", "block":"castle = a big house\nbridge = over a river", "options":{}},
            {"id":"cw1", "type":"cross", "title":"Crossword", "block":"a room where you cook = kitchen\nyou sit on it = chair", "options":{}}])]), "session":{"user":{"email":"t@x"}}}))
        t.clock.install(); route(t); t.goto("https://sltimms90.github.io/lesson-games/app/"); t.clock.run_for(1000)
        play(t, "hm1"); t.clock.run_for(5000)
        a0 = t.evaluate("(r => r.act + (r.paused || r.away ? 0 : Date.now() - r.resumedAt))(__T.UI.run)")
        n0 = t.evaluate("__MOCK.log.filter(x => x.indexOf('select') === 0).length")
        t.evaluate(HIDE, True); t.clock.run_for(20000); t.evaluate(HIDE, False); t.clock.run_for(500); t.wait_for_timeout(200)
        check(t.locator(".pausebox").count() == 0 and not st(t).get("paused") and not t.evaluate("__T.UI.run.paused"), "back from another tab: no Paused pop-up, the game is as it was")
        a1 = t.evaluate("(r => r.act + (r.paused || r.away ? 0 : Date.now() - r.resumedAt))(__T.UI.run)")
        check(a1 - a0 < 2000, "the 20 s away weren't counted on the game clock (%d ms)" % (a1 - a0))
        n1 = t.evaluate("__MOCK.log.filter(x => x.indexOf('select') === 0).length")
        check(n1 == n0, "a short switch with Realtime connected doesn't reload every table (%d selects)" % (n1 - n0))
        t.clock.run_for(31000)
        t.evaluate(HIDE, True); t.clock.run_for(1000); t.evaluate(HIDE, False); t.clock.run_for(500); t.wait_for_timeout(200)
        n2 = t.evaluate("__MOCK.log.filter(x => x.indexOf('select') === 0).length")
        check(n2 > n1, "after 30 s it refreshes again (%d selects)" % (n2 - n1))
        t.click("[data-a=pause]"); t.clock.run_for(300)
        check(t.locator(".pausebox").count() == 1, "❚❚ still shows the Paused screen")
        t.click("[data-a=resume-run]"); t.clock.run_for(300)
        # Crossword editor: the layout preview isn't rebuilt on every keystroke
        t.click("[data-a=lesson]"); t.clock.run_for(500); menu_click(t, "[data-a=editgame][data-g=cw1]"); t.clock.run_for(500)
        c0 = t.inner_text("#cwCount")
        t.click("#gBlock"); t.keyboard.press("End"); t.keyboard.press("Control+End"); t.keyboard.type("\nopposite of thin = thick")
        c1 = t.inner_text("#cwCount")
        t.clock.run_for(300); c2 = t.inner_text("#cwCount")
        check(c1 == c0 and c2 != c0 and "3 words" in c2, "the word count / layout updates 250 ms after typing stops (%r → %r → %r)" % (c0, c1, c2))
        check(not errs, "no page errors %s" % errs[:2]); ctx.close()

    # ---- Signing out on Sam's iPad (guests use it): this device's plan copies, screen state and last email go
    if on("out"):
        print("== sign-out clears this device")
        ctx, t, errs = fresh([mkpack("lily-lp9", [{"id":"hm1", "type":"hangman", "title":"Hangman", "block":"castle = a big house", "options":{}}])])
        play(t, "hm1")
        t.evaluate("() => { localStorage.setItem('lessonGames.plan.doc123', JSON.stringify({html:'<p>LP plan</p>'})); localStorage.setItem('lessonGames.lastEmail', JSON.stringify('t@x')); localStorage.setItem('lessonGames.keep', '1'); }")
        check(t.evaluate("localStorage.getItem('lessonGames.ui.v2')") is not None, "the screen state is on this device while signed in")
        t.evaluate("__T.SB.auth.signOut()"); t.wait_for_timeout(400)
        left = t.evaluate("Object.keys(localStorage).filter(k => /^lessonGames\\.(plan\\.|ui\\.v2$|lastEmail$)/.test(k))")
        ui = t.evaluate("localStorage.getItem('lessonGames.ui.v2')")
        check(not left or (left == ["lessonGames.ui.v2"] and "castle" not in ui and "hm1" not in ui), "after sign-out: no plan copies, screen state or last email left %s %s" % (left, (ui or "")[:80]))
        check(t.evaluate("localStorage.getItem('lessonGames.keep')") == "1", "other keys stay")
        check(t.locator("#sbEmail").count() == 1 and t.input_value("#sbEmail") == "", "the sign-in box doesn't offer the last email")
        check(not errs, "no page errors %s" % errs[:2]); ctx.close()

    # ---- UI: ⚙ order (game controls and Undo first, the Looks folded at the bottom); CSS variables all defined; the newer
    #      games' colours themed in the dark Looks
    if on("ui"):
        print("== UI fixes")
        css = re.findall(r"<style>(.*?)</style>", lg.APP, re.S)[0]
        used = set(re.findall(r"var\((--[a-zA-Z0-9-]+)\)", css)); defined = set(re.findall(r"(--[a-zA-Z0-9-]+)\s*:", css))
        js = re.findall(r"<script>(.*?)</script>", lg.APP, re.S)[0]; defined |= set(re.findall(r"setProperty\(\s*[\"'](--[a-zA-Z0-9-]+)", js)) | set(re.findall(r"(--[a-zA-Z0-9-]+):", js))
        check(not (used - defined), "every CSS variable the style uses is defined %s" % sorted(used - defined))
        NEW = ["cards", "typeit", "match", "whack", "cross", "snakes", "hilo", "typhoon", "battleships", "td", "build", "spot", "odd", "dice", "phon", "listen"]
        ctx, t, errs = fresh([mkpack("lily-lp9", [{"id":"bs1", "type":"battleships", "title":"Battleships", "block":"", "options":{"size":8, "fleet":"4, 3, 3, 2"}}])])
        go_lesson(t, "Lily · LP9"); t.wait_for_timeout(300)
        CONTRAST = """([look, names]) => { document.documentElement.setAttribute('data-look', look);
          const cs = getComputedStyle(document.documentElement), hex = v => { v = v.trim(); const m = /^#([0-9a-f]{6})$/i.exec(v); return m ? [0, 2, 4].map(i => parseInt(m[1].slice(i, i + 2), 16) / 255) : null; };
          const L = c => { const f = x => x <= .03928 ? x / 12.92 : Math.pow((x + .055) / 1.055, 2.4); const [r, g, b] = c.map(f); return .2126 * r + .7152 * g + .0722 * b; };
          const bg = hex(cs.getPropertyValue('--surface')), out = {};
          names.forEach(n => { const c = hex(cs.getPropertyValue('--c-' + n)); const a = L(c), b = L(bg); out[n] = Math.round(100 * (Math.max(a, b) + .05) / (Math.min(a, b) + .05)) / 100; });
          return out; }"""
        for look in ("chalk", "bats", "pumpkins"):
            cr = t.evaluate(CONTRAST, [look, NEW])
            low = {k: v for k, v in cr.items() if v < 3}
            check(not low, "%s: the newer games' colours stand out on its dark background (contrast ≥ 3) %s" % (look, low))
        t.evaluate("document.documentElement.removeAttribute('data-look')")
        play(t, "bs1"); t.click("[data-a=bs-random]"); t.click("[data-a=bs-ready]"); t.click("[data-a=bs-srand]"); t.wait_for_timeout(300)
        t.click("header [data-a=settings]"); t.wait_for_timeout(200)
        order = t.evaluate("[...document.querySelectorAll('.setpop [data-a]')].map(e => e.dataset.a)")
        first_look = order.index("set-look") if "set-look" in order else 99
        check(order.index("bs-peek") < first_look and order.index("undo") < first_look, "⚙: Show outlines and Undo come before the Looks %s" % order[:4])
        vis = t.evaluate("[...document.querySelectorAll('.setpop [data-a=set-look]')].filter(e => e.checkVisibility()).length")
        check(vis == 0 and t.locator(".setpop details.lookset").count() == 1, "⚙: the Look buttons are folded in one row at the bottom (%d showing)" % vis)
        t.click(".setpop details.lookset > summary"); t.wait_for_timeout(100)
        check(t.evaluate("[...document.querySelectorAll('.setpop [data-a=set-look]')].filter(e => e.checkVisibility()).length") == t.evaluate("document.querySelectorAll('.setpop [data-a=set-look]').length") >= 7, "opening it shows every choice (Usual + the Looks)")
        check(not errs, "no page errors %s" % errs[:2]); ctx.close()

    b.close()
done()
