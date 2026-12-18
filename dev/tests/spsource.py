"""Spelling test as a word source in the game picker (18 Dec brief, part 3).
A lesson with a 12-word bank and a 6-word Spelling Test: Words from has "Spelling test (6)" (the test's words, in its order,
"colour / color" kept), pre-selected for the Spelling tile's Hangman / Anagrams / Type the answer; the Spelling test mode and
other games keep today's words. After the test is played with 2 ✗ and one mark changed to ✓: "Spelling test: missed (1)".
Hangman takes a test word's clue from the lesson's word bank, and none otherwise. Two tests: one entry each, by title.
A lesson with no test: no such source."""
import json
import lg
lg.APP = lg.APP.replace("window.__T={", "window.__T={set spSub(v){SP_SUB=v},", 1)
from lg import *
bank = "\n".join(["castle | a big old building where a king lives", "bridge", "garden", "colour", "forest | lots of trees together", "island",
                  "kitchen | you cook here", "bedroom", "window", "school", "pencil", "rubber"])
test = "island\ncastle\ncolour / color\nbridge\nforest\ngarden"
TW = ["island", "castle", "colour / color", "bridge", "forest", "garden"]
p1 = {"id":"amy-lp4", "student":"Amy Lee", "lp":4, "title":"Amy · LP4", "date":"2026-12-18", "updatedAt":"x", "bank":bank,
      "games":[{"id":"t1", "type":"spelling", "title":"LP4 Spelling", "block":test, "options":{"feedback":"end"}}]}
p2 = {"id":"amy-lp5", "student":"Amy Lee", "lp":5, "title":"Amy · LP5", "date":"2026-12-19", "updatedAt":"x", "bank":bank,
      "games":[{"id":"h1", "type":"hangman", "title":"Hangman", "block":"castle\nbridge\ngarden"}]}
p3 = {"id":"amy-lp6", "student":"Amy Lee", "lp":6, "title":"Amy · LP6", "date":"2026-12-20", "updatedAt":"x", "bank":bank,
      "games":[{"id":"t1", "type":"spelling", "title":"Monday test", "block":"castle\nbridge\ngarden", "options":{}},
               {"id":"t2", "type":"spelling", "title":"Friday test", "block":"island\nforest\nkitchen\nwindow", "options":{}}]}
