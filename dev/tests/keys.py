"""2 Dec 2026: readable answer keys in the Plan tab (kxParse / kxRender in app/index.html).
Under a bold "Key — …" label, plans from 2 Dec have a fenced block; mammoth turns it into ONE paragraph with <br> between
the lines (checked through the real pipeline: perl escape → pandoc 3.9 → mammoth 1.8.0; " | ", ○ × → — and Chinese survive).
 1. cards (RULE once under the title, Q / A / Accept / Clue + page badge / note), list, misses, grid (one table per part,
    10 cells a row wide, 5 a row narrow with the part tag repeated), several SHAPE sections in one block, a mixed grid + cards
    homework key with a whole-key NOTE, Chinese as-is
 2. a line that won't parse → plain text with a small ⚠ (nothing lost); a key with no SHAPE line, and a whole plan from
    before 2 Dec, render exactly as before (compared with the app at 7a51701, the commit before this change)
 3. keys stay folded (fold toggle ≥ 44px), HW Key still finds "Key — HW27"; labels / parts always in a solid tag, answers never
 4. widths 1180 / 820 / 390: sizes, tag left of the text (wide) or above it (narrow), no sideways scrolling
 5. teacher-only: nothing of the keys on the student page
Screenshots: shots/keys_1180.png, keys_820.png, keys_390.png."""
import json, os, re, subprocess
from lg import *
from plan_1124 import LUCAS
APP2 = APP.replace("window.__T={", "window.__T={get SMODE(){return SMODE},", 1)
BEFORE = "7a51701"   # main just before readable keys

def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
def block(*lines): return "<p>" + "<br />".join(esc(l) for l in lines) + "</p>"
def label(t): return "<p><strong>" + esc(t) + "</strong></p>"

KEYS = (
 "<h1>LP40 · Lin · Wednesday, December 2, 2026</h1><h2>SEGMENT 1 — READING (~20 min, 17:00–17:20)</h2>"
 "<h3>1A · Spinner (8 min, 17:00–17:08)</h3><p>Say: “Spin and ask.”</p>"
 + label("Key — spinner questions") + block(
   "SHAPE: cards · RULE: she must give the answer AND a clue",
   "crash | Q: What didn't Lin do before she crashed? | A: She didn't look around. | CLUE: Lin turns the corner without looking around. | P.14",
   "the city | Q: How does Lin feel about the city? | A: She likes it. | ACCEPT: happy / excited, with any clue | CLUE: jumps off the bus | P.13",
   "貓 | Q: 這是什麼？ | A: It's a cat — 一隻貓。 | NOTE: tone “quotes” & <b>tags</b> stay text",
   "broken line with no answer | Q: where is it?",
   "    indented   stray line") +
 "<p><strong>Done when:</strong> six cards.</p>"
 "<h3>1B · Steps (6 min, 17:08–17:14)</h3>"
 + label("Key — steps") + block("SHAPE: list", "1 | A: Open the book. | P.3", "2 | Q: What next? | A: Find the picture of the bus. | ACCEPT: the bus page") +
 "<h3>1C · Fix-up (6 min, 17:14–17:20)</h3>"
 + label("Key — misses from LP39") + block("SHAPE: misses", "goed | A: went | NOTE: past of go", "he don't | A: he doesn't | CLUE: third person") +
 "<h2>SEGMENT 2 — HOMEWORK (~10 min, 17:20–17:30)</h2><h3>2A · HW27 check (10 min, 17:20–17:30)</h3>"
 + label("Key — HW27") + block(
   "SHAPE: grid",
   "Part A | 1 ○ | 2 × | 3 × | 4 ○",
   "Part B | 1 → c | 2 → a | 3 → b",
   "Part C | 1 D | 2 B | 3 A | 4 C | 5 A | 6 B | 7 D | 8 C | 9 C | 10 D | 11 A | 12 B",
   "Part 4 Reading | 17 A (MAIN) | 18 B (REF) | 19 C (NOT TRUE)",
   "Part D | 5",
   "SHAPE: cards",
   "13 | A: We are watching the battle. | NOTE: capital W, full stop",
   "NOTE: spread A4 B5 C5 D6, longest run 2",
   "",
   "SHAPE: wiggly",
   "SHAPE: list",
   "1 | A: Open the book. | P.3") +
 "<p><strong>Key — WS40 (old style)</strong></p><p>1 C · 2 A · 3 went</p><p><strong>Pt2:</strong> 4 saw</p>"
 "<p><strong>Done when:</strong> every item checked.</p>")

