"""1 Jan 2027: the Listening game and the Spelling Test on a homework link. The device's voice is a stand-in that writes down
what it was asked to say. Build and meaning sentences, retries, Show me, results, Play as Listening, Add a game, the class link
(only the student's screen speaks, Sam's shows the sentence); homework: words said, the example sentence, no voice → told so,
and nothing said or shown on the class link, where Sam says the words."""
import lg
from lg import *
lg.APP = lg.APP.replace("window.__T={", "window.__T={parseListen:parseListen,unpackData:unpackData,", 1)
VOICE = """window.__SAID = []; Object.defineProperty(window, 'speechSynthesis', { configurable:true, value:{ cancel(){}, getVoices(){ return []; }, speak(u){ __SAID.push([u.text, u.lang, u.rate]); } } });
window.SpeechSynthesisUtterance = function(t){ this.text = t; };"""
MUTE = "Object.defineProperty(window, 'speechSynthesis', { configurable:true, value:undefined }); delete window.SpeechSynthesisUtterance;"
games = [
  {"id":"l1", "type":"listen", "title":"Ears", "block":"Dad is in the garden.\nShe has eaten. = She is full | She is hungry | She is cooking", "options":{"voice":"uk"}},
  {"id":"l2", "type":"listen", "title":"Ears again", "block":"Dad is in the garden.\nShe has eaten. = She is full | She is hungry | She is cooking", "options":{}},
  {"id":"b1", "type":"build", "title":"Builder", "block":"Yesterday I went home. / I went home yesterday. | past simple\nMy cat is black.", "options":{}},
  {"id":"s1", "type":"spelling", "title":"Sea words", "block":"sea\nboat\ncolour / color", "options":{}}]
pack = {"id":"mia-lp9", "student":"Mia", "lp":9, "title":"Mia · LP9", "date":"2026-11-18", "updatedAt":"x", "games":games,
        "bank":"sea | a lot of salt water | We swam in the sea.\nboat | it floats | Look at the ship!\ncolor | red or blue | What color is it?"}
said = lambda pg: pg.evaluate("__SAID")
def build(pg, words):
    for w in words: pg.locator(".bd-pool button.bd-tile", has_text=re.compile("^%s$" % re.escape(w))).first.click()
