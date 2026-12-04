"""Tower Defence quiz mode (4 Dec): the editor's Quiz between waves (source + questions per wave + coins), the
questions from questions typed in, another game in the lesson, or the lesson's word bank; before each wave the
student answers N multiple-choice questions (the wave is held until then), a right answer earns coins; the teacher's
⚙ turns it on and off and changes N; the results list the answers. Also: Normal starts with Basic and Splash only."""
import json
import lg
lg.APP = lg.APP.replace("window.__T={", "window.__T={tdClean:tdClean,tdStep:tdStep,tdQBuild:tdQBuild,tdQDue:tdQDue,TYPES:TYPES,get render(){return render},saveRun:saveRun,", 1)
from lg import *
QZ = "Which word is a verb?\nhappy\n*climb\ntable\n\nShe ___ to school.\ngo\n*goes\ngoing"
games = [{"id":"qz1", "type":"quiz", "title":"Verbs quiz", "block":QZ, "options":{}},
         {"id":"hm1", "type":"hangman", "title":"Castle words", "block":"castle | a big old house for a king\ntower | a tall building\nbridge | it goes over a river", "options":{}},
         {"id":"tdT", "type":"td", "title":"TD typed", "block":QZ, "options":{"map":1, "diff":"normal", "pick":False, "auto":False, "qsrc":"typed", "qneed":2, "qcoin":10}},
         {"id":"tdG", "type":"td", "title":"TD game", "block":"", "options":{"map":1, "diff":"normal", "pick":False, "qsrc":"game", "qgame":"hm1", "qneed":3}},
         {"id":"tdB", "type":"td", "title":"TD bank", "block":"", "options":{"map":1, "diff":"normal", "pick":False, "qsrc":"bank", "qneed":1}},
         {"id":"tdO", "type":"td", "title":"TD off", "block":"", "options":{"map":1, "diff":"normal", "pick":False}}]
bank = "lion | a big cat with a mane\nshark | a big fish with sharp teeth\neagle | a big bird that hunts"
pack1 = {"id":"lily-lp7", "student":"Lily", "lp":7, "title":"Lily · LP7", "date":"2026-12-04", "updatedAt":"x", "games":games, "bank":bank}
def st(pg): return pg.evaluate("JSON.parse(JSON.stringify(__T.UI.run.st))")
def ev(pg, js, arg=None): return pg.evaluate(js, arg)
def play(pg, gid):
    if pg.locator("header [data-a=finish-ask]").count():
        pg.click("header [data-a=finish-ask]"); pg.click("[data-a=finish]"); pg.wait_for_timeout(400)
    if not pg.locator("[data-a=play][data-g=%s]" % gid).count():
        pg.evaluate("() => { const b = document.querySelector('[data-a=backlesson]'); if (b) b.click(); }"); pg.wait_for_timeout(300)
    if not pg.locator("[data-a=play][data-g=%s]" % gid).count(): go_lesson(pg, "Lily · LP7"); pg.wait_for_timeout(300)
    pg.click("[data-a=play][data-g=%s]" % gid); pg.wait_for_selector("#tdCv")
