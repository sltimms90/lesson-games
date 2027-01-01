"""1 Jan 2027: parts of a presentation. Next stops at the end of a part (1A, then 1C, then 3B) and only a button of its own goes on,
on the remote and in full screen; slides of one part follow on. The preview is what the next tap brings, checked against what it
then brings. The lesson page has one Presentation entry, shut at first, its slides grouped by part. Uses slides.py's set-up."""
import os
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "slides.py"), encoding="utf-8").read()
SRC = SRC.replace('"var FOLD = { slAll:true };"', '"var FOLD = {};"')
exec(SRC[SRC.index("import json"):SRC.index("with sync_playwright() as p:")])
def sl(i, part, title, **k): return dict({"id":i, "layout":"topic", "title":title, "say":["SAYSECRET"], "ask":"ASK %s?" % i, "story":["%s one." % i, "%s two." % i]}, **dict({"part":part} if part else {}, **k))
DECK = [sl("a", "1A", "The town with no houses"), sl("c", "1C", "Sell it to me"), sl("d", "3B", "Four phrases"), sl("e", "3B", "Four more")]
def line(label, sid): return {"type":"cue", "label":label, "slide":sid}
def sheet(*ls): return dict(SHEET, blocks=[{"label":"1 Spine", "mins":20, "lines":list(ls)}])
RS = sheet(line("1A The town with no houses", "a"), {"type":"cue", "label":"1B Six Key Words"}, line("1C · Sell it", "c"), line("3B Four new phrases", "d"))
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"]); errs = []
    ctx = b.new_context(viewport={"width":390, "height":844}); t = pics(teacher(ctx, seed_db([dict(MIA, slides=DECK, runsheet=RS), PLAIN]), errs)); lesson(t)
    flat = lambda x: re.sub(r"\s+", " ", x).strip(); nav = lambda: flat(t.inner_text(".sw-left")); part = lambda: t.locator("[data-a=sw-part]")
    # ---- the lesson page: one entry
    sec = flat(t.inner_text("#slSec")); check(sec == "Presentation 4 slides Present Choose a slide" and t.locator("#slSec .item:visible").count() == 0 and "Show it" not in t.inner_text("#app"), "one entry, one button, its slides folded away: %r" % sec)
    t.screenshot(path=SHOTS + "/parts-entry.png"); t.click("#slAll > summary"); t.wait_for_timeout(100)
    check([flat(x) for x in t.locator("#slSec li").all_inner_texts()] == ["1A · The town with no houses", "The town with no houses Topic", "1C · Sell it", "Sell it to me Topic", "3B · Four new phrases", "Four phrases Topic", "Four more Topic"], "opened out: the slides under their parts"); t.screenshot(path=SHOTS + "/parts-open.png")
    url = class_url(t); check(t.locator("#slSec .item:visible").count() == 4, "it stays open while he works on the page")
    s = pics(student(ctx, url, errs)); s.set_viewport_size({"width":1180, "height":820}); peers(t, 1)
    t.click("#slSec [data-a=sw-start]"); check(wait(s, "a", 0), "Present starts at the first slide")
    # ---- the preview is what the tap brings; the stop
    same = lambda a, c: re.sub(r"\s+", "", a) == re.sub(r"\s+", "", c)
    now = lambda: flat(t.inner_text(".sw-now")); check(now() == "1A · The town with no houses" and nav().startswith("2 taps left Next stops here. Then 1C · Sell it"), "from the first tap: the part he is on and the one after, by number and name: %r / %r" % (now(), nav()))
    for k in range(2):
        m = t.inner_text(".sw-mini"); w = flat(t.inner_text("#slAfter > p")); nxt(t); wait(s, "a", k + 1); check(same(m, seen(s)) and w == "Your next tap a %s. Only you see this" % ("one", "two")[k], "tap %d brings what the preview showed: %s" % (k + 1, w))
    check(t.locator("[data-a=sw-next]").is_disabled() and nav() == "Part 1A is finished Next part: 1C · Sell it Go to 1C" and "Not yet. Next part: 1C · Sell it" in t.inner_text("#slAfter"), "the end of 1A: Next is off, a button names 1C, the preview says not yet: %r" % nav())
    t.screenshot(path=SHOTS + "/parts-stop.png")
    for k in ("ArrowRight", "PageDown", " "): t.keyboard.press(k)
    r = ev(t, "() => { const q = document.querySelector('[data-a=sw-next]').getBoundingClientRect(); return [q.x + q.width / 2, q.y + q.height / 2]; }")
    [t.mouse.click(*r) for _ in range(5)]
    s.wait_for_timeout(300); check(view(s) == ["show", "a", 2] and view(t) == ["show", "a", 2], "five more taps where Next is, and the keys: her screen stays")
    h = ev(t, "() => { const g = q => document.querySelector(q).getBoundingClientRect(), a = g('[data-a=sw-part]'), n = g('[data-a=sw-next]'); return [a.height >= 44, a.bottom <= n.top || a.right <= n.left, document.documentElement.scrollWidth <= innerWidth]; }"); check(h == [True] * 3, "the button is big enough and clear of Next %s" % h)
    t.click("[data-a=sw-back]"); wait(s, "a", 1); check(part().count() == 0 and "1 tap left" in nav(), "Back: the stop goes")
    ev(t, "() => { document.querySelector('[data-a=sw-rest]').click(); document.querySelector('[data-a=sw-part]').click(); }"); s.wait_for_timeout(200); check(view(s) == ["show", "a", 2], "a double tap on Show the rest doesn't run on into 1C")
    t.wait_for_timeout(450); part().click(); check(wait(s, "c", 0) and nav().startswith("2 taps left Next stops here. Then 3B · Four new phrases") and now() == "1C · Sell it", "Go to 1C opens it: %r" % nav())
    t.click("[data-a=sw-back]"); check(wait(s, "a", 2), "Back undoes that too"); t.wait_for_timeout(450); part().click(); wait(s, "c", 0); nxt(t, 2); [t.mouse.click(*r) for _ in range(3)]; s.wait_for_timeout(200); check(view(s) == ["show", "c", 2], "1C stops at its end")
    t.wait_for_timeout(450); part().click(); wait(s, "d", 0); nxt(t, 2); wait(s, "d", 2); check(part().count() == 0 and "All of this slide is showing Next slide, still 3B: Four more" == nav() and "Your next tap: a new slide" in t.inner_text("#slAfter"), "inside 3B nothing stops: %r" % nav())
    m = t.inner_text(".sw-mini"); nxt(t); check(wait(s, "e", 0) and same(m, seen(s)), "…Next goes on to its second slide, as the preview showed"); nxt(t, 2); wait(s, "e", 2)
    check(part().count() == 0 and nav() == "Part 3B is finished Last slide" and t.locator("#slAfter").count() == 0, "the end of the last part: nothing more %r" % nav()); check(not clean(s) and "1C" not in s.inner_text("body"), "no part or line of his on her page")
    t.click("header [data-a=sw-to][data-v=sheet]"); t.click("[data-a=nav-games]"); t.wait_for_timeout(200); check("Back to slide" in t.inner_text("#slSec") and "all shown" in t.inner_text("#slSec"), "the slide still up: the entry goes back to it"); t.click("#slSec [data-a=sw-return]"); check(wait(t, "e", 2), "…where it was")
    t.click("header [data-a=sw-close]"); t.wait_for_timeout(200); check("Present again" in t.inner_text("#slSec"), "all shown: Present again"); ctx.close()
    # ---- carrying on later in the lesson
    ctx = b.new_context(viewport={"width":390, "height":844}); t = pics(teacher(ctx, seed_db([dict(MIA, slides=DECK, runsheet=RS)]), errs)); lesson(t); t.click("[data-a=sw-start]"); t.wait_for_selector("#slStage"); t.keyboard.press("Escape"); t.wait_for_timeout(200)
    check("1 shown" in t.inner_text("#slSec") and t.inner_text("[data-a=sw-start]") == "Carry on: 1C", "after 1A the button carries on with 1C"); t.click("[data-a=sw-start]"); check(wait(t, "c", 0), "…and does"); ctx.close()
    # ---- full screen: the right half stops too; a button, with nothing of his on it
    for w, h in ((1180, 820), (390, 844)):
        ctx = b.new_context(viewport={"width":w, "height":h}); t = pics(teacher(ctx, seed_db([dict(MIA, slides=DECK, runsheet=RS)]), errs)); lesson(t); t.click("[data-a=sw-start]"); t.wait_for_selector("#slStage")
        for _ in range(6): t.mouse.click(w * .8, h * .5); t.wait_for_timeout(40)
        t.keyboard.press("ArrowRight"); c = t.inner_text(".sw-chip"); check(view(t) == ["show", "a", 2] and c == "End of this part · Next part" and "SAYSECRET" not in t.inner_text("body") and "Sell it" not in t.inner_text("body"), "%dx%d full screen: taps and keys stop at the end of 1A, one button: %r" % (w, h, c))
        t.screenshot(path=SHOTS + "/parts-full-%d.png" % w); g = ev(t, "() => { const q = document.querySelector('.sw-chip').getBoundingClientRect(), e = document.querySelector('.sw-eye').getBoundingClientRect(); return [q.height >= 44, q.left >= 0, q.right < e.left, [...document.querySelectorAll('.sw-in *')].every(x => x.getBoundingClientRect().bottom <= q.top + 1)]; }"); check(g == [True] * 4, "…clear of the slide and the ⋯ button %s" % g)
        t.click("[data-a=sw-peek]"); check("Part 1A is finished" in t.inner_text(".sw-peek") and t.locator(".sw-peek [data-a=sw-part]").inner_text() == "Go to 1C", "the ⋯ panel names the part"); t.click("[data-a=sw-peek]"); t.wait_for_timeout(450); t.click(".sw-chip"); check(wait(t, "c", 0) and t.locator(".sw-chip").count() == 0, "the button opens 1C"); ctx.close()
    # ---- where the part comes from
    ctx = b.new_context(viewport={"width":390, "height":844}); t = pics(teacher(ctx, seed_db([MIA]), errs)); lesson(t)
    def heads(slides, rs):
        ev(t, "([a, r]) => { const p = __T.getPack('mia-lp9'); p.slides = a; p.runsheet = r; }", [slides, rs]); t.click("[data-a=home]"); lesson(t); return [flat(x) for x in t.locator("#slSec .sw-part").all_text_contents()]
    no = [dict(x) for x in DECK]; [x.pop("part") for x in no]
    check(heads(no, None) == [], "no parts anywhere: no headings"); t.click("[data-a=sw-start]"); t.wait_for_selector("#slStage"); [t.keyboard.press("ArrowRight") for _ in range(3)]; check(view(t) == ["show", "c", 0], "…and no stops"); t.keyboard.press("Escape")
    check(heads(no, sheet(line("1A The town", "a"), line("1C Sell it", "c"), line("3B Four", "d"))) == ["1A · The town", "1C · Sell it", "3B · Four"], "no part on the slides: the run sheet line that shows each says it; one it doesn't name goes with the slide before")
    check(heads([dict(DECK[0], part=" 1a · warm-up"), dict(DECK[1], part="1 A"), dict(DECK[2], part="Ending <b>x</b>"), dict(DECK[3], part=5)], None) == ["1A · The town with no houses", "Ending <b>x</b>", "Part 5"], "1a, 1 A and 1A are one part; other words stand as text")
    check(heads(DECK, sheet(line("Hello", "a"), line("", "c"), {"type":"cue", "slide":"d"})) == ["1A · The town with no houses", "1C · Sell it to me", "3B · Four phrases"], "no name in the run sheet: the title of the part's first slide"); ctx.close()
    check(not errs, "no page errors %s" % errs[:4]); b.close()
done()