def ev(pg, js, arg=None): return pg.evaluate(js, arg)
def btns(pg): return [(" ".join(b.inner_text().split()), "ghost" not in (b.get_attribute("class") or "")) for b in pg.locator(".picker [data-a=qscope]").all()]
def chosen(pg): return [t for t, on in btns(pg) if on]
def line(pg): return " ".join(pg.inner_text(".picker .pk-line").split())
def open_spell(pg, mode=None):
    pg.click("[data-a=gpick]"); pg.wait_for_selector(".picker"); pg.click(".picker [data-a=pick-tile][data-k=spell]"); pg.wait_for_timeout(150)
    if mode: pg.click(".picker [data-a=pick-mode][data-m=%s]" % mode); pg.wait_for_timeout(150)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = b.new_context(viewport={"width":1180, "height":820}); errs = []
    t = teacher(ctx, seed_db([p1, p2, p3]), errs); go_lesson(t, "Amy · LP4", "Amy"); t.wait_for_timeout(300)
    # ---- before the test is played
    for mode in ("hangman", "anagrams"):
        open_spell(t, mode)
        check(chosen(t) == ["Spelling test (6)"] and not any("missed" in x for x, _ in btns(t)), "%s: “Spelling test (6)” pre-selected, no missed entry yet %s" % (mode, btns(t)))
        t.click(".picker [data-a=pick-close]"); t.wait_for_timeout(100)
    open_spell(t, "typeit")
    check(chosen(t) == ["Today’s words (12)"] and t.locator(".picker [data-a=pick-go][disabled]").count() == 0, "Type the answer: only 2 test words have a clue (it needs 3), so today's words stay selected and Start works %s" % chosen(t))
    t.click(".picker [data-a=pick-close]"); t.wait_for_timeout(100)
    open_spell(t, "hangman")
    check(line(t) == "Spelling test · 6 words: island, castle, colour / color, bridge, forest, garden", "the line: the test's 6 words in the test's order, “colour / color” kept (%s)" % line(t))
    t.click(".picker [data-a=pick-mode][data-m=spelling]"); t.wait_for_timeout(150)
    check(chosen(t) == ["Today’s words (12)"], "Spelling test mode: today's words stay the default %s" % chosen(t))
    t.click(".picker [data-a=pick-back]"); t.wait_for_timeout(150)
    check(chosen(t) == ["Today’s words (12)"], "the picker's list: today's words %s" % chosen(t))
    t.click(".picker [data-a=pick-tile][data-k=matching]"); t.wait_for_timeout(150)
    check(chosen(t) == ["Today’s words (12)"] and "Spelling test (6)" in [x for x, _ in btns(t)], "Matching: today's words by default; the test is there to choose %s" % btns(t))
    t.click(".picker [data-a=pick-close]"); t.wait_for_timeout(100)
    # Hangman from the test: the bank's clue for castle and forest, none for the others; first spelling of colour
    open_spell(t, "hangman"); t.click(".picker [data-a=pick-go]"); t.wait_for_timeout(500)
    g = ev(t, "() => __T.PACKS.find(x => x.id === 'amy-lp4').games.slice(-1)[0]")
    check(g["type"] == "hangman" and g["block"].split("\n") == ["island", "castle | a big old building where a king lives", "colour", "bridge", "forest | lots of trees together", "garden"], "Hangman: the test's words, the bank's clues where it has one, no clue otherwise %s" % g["block"].split("\n"))
    check("spelling test words" in g["title"], "…titled “… spelling test words” (%s)" % g["title"])
    t.click("[data-a=finish-ask]"); t.click("[data-a=discard]"); t.wait_for_timeout(300)
    # ---- play the test: 2 wrong, then one of them marked right on the review
    t.click("[data-a=play][data-g=t1]"); t.wait_for_selector("#spIn")
    for w in ("island", "casle", "color", "brige", "forest", "garden"):
        ev(t, "() => { __T.spSub = 0; }"); t.fill("#spIn", w); t.click("[data-a=sp-submit]"); t.wait_for_timeout(100)
    t.click("[data-a=sp-flip][data-n='1']"); t.wait_for_timeout(100)
    t.click("main [data-a=finish]"); t.wait_for_timeout(600); t.click("[data-a=backlesson]"); t.wait_for_timeout(300)
    open_spell(t, "anagrams")
    names = [x for x, _ in btns(t)]
    check("Spelling test: missed (1)" in names, "after the test (2 ✗, one changed to ✓): “Spelling test: missed (1)” %s" % names)
    t.click(".picker [data-a=qscope][data-v='spm:t1']"); t.wait_for_timeout(150)
    check(chosen(t) == ["Spelling test: missed (1)"] and line(t) == "Spelling test: missed · 1 word: bridge", "…choosing it lists bridge only (%s)" % line(t))
    t.click(".picker [data-a=pick-mode][data-m=hangman]"); t.wait_for_timeout(150)
    check(chosen(t) == ["Spelling test: missed (1)"], "a source chosen in the picker stays chosen across modes %s" % chosen(t))
    t.click(".picker [data-a=pick-close]"); t.wait_for_timeout(100)
    # Type the answer keeps accepted spellings (with a clue: here only castle / forest have one)
    open_spell(t, "anagrams")
    check(chosen(t) == ["Spelling test (6)"], "a new picker: the test pre-selected again")
    t.click(".picker [data-a=pick-close]")
    # with clues for 3 test words in the bank, Type the answer opens on the test too
    ev(t, "() => { const p = __T.PACKS.find(x => x.id === 'amy-lp4'); p.bank = p.bank.replace('\\nbridge\\n', '\\nbridge | it goes over a river\\n'); }")
    open_spell(t, "typeit")
    check(chosen(t) == ["Spelling test (6)"], "…and with 3 clued test words, Type the answer opens on the test %s" % chosen(t))
    t.click(".picker [data-a=pick-close]")
    # ---- a lesson with no spelling test; a lesson with two
    t.click("[data-a=nav-home]") if t.locator("[data-a=nav-home]").count() else None
    go_lesson(t, "Amy · LP5", "Amy"); t.wait_for_timeout(300); open_spell(t, "hangman")
    check(not any("Spelling test" in x for x, _ in btns(t)) and chosen(t) == ["Today’s words (12)"], "no spelling test in the lesson: no such source, today's words %s" % btns(t))
    t.click(".picker [data-a=pick-close]")
    t.click("[data-a=nav-home]") if t.locator("[data-a=nav-home]").count() else None
    go_lesson(t, "Amy · LP6", "Amy"); t.wait_for_timeout(300); open_spell(t, "hangman")
    names = [x for x, _ in btns(t)]
    check("Monday test (3)" in names and "Friday test (4)" in names and chosen(t) == ["Monday test (3)"], "two tests: one entry each, by title; the first pre-selected %s" % btns(t))
    t.click(".picker [data-a=qscope][data-v='sp:t2']"); t.wait_for_timeout(150)
    check(line(t) == "Friday test · 4 words: island, forest, kitchen, window", "…Friday test lists its words (%s)" % line(t))
    t.click(".picker [data-a=pick-close]")
    check(not errs, "no page errors %s" % errs[:3])
    ctx.close()
done()