def answer(pg, right=True):
    r = ev(pg, "() => { const b = [...document.querySelectorAll('.td-qo')].map(x => x.textContent); return b; }")
    want = ev(pg, """() => { const s = __T.UI.run.st, h = document.querySelector('.td-quiz h3').textContent; const q = s.qq.filter(x => x.q === h)[0]; return q.o[q.r]; }""")
    pick = want if right else [x for x in r if x != want][0]
    pg.click(".td-qo:text-is('%s')" % pick); pg.wait_for_timeout(120)
    return want
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = b.new_context(viewport={"width":1180, "height":820}); errs = []
    t = teacher(ctx, seed_db([pack1]), errs); go_lesson(t, "Lily · LP7"); t.wait_for_timeout(300)
    # ---- editor
    add_game(t, "td"); t.wait_for_selector("#gTitle")
    check(t.input_value("#tdQSrc") == "off" and t.locator("#gBlock").is_hidden() and t.locator("#tdQMore").is_hidden(), "editor: Quiz between waves, Off by default, no questions box")
    t.select_option("#tdQSrc", "typed"); t.wait_for_timeout(80)
    check(t.locator("#tdQBox #gBlock").is_visible() and t.locator("#tdQNeed").is_visible(), "Questions typed here: the questions box and the questions-per-wave slider appear")
    t.click("[data-a=savegame]"); t.wait_for_timeout(150)
    check("type at least one question" in t.inner_text("#err"), "typed with no questions: not saved (%s)" % t.inner_text("#err"))
    t.fill("#gBlock", QZ); ev(t, "() => { const r = document.getElementById('tdQNeed'); r.value = 4; r.dispatchEvent(new Event('input')); }")
    check(t.inner_text("#tdQNeedV") == "4" and "2 questions" in t.inner_text("#tdQCount"), "slider shows 4; the box counts 2 questions")
    t.select_option("#tdQSrc", "game"); t.wait_for_timeout(80)
    opts = ev(t, "() => [...document.querySelectorAll('#tdQGame option')].map(o => o.value)")
    check(opts == ["qz1", "hm1"], "From another game: the lesson's Quiz and the word game with clues are offered %s" % opts)
    t.select_option("#tdQSrc", "typed"); t.fill("#gTitle", "TD new"); t.click("[data-a=savegame]"); t.wait_for_timeout(300)
    g = ev(t, "() => __T.PACKS[0].games.filter(g => g.title === 'TD new')[0]")
    check(g and g["options"]["qsrc"] == "typed" and g["options"]["qneed"] == 4 and g["block"].startswith("Which word"), "saved: typed source, 4 per wave, the questions in the game")
    # ---- typed, 2 per wave
    play(t, "tdT"); s = st(t)
    check(len(s["qq"]) == 2 and s["qon"] and t.locator(".td-quiz").count() == 1 and t.locator("[data-a=td-start]").is_disabled(), "typed: 2 questions; the quiz is up before wave 1 and ▶ Start wave is held")
    check("Question 1 of 2 before wave 1" in t.inner_text(".td-quiz"), "“Question 1 of 2 before wave 1”")
    tap_ok = ev(t, "() => { const r = __T.UI.run; return __T.TYPES.td.act(r, 'td-start', null); }")
    check(not tap_ok and st(t)["phase"] == "build", "the wave can't be started by any other way")
    c0 = st(t)["coins"]; answer(t, True)
    check(st(t)["coins"] == c0 + 10 and "Right!" in t.inner_text(".td-quiz") and t.locator(".td-qo.right").count() == 1, "right answer: +10 coins, ✓ Right!")
    t.click("[data-a=td-qnext]"); t.wait_for_timeout(100)
    c1 = st(t)["coins"]; w = answer(t, False)
    check(st(t)["coins"] == c1 and ("The answer is “%s”" % w) in t.inner_text(".td-quiz") and t.locator(".td-qo.wrong").count() == 1, "wrong answer: no coins, the right one shown")
    check("On to the wave" in t.inner_text("[data-a=td-qnext]"), "last question: ▶ On to the wave!")
    t.click("[data-a=td-qnext]"); t.wait_for_timeout(120)
    check(t.locator(".td-quiz").count() == 0 and not t.locator("[data-a=td-start]").is_disabled(), "round done: the quiz goes, ▶ Start wave 1 is free")
    t.click("[data-a=td-start]"); t.wait_for_timeout(200)
    ev(t, "() => { const r = __T.UI.run; for (let i = 0; i < 40000 && r.st.phase === 'wave'; i++){ r.st.lives = 20; __T.tdStep(r.st, r.sim); } __T.saveRun(); __T.render(); }"); t.wait_for_timeout(200)
    if t.locator("[data-a=td-skip]").count(): t.click("[data-a=td-skip]")
    s = st(t)
    check(s["phase"] == "build" and s["wave"] == 2 and t.locator(".td-quiz").count() == 1 and "before wave 2" in t.inner_text(".td-quiz"), "after wave 1: the next round before wave 2")
    # teacher ⚙: questions per wave and off
    t.click("header [data-a=settings]"); t.wait_for_timeout(120)
    check(t.locator(".setpop [data-a=td-qon][aria-pressed=true]").count() == 1 and t.inner_text("#tdQNeed") == "2", "⚙: Quiz between waves ✓, 2 per wave")
    t.click(".setpop [data-a=td-qneed][data-v='1']"); t.wait_for_timeout(100)
    check(st(t)["qneed"] == 3, "⚙ +: 3 per wave")
    t.click(".setpop [data-a=td-qon]"); t.wait_for_timeout(100); t.click(".setpop [data-a=settings]"); t.wait_for_timeout(120)
    check(not st(t)["qon"] and t.locator(".td-quiz").count() == 0 and not t.locator("[data-a=td-start]").is_disabled(), "⚙ off: the quiz goes, the wave can start (a reward game again)")
    t.click("header [data-a=settings]"); t.click(".setpop [data-a=td-qon]"); t.wait_for_timeout(100); t.click(".setpop [data-a=settings]"); t.wait_for_timeout(100)
    check(t.locator(".td-quiz").count() == 1, "⚙ on again: the round is back")
    # tampered state stays sane
    bad = ev(t, "() => __T.tdClean(Object.assign({}, __T.UI.run.st, { qq:[{ q:'x', o:['a'] }, { q:5 }, { q:'ok', o:['a','b'], r:9 }], qp:7, qneed:99, qcoin:-5 }))")
    check(len(bad["qq"]) == 1 and bad["qq"][0]["r"] == 1 and bad["qp"] == -1 and bad["qneed"] == 10 and bad["qcoin"] == 0, "tdClean: bad questions dropped, numbers in range")
    # results
    t.click("header [data-a=finish-ask]"); t.click("[data-a=finish]"); t.wait_for_timeout(500)
    res = t.input_value("#res") if t.locator("#res").count() else ""
    r = ev(t, "() => __T.RESULTS.filter(r => r.type === 'td').slice(-1)[0] || __T.RESULTS.filter(r => r.type === 'td')[0]")
    its = r["items"] if r else []
    check("quiz: 1 of 2 right" in (r or {}).get("summary", ""), "result: “quiz: 1 of 2 right” (%s)" % (r or {}).get("summary"))
    check(len(its) == 2 and its[0]["ok"] and not its[1]["ok"] and "answer “" in its[1]["note"], "result items: each question, right or wrong, with the right answer on a miss %s" % its)
    if t.locator("[data-a=lesson]").count(): t.click("[data-a=lesson]"); t.wait_for_timeout(300)
    # ---- another game (word game with clues)
    play(t, "tdG"); s = st(t)
    check(len(s["qq"]) == 3 and s["qq"][0]["q"] == "a big old house for a king" and s["qq"][0]["o"][0] == "castle" and len(s["qq"][0]["o"]) == 3, "from Hangman with clues: “a big old house for a king” → castle among 3 answers")
    check("Question 1 of 3" in t.inner_text(".td-quiz"), "3 per wave")
    # ---- word bank
    play(t, "tdB"); s = st(t)
    check(len(s["qq"]) == 3 and set(q["o"][q["r"]] for q in s["qq"]) == {"lion", "shark", "eagle"} and "Question 1 of 1" in t.inner_text(".td-quiz"), "from the word bank: the bank's 3 words, 1 per wave")
    # ---- off: a reward game as before; Normal starts with Basic and Splash
    play(t, "tdO"); s = st(t)
    check(s["qq"] == [] and not s["qon"] and t.locator(".td-quiz").count() == 0 and not t.locator("[data-a=td-start]").is_disabled(), "off: no quiz, the wave starts straight away")
    check(not errs, "no page errors %s" % errs)
    done(); b.close()
