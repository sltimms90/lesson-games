"""1 Jan 2027: slides one line per tap. A skill's turn line by line, then its tip; a topic's story sentence by sentence; Show the
rest (all of the slide's own, before the edge rows). Every step there and back on her screen, his preview and the taps left.
Uses slides.py's set-up (its lesson, its helpers)."""
import os
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "slides.py"), encoding="utf-8").read()
exec(SRC[SRC.index("import json"):SRC.index("with sync_playwright() as p:")])
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"]); errs = []
    # ---------------- one line per tap (1 Jan 2027): skill, topic, Show the rest ----------------
    L = ["He gets attacked.", "He loses something he has, and then he asks again.", "Ultimatum.", "He waits."]; EG = {"real":"EDGE one", "test":"EDGE two"}
    SKS = [(n, y, tip) for n in (1, 3, 4) for y in (True, False) for tip in (True, False)]
    SK = [dict({"id":"k%d" % i, "layout":"skill", "title":"Ask %d" % i, "turn":L[:n]}, **dict({"why":"What happens if he says no?"} if y else {}, **({"tip":"TIP now you."} if tip else {}))) for i, (n, y, tip) in enumerate(SKS)]
    ST = ["Long ago there were canals.", "People went by boat.", "Then came a road.", "Today few boats are left."]
    TP = [dict({"id":"p%d" % i, "layout":"topic", "title":"Topic %d" % i, "story":ST, "edge":EG}, **x) for i, x in enumerate((
        {"img":{"url":"https://pics.example.org/ok.jpg"}, "ask":"ASK what?"}, {"clip":{"url":"https://youtu.be/jNQXAC9IVRw"}, "ask":"ASK what?"}, {"img":{"url":"https://pics.example.org/dead.jpg"}, "ask":"ASK what?"}, {"ask":"ASK what?"}, {}, {"img":{"url":"https://pics.example.org/ok.jpg"}}))]
    OD = [{"id":"o1", "layout":"skill", "title":"Only a tip", "tip":"TIP alone"}, {"id":"o2", "layout":"skill", "title":"Only a why", "why":"WHY alone", "edge":EG}, {"id":"o3", "layout":"skill", "title":"Why and tip", "why":"WHY", "tip":"TIP"}]
    G = dict(S1, id="gr", edge=EG)
    ctx = b.new_context(viewport={"width":390, "height":844}); t = pics(teacher(ctx, seed_db([dict(MIA, slides=SK + TP + OD + [G, S2, S4])]), errs)); lesson(t); url = class_url(t); s = pics(student(ctx, url, errs)); s.set_viewport_size({"width":1180, "height":820}); peers(t, 1); ev(t, REC)
    FS = "getComputedStyle(document.querySelector('.sw')).fontSize"; left = lambda: (re.match(r"(\d+) tap", t.inner_text("#slLeft")) or [0, 0])[1]; rest = lambda: t.locator(".sw-nav [data-a=sw-rest]").count()
    def tap(q): ev(t, "q => document.querySelector(q).click()", q); t.wait_for_timeout(40)   # the button's own handler; a real click takes 2 s here with two pages open (real ones: slides.py)
    def walk(sid, steps, lines):
        """steps[k]: how many of `lines` are up at tap k. Her screen, his preview, the taps left, the text size and the place of the title, there and back."""
        bad = []; sz = set()
        for k, n in list(enumerate(steps)) + [(k, steps[k]) for k in range(len(steps) - 2, -1, -1)]:
            if not wait(s, sid, k): bad.append("step %d not reached" % k); break
            x = seen(s); up = [l for l in lines if l in x]
            if up != lines[:n]: bad.append((k, up))
            if re.sub(r"\s+", "", x) != re.sub(r"\s+", "", seen(t)).replace("▶video", ""): bad.append("preview %d" % k)
            if int(left()) != len(steps) - 1 - k: bad.append("taps left %s at %d" % (left(), k))
            if n: sz.add(str(ev(s, "[%s, Math.round(document.querySelector('.sw-h').getBoundingClientRect().top)]" % FS)))
            if len([j for j in bad if "reached" in str(j)]): break
            up_again = getattr(walk, "back", False)
            if not up_again and k < len(steps) - 1: tap("[data-a=sw-next]")
            elif k or up_again:
                walk.back = True
                if k: tap("[data-a=sw-back]"); t.wait_for_timeout(60)
        walk.back = False
        return bad + ([] if len(sz) < 2 else ["text size or place changes %s" % sz])
    for i, (n, y, tip) in enumerate(SKS):
        tap("#slSec [data-id=k%d]" % i); wait(s, "k%d" % i, 0); b0 = s.locator(".sw-turn").count(); ln = (["What happens if"] if y else []) + L[:n] + (["TIP now"] if tip else [])
        r = walk("k%d" % i, list(range(1, len(ln) + 1)), ln); check(not r and b0 == (0 if y else 1), "skill, %d line%s%s%s: one per tap, Back undoes one, same size and place, %s %s" % (n, "s" * (n > 1), ", with why" * y, ", with tip" * tip, "no bubble before its first line" if y else "the first line there on opening", r))
        tap("header [data-a=sw-close]"); t.wait_for_timeout(120)
    for i, what in enumerate(("a picture", "a clip", "a dead picture link", "a question only", "the story alone", "a picture and no question")):
        tap("#slSec [data-id=p%d]" % i); wait(s, "p%d" % i, 0); t.wait_for_timeout(250); x = seen(s)
        ok = {0:s.locator(".sw-pic img").count() == 1 and "ASK" in x, 1:s.locator(".sw iframe").count() == 1 and "ASK" in x, 2:s.locator(".sw-pic").count() == 0 and "ASK" in x, 3:"ASK" in x, 4:ST[0] in x, 5:s.locator(".sw-pic img").count() == 1}[i]
        seq = list(range(1, 5)) + [0, 0] if i == 4 else list(range(0, 5)) + [0, 0]; r = walk("p%d" % i, seq, ST)
        check(ok and not r, "topic with %s: opens with it, then one sentence per tap, the edge rows after %s" % (what, r))
        if i == 1: tap("[data-a=sw-next]"); wait(s, "p1", 1); check(s.locator("iframe").count() == 0, "the clip is gone (and silent) once the story takes its place")
        tap("header [data-a=sw-close]"); t.wait_for_timeout(120)
    for sid, txt, n in (("o1", "TIP alone", 0), ("o2", "WHY alone", 2), ("o3", "WHY", 1)):
        tap("#slSec [data-id=%s]" % sid); wait(s, sid, 0); check(txt in seen(s) and int(left()) == n and rest() == (1 if sid == "o3" else 0), "%s: never only a title, %d taps left" % (sid, n)); tap("header [data-a=sw-close]"); t.wait_for_timeout(120)
    # Show the rest
    for sid, own, total, has, no in (("k4", 4, 4, "Ultimatum", "EDGE") , ("p0", 4, 6, "Today few", "EDGE"), ("gr", 5, 7, "教練", "EDGE")):
        tap("#slSec [data-id=%s]" % sid); wait(s, sid, 0); own = ev(t, "i => __T.slBeats(__T.slPub(__T.getPack('mia-lp9').slides.find(x => x.id === i))).filter(b => !b.startsWith('edge-')).length", sid)
        r0 = rest(); tap("[data-a=sw-rest]"); ok = wait(s, sid, own); x = seen(s); r1 = rest(); check(r0 == 1 and ok and has in x and no not in x and r1 == 0, "Show the rest on %s: all of its own, no edge row yet, then the button goes (step %d)" % (sid, own))
        if sid != "k4": tap("[data-a=sw-next]"); wait(s, sid, own + 1); check("EDGE one" in seen(s) and "EDGE two" not in seen(s) and rest() == 0, "…the edge rows keep their own taps")
        else:
            tap("[data-a=sw-back]"); wait(s, sid, own - 1); check(rest() == 1, "…Back: it is offered again")
        tap("header [data-a=sw-close]"); t.wait_for_timeout(120)
    for sid in ("s2", "s4"): tap("#slSec [data-id=%s]" % sid); wait(s, sid, 0); check(rest() == 0 and "All of this" in t.inner_text("#slLeft"), "%s has nothing hidden: no button" % sid); tap("header [data-a=sw-close]"); t.wait_for_timeout(120)
    # part-way: a reload, a late screen, Back from the next slide, carry on
    tap("#slSec [data-id=k5]"); wait(s, "k5", 0); tap("[data-a=sw-next]"); s.reload(); check(wait(s, "k5", 1, 6000) and L[0] in seen(s) and L[1] not in seen(s), "she reloads part-way through a turn: the same lines"); peers(t, 1)
    s2 = pics(student(ctx, url, errs)); check(wait(s2, "k5", 1, 6000) and L[0] in seen(s2) and L[1] not in seen(s2), "a screen that joins then gets the same lines"); s2.goto('about:blank'); s2.close(); check(peers(t, 1), 'that screen leaves')
    pick(t, "p1"); wait(s, "p1", 0); tap("[data-a=sw-back]"); check(wait(s, "p0", 6) and "EDGE two" in seen(s), "Back from the next slide: the end of this one"); pick(t, "k4"); wait(s, "k4", 0); [tap("[data-a=sw-next]") for _ in range(2)]; wait(s, "k4", 2)
    tap("header [data-a=sw-close]"); gone(s, "sready"); tap("#slSec [data-id=k4]"); wait(s, "k4", 0); check("Carry on from tap 2 of 4" in t.inner_text(".sw-was"), "opened again: carry on from tap 2 of 4"); tap("[data-a=sw-was]"); check(wait(s, "k4", 2), "…and it does")
    # full screen on the iPad: only behind the lines
    s.goto('about:blank'); s.close(); check(peers(t, 0), 'she leaves'); tap("header [data-a=sw-close]"); t.set_viewport_size({"width":1180, "height":820}); tap("#slSec [data-id=k4]"); t.wait_for_selector("#slStage"); check(t.locator("[data-a=sw-rest]").count() == 0, "full screen: nothing on the slide itself")
    tap("[data-a=sw-peek]"); check(t.locator(".sw-peek [data-a=sw-rest]").count() == 1, "…Show the rest is with his lines, behind ⋯"); tap(".sw-peek [data-a=sw-rest]"); check(view(t) == ["show", "k4", 4] and t.locator("[data-a=sw-rest]").count() == 0 and "TIP now" in seen(t), "…and brings all of it")
    ctx.close()
    check(not errs, "no page errors %s" % errs[:3]); b.close()
done()