DOCS = {"1PlanLinLP40_Keys_ForTestsOnlyAAAA": KEYS, "1PlanLucasLP313_ForTestsOnlyAAAA": LUCAS}
packs = [
  {"id":"lin-lp40", "student":"Lin", "lp":40, "title":"Lin · LP40", "date":"2026-12-02", "updatedAt":"x", "plan":{"docId":"1PlanLinLP40_Keys_ForTestsOnlyAAAA"},
   "games":[{"id":"g1", "type":"hangman", "title":"Bus words", "block":"bus\ncity\ncrash", "options":{}}], "liveRoom":"0123456789abcdef0123456789abcdef"},
  {"id":"leo-lp313", "student":"Leo", "lp":313, "title":"Leo · LP313", "date":"2026-11-23", "updatedAt":"x", "plan":{"docId":"1PlanLucasLP313_ForTestsOnlyAAAA"}, "games":[]}]

def tpage(ctx, errs, app):
    pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append("T: " + str(e)))
    pg.add_init_script("window.__MOCK = %s;" % json.dumps({"db":seed_db(packs), "session":{"user":{"email":"t@x"}, "access_token":"TOK"}}))
    def h(r):
        u = r.request.url
        if u.endswith("/functions/v1/plan-doc"):
            d = json.loads(r.request.post_data or "{}").get("docId")
            return r.fulfill(body=json.dumps({"html": DOCS[d], "name":"plan.docx", "modified":"2026-12-02T01:00:00Z"}), content_type="application/json")
        if u.endswith("/app/supabase.js"): return r.fulfill(body=MOCK, content_type="application/javascript")
        if "/lesson-games/" in u: return r.fulfill(body=app, content_type="text/html")
        return r.abort()
    pg.route("**/*", h); pg.goto("https://sltimms90.github.io/lesson-games/app/")
    return pg
def open_plan(t, title):
    go_lesson(t, title); t.wait_for_selector(".rs-blk, .head h2")
    t.click("header.nav [data-a=pl-open]"); t.wait_for_selector(".pl-doc", timeout=5000); t.wait_for_timeout(250)
KNAMES = {"spinner":"spinner", "steps":"steps", "misses":"misses", "HW27":"HW27", "WS40":"WS40"}
def key(t, name):
    """a plain CSS selector for the key whose title has <name> (test-only data-t marks, set again after every render)"""
    t.evaluate("""ns => document.querySelectorAll('details.pl-key').forEach(d => { const s = d.querySelector('summary').textContent; for (const n of ns) if (s.includes(n)) d.dataset.t = n; })""", list(KNAMES))
    return "details.pl-key[data-t='%s']" % name
def open_all(t): t.evaluate("document.querySelectorAll('details.pl-key').forEach(d => d.open = true)"); t.wait_for_timeout(150)
def visible(pg, text):
    return pg.evaluate("""t => { const w = document.createTreeWalker(document.querySelector('.pl-doc'), NodeFilter.SHOW_TEXT); let n;
      while ((n = w.nextNode())) { const e = n.parentElement; if (n.nodeValue.includes(t) && e.getClientRects().length && !e.closest('details:not([open]) > .pl-in')) return true; } return false; }""", text)
