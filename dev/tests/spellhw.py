"""1 Jan 2027: the Spelling Test on a homework link, at the student's own pace: ‹ Back, Next, Skip, Enter never skips, answers
kept and editable, the list of answers with blanks named, Submit saves once and nothing is marked before it. Practice mode
(Check marks each word). Reloading part-way. The voice picked. In class nothing changed."""
from lg import *
VOICE = """window.__SAID = []; window.__V = [{name:'Microsoft David', lang:'en-US', localService:true, default:true}, {name:'Albert', lang:'en-US', localService:true}, {name:'Google US English', lang:'en-US', localService:false}, {name:'Bad News', lang:'en-GB', localService:true}, {name:'Daniel (Enhanced)', lang:'en_GB', localService:true}];
Object.defineProperty(window, 'speechSynthesis', { configurable:true, value:{ cancel(){}, getVoices(){ return __V; }, speak(u){ __SAID.push([u.text, u.voice && u.voice.name, u.rate]); if(window.__NONET && u.voice && !u.voice.localService) setTimeout(() => u.onerror({ error:'network' }), 0); } } });
window.SpeechSynthesisUtterance = function(t){ this.text = t; };"""
W = "sea\nboat\nbeach\nsand"
games = [{"id":"s1", "type":"spelling", "title":"Sea words", "block":W, "options":{}}, {"id":"s2", "type":"spelling", "title":"Practice", "block":W, "options":{"feedback":"each", "voice":"uk"}},
  {"id":"s3", "type":"spelling", "title":"Long", "block":"\n".join("internationalisation" + "abcdefghijklmnopqrst"[i] for i in range(20)), "options":{}}]