import re
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"]); errs = []
    ctx = b.new_context(viewport={"width":1180, "height":820}); ctx.add_init_script(VOICE)
    t = teacher(ctx, seed_db([pack]), errs); go_lesson(t, "Mia · LP9"); t.wait_for_timeout(300)
    pr = t.evaluate("__T.parseListen('A b c. / C b a. | hint\\nD e. = one | two\\nA b c.')")
    check([x["alts"] for x in pr] == [["A b c.", "C b a."], ["D e."]] and pr[1]["opts"] == ["one", "two"] and pr[0]["opts"] == [], "lines read: %s" % pr)
    print("== one screen")
    t.click("[data-a=play][data-g=l1]"); t.wait_for_timeout(200)
    check(said(t) == [["Dad is in the garden.", "en-GB", .75]], "the sentence is said once, in the chosen voice %s" % said(t))
    check("garden." not in t.inner_text("main") and "Dad is" not in t.inner_text("main"), "the sentence isn't written out")
    t.click("[data-a=ls-slow]"); t.click("[data-a=ls-say]"); check([x[2] for x in said(t)] == [.75, .5, .75], "Slowly and Hear it again %s" % said(t))
    build(t, ["the", "garden", "is", "in", "dad"]); t.click("[data-a=ls-check]"); check(t.locator(".bd-tile.placed.no").count() > 0 and t.locator("[data-a=ls-show]").count() == 0, "a wrong order is marked")
    t.click("[data-a=ls-clear]"); build(t, ["dad", "is", "in", "the", "garden"]); t.click("[data-a=ls-check]"); check("Right!" in t.inner_text("main") and "Dad is in the garden." in t.inner_text("main"), "right on the second try, the sentence shown")
    check(len(said(t)) == 3, "building and checking say nothing more"); t.click("[data-a=ls-next]")
    check(said(t)[-1][0] == "She has eaten." and t.locator(".ls-opt").count() == 3, "then the next sentence, with its meanings")
    t.click(".ls-opt:has-text('She is full')"); check("Right first time!" in t.inner_text("main"), "the meaning, first time"); t.click("[data-a=ls-next]"); t.click("[data-a=finish]"); t.wait_for_timeout(300)
    r = t.evaluate("__T.RESULTS.find(r => r.gameId === 'l1')")
    check("Listening · Ears — 1/2 right first time" in r["summary"] and "heard slowly: 1" in r["summary"] and [i["ok"] for i in r["items"]] == [False, True], "result: %s" % r["summary"])
    print("== both wrong, Show me, Play as, Add a game")
    t.click("[data-a=backlesson]"); t.wait_for_timeout(200)
    menu_click(t, "[data-a=playas][data-g=b1][data-m=listen]"); t.wait_for_timeout(300)
    check(t.evaluate("__T.UI.run.type") == "listen" and t.evaluate("__T.UI.run.st.items.map(i => i.s)") == ["Yesterday I went home.", "My cat is black."] and t.evaluate("__T.PACKS[0].games.find(g => g.id === 'b1').type") == "build", "a Sentence Builder plays as Listening, in a copy")
    build(t, ["I", "went", "home", "yesterday"]); t.click("[data-a=ls-check]"); check("Right first time!" in t.inner_text("main"), "the other correct order counts"); t.click("[data-a=ls-next]")
    for i in range(2):
        if i: t.click("[data-a=ls-clear]")
        build(t, ["black", "is", "my", "cat"]); t.click("[data-a=ls-check]")
    t.click("[data-a=ls-show]"); check("Here’s the sentence" in t.inner_text("main") and "My cat is black." in t.inner_text("main"), "Show me after two wrong tries")
    t.click("[data-a=ls-next]"); t.click("[data-a=finish]"); t.wait_for_timeout(200); t.click("[data-a=backlesson]"); t.wait_for_timeout(200)
    tile(t, "listen"); check("Start" in t.inner_text(".pk-go") and t.locator("[data-a=pick-go]").is_enabled(), "Add a game builds one from the word bank's example sentences"); t.click("[data-a=pick-go]"); t.wait_for_timeout(200)
    check(t.evaluate("__T.UI.run.st.items.length") == 3, "three sentences"); t.click("[data-a=finish-ask]"); t.click("[data-a=discard]"); t.wait_for_timeout(200)
    print("== Spelling Test homework")
    menu_click(t, "[data-a=slink][data-g=s1]"); t.wait_for_selector("#slinkUrl"); url = t.input_value("#slinkUrl"); d = t.evaluate("u => __T.unpackData(u.split('#s=')[1])", url); t.click("[data-a=slink-close]")
    check(d["g"]["options"]["ex"] == ["We swam in the sea.", "", "What color is it?"], "the link has the example sentences that hold the word (boat's doesn't) %s" % d["g"]["options"])
    dbnow = t.evaluate("JSON.parse(JSON.stringify(__MOCK.db))")
    def home(voice):
        c = b.new_context(viewport={"width":390, "height":844}); c.add_init_script(voice); s = c.new_page(); s.on("pageerror", lambda e: errs.append("S: " + str(e)))
        s.add_init_script("window.__MOCK = %s;" % json.dumps({"db":dbnow})); route(s); s.goto(url); s.wait_for_selector("[data-a=s-start]"); return c, s
    c, s = home(VOICE); s.click("[data-a=s-start]"); s.wait_for_selector("#spIn")
    check(said(s) == [["sea", "en-US", .6]], "Start says the first word %s" % said(s))
    check(s.evaluate("document.documentElement.scrollWidth <= innerWidth"), "fits the phone"); s.screenshot(path=HERE + "/shots/spell_hw_phone.png")
    s.click("[data-a=sp-sayex]"); s.click("[data-a=sp-say]"); check([x[0] for x in said(s)[1:]] == ["We swam in the sea.", "sea"] and "swam" not in s.inner_text("main"), "in a sentence (heard, never written), and again")
    s.fill("#spIn", "see"); s.click("[data-a=sp-fwd]"); s.wait_for_timeout(1100); check(said(s)[-1][0] == "boat" and s.locator("[data-a=sp-sayex]").count() == 0, "then the next word; no sentence button without one")
    s.fill("#spIn", "boat"); s.press("#spIn", "Enter"); s.wait_for_timeout(1100); check(said(s)[-1][0] == "colour", "Enter moves on too"); s.fill("#spIn", "color"); s.click("[data-a=sp-fwd]"); s.wait_for_timeout(200); check("Every word has an answer" in s.inner_text("main") and not s.evaluate("(__MOCK.homework || []).length"), "the list of answers; nothing saved yet")
    s.click("[data-a=sp-send]"); s.wait_for_timeout(500); check("2/3 spelled right" in s.inner_text("#app"), "marked"); hw = s.evaluate("__MOCK.homework || []"); check(len(hw) == 1 and hw[0]["data"]["gameId"] == "s1" and [i["ok"] for i in hw[0]["data"]["items"]] == [False, True, True], "the result saves itself as homework"); c.close()
    c, s = home(MUTE); s.click("[data-a=s-start]"); s.wait_for_selector("#spIn"); check("can’t say the words" in s.inner_text("main") and s.locator("[data-a=sp-say]").count() == 0, "a device with no voice says so"); c.close()
    print("== class link")
    t.click("#clsBar [data-a=clink]"); t.wait_for_selector("#slinkUrl"); u = t.input_value("#slinkUrl"); t.click("[data-a=clink-close]")
    s = student(ctx, u, errs); s.wait_for_timeout(900); n = len(said(t))
    t.click("[data-a=play][data-g=s1], [data-a=play-resume][data-k$='|s1']"); s.wait_for_selector("#spIn", timeout=6000); s.wait_for_timeout(300)
    check(said(s) == [] and len(said(t)) == n and s.locator("[data-a=sp-say]").count() == 0 and "swam" not in s.evaluate("JSON.stringify(__T.UI.run) + JSON.stringify(localStorage)"), "Spelling Test in class: nobody's device speaks, no sentences on the student's page")
    t.click("header [data-a=lesson]"); t.wait_for_timeout(300); t.click("[data-a=play][data-g=l2]"); s.wait_for_selector("[data-a=ls-say]", timeout=6000); s.wait_for_timeout(500)
    check([x[0] for x in said(s)] == ["Dad is in the garden."] and len(said(t)) == n, "Listening in class: the student's screen speaks, Sam's doesn't %s" % said(s))
    check("They hear: “Dad is in the garden.”" in t.inner_text("main"), "Sam sees the sentence")
    build(s, ["dad", "is", "in", "the", "garden"]); s.click("[data-a=ls-check]"); t.wait_for_timeout(500); check("Right first time!" in t.inner_text("main"), "and follows the answer")
    s.click("[data-a=ls-next]"); s.click(".ls-opt:has-text('She is hungry')"); s.click(".ls-opt:has-text('She is cooking')"); t.wait_for_timeout(500); check("Here’s what it means" in t.inner_text("main") and t.locator(".ls-opt.yes").inner_text() == "She is full", "two wrong meanings: the right one is shown")
    check(not errs, "no page errors %s" % errs[:3])
done()