def px(t, sel): return t.evaluate("s => { const e = document.querySelector(s); return e ? parseFloat(getComputedStyle(e).fontSize) : null; }", sel)
def rows(t, sel):
    """distinct row tops of the visible children of a grid table"""
    return t.evaluate("""s => { const g = document.querySelector(s); const r = {};
      [...g.children].forEach(c => { if (c.getClientRects().length) { const y = Math.round(c.getBoundingClientRect().top); (r[y] = r[y] || []).push(c.className.includes('kx-tag') ? 'T' : c.querySelector('.kx-n').textContent); } });
      return Object.keys(r).map(Number).sort((a, b) => a - b).map(y => r[y]); }""", sel)

def old_app():
    a = subprocess.run(["git", "show", BEFORE + ":app/index.html"], cwd=ROOT, capture_output=True).stdout.decode("utf-8")
    if not a: return None
    a = re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]*>', "", a)
    return a.replace("if(STUDENT_PAGE) startStudent();", HOOK.replace("window.__T={", "window.__T={get SMODE(){return SMODE},", 1) + "if(STUDENT_PAGE) startStudent();", 1)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    errs = []
    ctx = b.new_context(viewport={"width":1180, "height":820})
    t = tpage(ctx, errs, APP2)
    open_plan(t, "Lin · LP40")

    # ===== 3. folded, toggles, HW Key =====
    check(t.evaluate("[...document.querySelectorAll('details.pl-key')].every(d => !d.open)") and t.locator("details.pl-key").count() == 5, "five keys, all folded at first")
    check(not visible(t, "She didn't look around") and not visible(t, "watching the battle") and not visible(t, "went"), "no answer shows before a key is opened")
    hs = t.evaluate("[...document.querySelectorAll('details.pl-key > summary')].map(s => s.getBoundingClientRect().height)")
    check(all(h >= 44 for h in hs), "key fold toggles are at least 44px tall %s" % hs)
    check(t.locator(".pl-top [data-a=pl-hw]").count() == 1, "the HW Key button shows")
    t.click(".pl-top [data-a=pl-hw]"); t.wait_for_timeout(400)
    check(t.evaluate("(() => { const d = document.querySelector('details.pl-key[id^=pl-hw]'); return !!d && d.open && d.querySelector('summary').textContent.includes('Key — HW27') && !!d.querySelector('.kx-gt'); })()"),
          "HW Key opens 'Key — HW27', drawn as grids")
    check(visible(t, "Done when:") and t.evaluate("!document.querySelector('details.pl-key .pl-in')?.textContent.includes('six cards')"), "the Done when line after a key stays outside it")
    open_all(t)

    # ===== 1. cards =====
    sp = key(t, "spinner")
    check(t.locator(sp + " .kx-rule").count() == 1 and t.inner_text(sp + " .kx-rule") == "Rule: she must give the answer AND a clue", "RULE shown once under the key title")
    check(t.evaluate("s => document.querySelector(s + ' .kx-rule') === document.querySelector(s + ' .pl-in .kx').firstElementChild.firstElementChild", sp), "…as the first thing in the key")
    cards = t.evaluate("""s => [...document.querySelectorAll(s + ' .kx-card')].map(c => ({tag: c.querySelector('.kx-tag').textContent, q: [...c.querySelectorAll('.kx-q')].map(e => e.textContent),
      a: [...c.querySelectorAll('.kx-a')].map(e => e.textContent), acc: [...c.querySelectorAll('.kx-acc')].map(e => e.textContent), clue: [...c.querySelectorAll('.kx-clue')].map(e => e.textContent),
      pg: [...c.querySelectorAll('.kx-pg')].map(e => e.textContent), note: [...c.querySelectorAll('.kx-note')].map(e => e.textContent)}))""", sp)
    check(len(cards) == 3, "three good spinner lines → three cards (%d)" % len(cards))
    c0 = cards[0]
    check(c0 == {"tag":"crash", "q":["What didn't Lin do before she crashed?"], "a":["She didn't look around."], "acc":[], "clue":["Lin turns the corner without looking around. P.14"], "pg":["P.14"], "note":[]}, "card 1: tag, Q, A, clue with the page badge at the end %s" % c0)
    check(cards[1]["acc"] == ["Accept: happy / excited, with any clue"] and cards[1]["a"] == ["She likes it."] and cards[1]["pg"] == ["P.13"], "card 2: its own 'Accept:' line %s" % cards[1])
    check(cards[2]["tag"] == "貓" and cards[2]["q"] == ["這是什麼？"] and cards[2]["a"] == ["It's a cat — 一隻貓。"] and cards[2]["note"] == ["tone “quotes” & <b>tags</b> stay text"], "card 3: Chinese as-is; the note's <b> is text, not markup %s" % cards[2])
    check(t.locator(".pl-doc .kx b:has-text('tags')").count() == 0, "…no element made from the file's text")
    bad = t.locator(sp + " .kx-bad").all_inner_texts()
    check(bad == ["⚠ broken line with no answer | Q: where is it?", "⚠ indented stray line"], "lines that don't parse show as plain text with ⚠ (nothing lost) %s" % bad)
    check(px(t, sp + " .kx-warn") <= 14, "…the ⚠ is small")

    # list / misses
    ls = t.evaluate("s => [...document.querySelectorAll(s + ' .kx-list .kx-card')].map(c => c.querySelector('.kx-tag').textContent + '|' + c.querySelector('.kx-a').textContent)", key(t, "steps"))
    check(ls == ["1|Open the book.", "2|Find the picture of the bus."], "list: numbered rows %s" % ls)
    ms = t.evaluate("s => [...document.querySelectorAll(s + ' .kx-misses .kx-card')].map(c => c.querySelector('.kx-tag').textContent + '|' + c.querySelector('.kx-a').textContent)", key(t, "misses"))
    check(ms == ["goed|went", "he don't|he doesn't"], "misses: the miss in the tag, the fix as the answer %s" % ms)

    # grid + cards + list in one homework block
    hw = key(t, "HW27")
    secs = t.evaluate("s => [...document.querySelectorAll(s + ' .kx-sec')].map(e => e.className)", hw)
    check(secs == ["kx-sec kx-grid", "kx-sec kx-cards", "kx-sec kx-list"], "one block, three SHAPE sections in order %s" % secs)
    parts = t.evaluate("s => [...document.querySelectorAll(s + ' .kx-gt')].map(g => g.querySelector('.kx-tag').textContent)", hw)
    check(parts == ["Part A", "Part B", "Part C", "Part 4 Reading"], "one table per part %s" % parts)
    pa = t.evaluate("s => [...document.querySelectorAll(s + ' .kx-gt')[0].querySelectorAll('.kx-cell')].map(c => c.querySelector('.kx-n').textContent + '=' + c.querySelector('.kx-ga').textContent)", hw)
    check(pa == ["1=○", "2=×", "3=×", "4=○"], "○ × answers %s" % pa)
    pb = t.evaluate("s => [...document.querySelectorAll(s + ' .kx-gt')[1].querySelectorAll('.kx-cell')].map(c => c.querySelector('.kx-n').textContent + '=' + c.querySelector('.kx-ga').textContent)", hw)
    check(pb == ["1 →=c", "2 →=a", "3 →=b"], "matching cells '1 → c': the answer is just c %s" % pb)
    p4 = t.evaluate("s => [...document.querySelectorAll(s + ' .kx-gt')[3].querySelectorAll('.kx-cell')].map(c => c.querySelector('.kx-ga').textContent + '/' + (c.querySelector('.kx-ct') || {}).textContent)", hw)
    check(p4 == ["A/MAIN", "B/REF", "C/NOT TRUE"], "cell tags (MAIN) under the answer %s" % p4)
    hbad = t.locator(hw + " .kx-bad").all_inner_texts()
    check(hbad == ["⚠ Part D | 5", "⚠ SHAPE: wiggly"], "a cell with no answer and an unknown SHAPE → ⚠ lines %s" % hbad)
    check(t.inner_text(hw + " .kx-cards .kx-a") == "We are watching the battle." and t.inner_text(hw + " .kx-cards .kx-note") == "capital W, full stop", "the cards part of the homework key")
    kn = t.locator(hw + " .kx-knote").all_inner_texts()
    check(kn == ["spread A4 B5 C5 D6, longest run 2"], "a whole-key NOTE comes after all the items %s" % kn)
    check(t.evaluate("s => { const k = document.querySelector(s + ' .kx'); return k.lastElementChild.className === 'kx-knote' && getComputedStyle(k.lastElementChild).fontStyle === 'italic'; }", hw), "…in italic, last")

    # labels never look like answers
    tags = t.evaluate("""() => [...document.querySelectorAll('.kx-tag:not(.kx-none)')].filter(e => e.getClientRects().length).map(e => { const s = getComputedStyle(e); return [s.backgroundColor, s.color]; })""")
    solid = all(re.match(r"rgb\(", bg) and c == "rgb(255, 255, 255)" for bg, c in tags)
    check(solid and len(tags) > 10, "every label / part is a solid tag with white text (%d, %s)" % (len(tags), sorted(set(x[0] for x in tags))))
    check(t.locator(".kx-tag .kx-a, .kx-tag .kx-ga, .kx-a .kx-tag, .kx-ga .kx-tag").count() == 0, "answers are never in a tag")
    check(t.evaluate("getComputedStyle(document.querySelector('.kx-a')).backgroundColor") == "rgba(0, 0, 0, 0)", "…and have no fill")

    # ===== 2. fallback =====
    ws = key(t, "WS40")
    check(t.locator(ws + " .kx, " + ws + " .kx-bad").count() == 0 and t.evaluate("s => document.querySelector(s + ' .pl-in').innerHTML", ws) == "<p>1 C · 2 A · 3 went</p><p><b>Pt2:</b> 4 saw</p>", "a key with no SHAPE line is left exactly as it was")

    # ===== 4. widths =====
    def layout(w, h):
        t.set_viewport_size({"width":w, "height":h}); t.wait_for_timeout(250); open_all(t)
        sp = key(t, "spinner")
        ov = t.evaluate("document.documentElement.scrollWidth - innerWidth")
        wide_kids = t.evaluate("""() => [...document.querySelectorAll('.pl-doc .kx *')].filter(e => e.getClientRects().length && e.getBoundingClientRect().right > innerWidth + 1).length""")
        check(ov <= 0 and wide_kids == 0, "%d: no sideways scrolling (page +%dpx, %d elements past the edge)" % (w, ov, wide_kids))
        tg = t.evaluate("s => { const c = document.querySelector(s + ' .kx-card'), a = c.querySelector('.kx-tag').getBoundingClientRect(), b = c.querySelector('.kx-body').getBoundingClientRect(); return {left: a.right <= b.left, above: a.bottom <= b.top + 1}; }", sp)
        return tg
    for w, h in ((1180, 820), (820, 1180), (390, 844)):
        tg = layout(w, h); narrow = w < 600; sp = key(t, "spinner"); hw = key(t, "HW27")
        check(tg["above"] if narrow else tg["left"], "%d: the card tag is %s the text %s" % (w, "above" if narrow else "left of", tg))
        a, q, cl = px(t, sp + " .kx-a"), px(t, sp + " .kx-q"), px(t, sp + " .kx-clue")
        check((a, q, cl) == ((18, 16, 15) if narrow else (22, 17, 15)), "%d: answer / Q / clue %s / %s / %s px" % (w, a, q, cl))
        check(px(t, hw + " .kx-ga") == (18 if narrow else 22), "%d: grid answers %spx" % (w, px(t, hw + " .kx-ga")))
        r = rows(t, hw + " .kx-gt:nth-of-type(3)")
        want = [["T", "1", "2", "3", "4", "5"], ["T", "6", "7", "8", "9", "10"], ["T", "11", "12"]] if narrow else [["T"] + [str(i) for i in range(1, 11)], ["T", "11", "12"]]
        check(r == want, "%d: Part C rows %s (part tag repeated on each row)" % (w, r))
        widths = t.evaluate("s => [...document.querySelectorAll(s + ' .kx-gt:nth-of-type(3) .kx-cell')].map(c => Math.round(c.getBoundingClientRect().width))", hw)
        check(max(widths) - min(widths) <= 1, "%d: equal-width cells %s" % (w, sorted(set(widths))))
        t.evaluate("s => document.querySelector(s).scrollIntoView()", sp); t.wait_for_timeout(100)
        t.screenshot(path=os.path.join(HERE, "shots", "keys_%d.png" % w), full_page=True)
    t.set_viewport_size({"width":1180, "height":820})

    # ===== 2b. a whole plan from before 2 Dec renders exactly as before =====
    t.click("[data-a=home]"); open_plan(t, "Leo · LP313"); new_html = t.inner_html(".pl-doc")
    oa = old_app()
    if oa:
        t2 = tpage(b.new_context(viewport={"width":1180, "height":820}), errs, oa); open_plan(t2, "Leo · LP313")
        check(t2.inner_html(".pl-doc") == new_html, "Lucas LP313 (before 2 Dec): the Plan tab's HTML is identical to the app at %s" % BEFORE)
        t2.click("[data-a=home]"); open_plan(t2, "Lin · LP40")
        old_ws = t2.evaluate("s => document.querySelector(s + ' .pl-in').innerHTML", key(t2, "WS40"))
        check(old_ws == "<p>1 C · 2 A · 3 went</p><p><b>Pt2:</b> 4 saw</p>", "…and the old-style WS40 key looked the same there")
    else: check(False, "could not read app/index.html at %s (git)" % BEFORE)
    check("kx" not in new_html, "…no key markup in an old plan")

    # ===== 5. teacher only: the class link page, with a live game on, holds / shows / receives none of the keys =====
    t.click("[data-a=home]"); go_lesson(t, "Lin · LP40"); t.wait_for_selector(".head h2")
    t.click("#clsBar [data-a=clink]"); t.wait_for_selector("#slinkUrl"); clink = t.input_value("#slinkUrl"); t.click("[data-a=clink-close]")
    REC = "window.__BC=[]; (function(){ const O = window.BroadcastChannel; window.BroadcastChannel = function(n){ const c = new O(n); c.addEventListener('message', e => window.__BC.push(JSON.stringify(e.data))); return c; }; })();"
    s = ctx.new_page(); s.on("pageerror", lambda e: errs.append("S: " + str(e))); s.add_init_script(REC)
    s.route("**/*", lambda r: r.fulfill(body=MOCK, content_type="application/javascript") if r.request.url.endswith("supabase.js") else (r.fulfill(body=APP2, content_type="text/html") if "/lesson-games/" in r.request.url else r.abort()))
    s.goto(clink); s.wait_for_timeout(900)
    t.click("[data-a=play][data-g=g1]"); t.wait_for_timeout(900)
    secrets = ["She didn't look around", "watching the battle", "SHAPE", "spread A4", "一隻貓", "Key — HW27", "kx-"]
    held = s.evaluate("JSON.stringify({ smode: __T.SMODE, packs: __T.PACKS, ui: __T.UI, bc: window.__BC })") + s.inner_text("body")
    check(s.evaluate("window.__BC.length") > 0, "leak check is live: the class link page received live messages")
    check(not [x for x in secrets if x in held], "class link: nothing of the keys in what the student page holds, shows or receives %s" % [x for x in secrets if x in held])
    check(not [x for x in secrets if x in t.evaluate("JSON.stringify(__T.UI.run || {}) + JSON.stringify(__T.PACKS)")], "…nor in the teacher's game state or packs")
    s.close()

    check(not errs, "no page errors %s" % errs)
    b.close()
done()
