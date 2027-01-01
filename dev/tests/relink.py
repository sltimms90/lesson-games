"""1 Jan 2027: a second student link pasted over the first in the same tab opens the second game (it stayed on the first).
Homework → homework (waiting, and part-way through a game), homework → class link, and back to the first link."""
from lg import *
games = [{"id":"a1", "type":"anagrams", "title":"Sea anagrams", "block":"sea\nboat\nbeach", "options":{}},
  {"id":"s1", "type":"spelling", "title":"Sea words", "block":"sea\nboat\nbeach", "options":{}}]
pack = {"id":"mia-lp9", "student":"Mia", "lp":9, "title":"Mia · LP9", "date":"2026-11-18", "updatedAt":"x", "games":games}
def link(t, g):
    menu_click(t, "[data-a=slink][data-g=%s]" % g); t.wait_for_function("document.querySelector('#slinkUrl') && document.querySelector('#slinkUrl').value")
    u = t.input_value("#slinkUrl"); t.click("[data-a=slink-close]"); return u
def shows(s, title):
    try: s.wait_for_function("x => document.querySelector('#app').innerText.includes(x)", arg=title, timeout=5000); return True
    except Exception: return False
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"]); errs = []
    t = teacher(b.new_context(viewport={"width":1180, "height":820}), seed_db([pack]), errs); go_lesson(t, "Mia · LP9")
    an, sp = link(t, "a1"), link(t, "s1")
    t.click("[data-a=clink]"); t.wait_for_function("document.querySelector('#slinkUrl') && document.querySelector('#slinkUrl').value"); cl = t.input_value("#slinkUrl")
    check("#c=" in cl, "class link read")
    s = student(b.new_context(viewport={"width":1180, "height":820}), an, errs)
    check(shows(s, "Sea anagrams"), "the first link opens its game")
    s.goto(sp); check(shows(s, "Sea words") and "Sea anagrams" not in s.inner_text("#app"), "a second link in the same tab opens the second game")
    s.click("[data-a=s-start]"); s.wait_for_selector("#spIn")
    s.goto(an); check(shows(s, "Sea anagrams") and not s.locator("#spIn").count(), "part-way through a game too")
    s.goto(cl); s.wait_for_timeout(1200); check("Sea anagrams" not in s.inner_text("#app") and s.evaluate("location.hash").startswith("#c="), "a class link over a homework link waits for the teacher: %r" % s.inner_text("#app")[:80])
    check(not errs, "no errors %s" % errs)
    b.close()
done()