pack = {"id":"mia-lp9", "student":"Mia", "lp":9, "title":"Mia · LP9", "date":"2026-11-18", "updatedAt":"x", "games":games}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"]); errs = []
    t = teacher(b.new_context(viewport={"width":1180, "height":820}), seed_db([pack]), errs); go_lesson(t, "Mia · LP9"); U = {}
    for g in ("s1", "s2", "s3"):
        menu_click(t, "[data-a=slink][data-g=%s]" % g); t.wait_for_function("document.querySelector('#slinkUrl') && document.querySelector('#slinkUrl').value"); U[g] = t.input_value("#slinkUrl"); t.click("[data-a=slink-close]")
    db = t.evaluate("JSON.parse(JSON.stringify(__MOCK.db))")
    def home(g, w=390, h=844, extra=""):
        s = b.new_context(viewport={"width":w, "height":h}).new_page(); s.on("pageerror", lambda e: errs.append("S: " + str(e))); s.add_init_script(VOICE + extra)
        s.add_init_script("window.__MOCK = %s;" % json.dumps({"db":db})); route(s); s.goto(U[g]); s.click("[data-a=s-start]"); s.wait_for_selector("#spIn"); return s
    said = lambda s: s.evaluate("__SAID"); txt = lambda s: s.inner_text("main"); fwd = lambda s: s.inner_text("#spFwd")
    def tap(s, a, wait=400): s.click("[data-a=%s]" % a); s.wait_for_timeout(wait)
    saved = lambda s: s.evaluate("(__MOCK.homework || []).map(x => x.data.items.map(i => [i.item, i.result, i.ok]))")
    print("== 20 long words fit")
    for w, h in ((390, 844), (1180, 820)):
        s = home("s3", w, h); [s.fill("#spIn", "internationalisationing") or tap(s, "sp-fwd") for _ in range(17)]; [tap(s, "sp-fwd") for _ in range(3)]; s.wait_for_timeout(200)
        check("words 18, 19 and 20 blank" in txt(s) and s.evaluate("document.documentElement.scrollWidth <= innerWidth"), "%d wide" % w); s.screenshot(path=HERE + "/shots/spellhw_long%d.png" % w)
        s.locator("[data-a=sp-send]").scroll_into_view_if_needed(); bx = s.locator("[data-a=sp-send]").bounding_box(); check(bx["y"] + bx["height"] <= h, "Submit can be reached")
    print("== a real test")
    s = home("s1"); check(said(s) == [["sea", "Google US English", .6]], "slower, in the more natural voice %s" % said(s))
    check(s.locator("[data-a=sp-prev]").is_disabled() and fwd(s) == "Skip", "first word: no Back; the button says Skip while the box is empty")
    s.press("#spIn", "Enter"); s.wait_for_timeout(200); check("Word 1 of 4" in txt(s) and "tap Skip" in txt(s), "Enter on an empty box stays, and says how to skip")
    s.type("#spIn", "se"); check(fwd(s) == "Next word", "Next word once something is typed")
    s.press("#spIn", "Enter"); s.wait_for_timeout(100); s.type("#spIn", "x"); s.press("#spIn", "Enter"); s.wait_for_timeout(200); check("Word 2 of 4" in txt(s), "Enter moves on; a second straight after is ignored"); s.fill("#spIn", ""); s.wait_for_timeout(900)
    tap(s, "sp-prev"); check(s.input_value("#spIn") == "se" and "Word 1 of 4" in txt(s) and said(s)[-1][0] == "sea", "Back: the answer is still there, and the word is said again")
    s.fill("#spIn", "sea"); tap(s, "sp-fwd"); tap(s, "sp-fwd"); check("Word 3 of 4" in txt(s), "the slip is corrected; word 2 is skipped")
    s.fill("#spIn", "beech"); tap(s, "sp-fwd"); check(fwd(s) == "See my answers", "the last word leads to the answers")
    s.reload(); s.wait_for_selector("#app button"); s.wait_for_timeout(400)
    for a in ("resume-run", "resume", "s-start"):
        if not s.locator("#spIn").count() and s.locator("[data-a=%s]" % a).count(): tap(s, a)
    check("Word 4 of 4" in txt(s), "a reload keeps the place"); tap(s, "sp-fwd"); m = txt(s)
    check("words 2 and 4 blank" in m and "beech" in m and "beach" not in m and "✗" not in m and "right" not in m and saved(s) == [], "the answers: blanks named, nothing marked, no right spelling given away, nothing saved")
    check(s.evaluate("document.documentElement.scrollWidth <= innerWidth"), "fits the phone"); s.screenshot(path=HERE + "/shots/spellhw_check.png")
    s.click("[data-a=sp-at]:has-text('Go to word 2')"); s.wait_for_timeout(300); check("Word 2 of 4" in txt(s) and s.locator("[data-a=sp-list]").count() == 1, "Go to word 2"); s.screenshot(path=HERE + "/shots/spellhw_word.png")
    s.fill("#spIn", "boat"); tap(s, "sp-list"); check("word 4 blank" in txt(s), "straight back to the answers")
    s.click(".sprow >> nth=0"); s.wait_for_timeout(300); s.fill("#spIn", ""); tap(s, "sp-list"); check("words 1 and 4" in txt(s), "an answer can be emptied")
    s.click(".sprow >> nth=0"); s.wait_for_timeout(300); s.fill("#spIn", "sea"); tap(s, "sp-list")
    check(s.inner_text("[data-a=sp-send]") == "Submit anyway", "Submit anyway with a blank"); tap(s, "sp-send", 700)
    check(saved(s) == [[["sea", "wrote “sea”", True], ["boat", "wrote “boat”", True], ["beach", "wrote “beech”", False], ["sand", "left blank", False]]], "saved once, in order %s" % saved(s)); check("2/4 spelled right" in s.inner_text("#app"), "then marked"); s.screenshot(path=HERE + "/shots/spellhw_done.png")
    print("== practice: marked word by word")
    s = home("s2", 1180, 820); check(said(s) == [["sea", "Daniel (Enhanced)", .6]], "British voice %s" % said(s))
    s.fill("#spIn", "see"); tap(s, "sp-submit"); check("Not quite" in txt(s), "Check marks it"); tap(s, "sp-fwd", 1000); check("Word 2 of 4" in txt(s), "on to the next")
    s.fill("#spIn", "bo"); tap(s, "sp-prev"); check("Not quite" in txt(s) and not s.locator("#spIn").count(), "Back to a checked word: its mark, not a second go"); tap(s, "sp-fwd"); check(s.input_value("#spIn") == "bo", "what was typed but not checked is kept")
    s.screenshot(path=HERE + "/shots/spellhw_practice.png")
    tap(s, "sp-fwd"); tap(s, "sp-fwd"); s.fill("#spIn", "sand"); tap(s, "sp-submit", 1000); tap(s, "sp-fwd"); check("word 3 blank" in txt(s) and txt(s).count("✓") == 1, "the answers, with the marks already given"); tap(s, "sp-send", 700)
    check([i[2] for i in saved(s)[0]] == [False, False, False, True] and saved(s)[0][1][1] == "wrote “bo”", "saved %s" % saved(s))
    print("== no internet for the online voice"); s = home("s1", extra="window.__NONET = 1;"); s.wait_for_timeout(200); check([x[1] for x in said(s)] == ["Google US English", "Microsoft David"], "said again by one on the device %s" % said(s))
    print("== in class"); t.click("[data-a=play][data-g=s1]"); t.wait_for_selector("#spIn"); check(t.locator("[data-a=sp-submit]").count() == 1 and not t.locator("[data-a=sp-prev]").count(), "unchanged: one button, no Back")
    t.click("[data-a=finish-ask]"); t.click("[data-a=discard]"); t.wait_for_timeout(300)
    print("== Sam watching while it is done")
    c = b.new_context(viewport={"width":1180, "height":820}); c.add_init_script(VOICE); t2 = teacher(c, db, errs); go_lesson(t2, "Mia · LP9"); t2.wait_for_timeout(600)
    s = student(c, U["s1"], errs); s.wait_for_selector("[data-a=s-start]"); s.wait_for_timeout(600); s.click("[data-a=s-start]"); s.wait_for_selector("#spIn"); t2.wait_for_selector(".sp-watch", timeout=6000)
    s.fill("#spIn", "sea"); tap(s, "sp-fwd"); [tap(s, "sp-fwd") for _ in range(3)]; t2.wait_for_timeout(700)
    check("looking over the answers" in t2.inner_text("main") and "1 done" in t2.inner_text("main") and said(t2) == [], "his screen follows, and stays silent")
    t2.click("[data-a=sp-go][data-n='2']"); t2.click("[data-a=sp-go-ok]"); s.wait_for_timeout(600); check("Word 3 of 4" in txt(s), "he can send them to a word from there")
    tap(s, "sp-list"); tap(s, "sp-send", 1200); n = t2.evaluate("Object.values(__MOCK.db.results).length"); check(n + len(s.evaluate("__MOCK.homework || []")) >= 1 and "1/4 spelled right" in s.inner_text("#app"), "submitted (%d saved on his side)" % n)
    check(not errs, "no page errors %s" % errs[:3])
done()
