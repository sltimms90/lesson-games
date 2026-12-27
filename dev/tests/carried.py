"""27 Dec 2026: the "carried" mark on the end check. The button on "End check …" score lines (label, not the Main tag) and
on the Main judge line of the last Close block, nowhere else; carried / not done / met · part · not clear each other; what
Phase B reads (rsBuildDoc and the saved sheet); groups; the red Close cue; two devices; nothing on any student page, in a
link or in a live message. The layout is fit.py's "carried" section."""
import re
exec(open("cues.py").read().split("with sync_playwright() as p:")[0].split('"""', 2)[2])
lg.APP = lg.APP.replace("window.__T={", "window.__T={rsBuildDoc:rsBuildDoc,rsDoc:rsDoc,getPack:getPack,rsLayout:rsLayout,rsMerge:rsMerge,", 1)
CAR = "↪ carried to the next lesson"
def sc(label, tag="Main · 3+", n=4): return {"type":"score", "label":label, "tag":tag, "n":n}
def jd(tag): return {"type":"judge", "tag":tag}
def sheet(close, arrival=None, **k):
    s = spec(blocks=[{"label":"0 Arrival", "mins":12, "lines":[{"type":"cue", "label":"0A Hello"}] + (arrival or [])}, {"label":"1 SPINE Toy Spy", "mins":53, "lines":[{"type":"cue", "label":"1A Look"}, jd("Main · asks alone")]},
        {"label":"4 Close", "mins":8, "lines":close}, {"label":"Buffer", "mins":2, "lines":[]}]); s.update(k); return s
def line(t, text): return t.locator(".rs-ln", has_text=text)
def car(t, text): return line(t, text).locator("[data-a=rs-car]")
def on(l): return l.get_attribute("aria-pressed") == "true"
def doc(t): return t.evaluate("() => __T.rsBuildDoc(__T.getPack('cue'), __T.rsDoc('cue'))")
def row(d, text): return [r for r in d["rows"] if text in r["label"]][0]
def gap(d, text): return any(text in g for g in d["gaps"]), text in d["summary"].split("UNMARKED")[-1] if "UNMARKED" in d["summary"] else False

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    print("== which lines")
    yes = ["End check WS269 p.2", "End check", "4 End check", "8 End check p.2", "3B end CHECK", "End check: 4 animals", "END CHECK BOX D (cut BOX B first)"]
    no = ["Carried end check LP111 WS111 p.3", "HW196 p.1", "Batch 18 spelling test", "2C Stamps", "End checks and more", "The end check", "4 Glossary"]
    ctx, t, errs = opened(b, sheet([sc(x) for x in yes + no] + [jd("Main · 3/3 described"), jd("Sub 1 · says why")], [sc("Carried end check LP61", "Main LP61 · 3+")]))
    got = t.evaluate("[...document.querySelectorAll('.rs-ln')].filter(e => e.querySelector('[data-a=rs-car]')).map(e => (e.querySelector('.rs-sc-top b') || e.querySelector('.rs-tag')).textContent)")
    check(got == yes + ["Main · 3/3 described"], "the button is on the end checks and the Close's Main judge line only: %s" % got)
    check(t.locator("[data-a=rs-nd]").count() == len(yes + no) + 1, "every score line still has not done"); check(not errs, "no page errors %s" % errs[:2]); ctx.close()
    two = sheet([{"type":"app", "label":"4A Spy Hangman", "game":"g1"}, jd("Main · 3/3")]); two["blocks"].insert(1, {"label":"2 Close-out: the circles", "mins":0, "lines":[jd("Main · circles")]})
    ctx, t, errs = opened(b, two); check(t.locator("[data-a=rs-car]").count() == 1 and car(t, "Main · 3/3").count() == 1, "two Close labels: the last one's judge line"); ctx.close()

    print("== a score line: taps and the reading")
    ctx, t, errs = opened(b, sheet([sc("End check WS62 p.7"), {"type":"box", "text":"homework set"}])); E = "End check WS62"
    d = doc(t); check(row(d, E)["mark"] == "[blank] — no mistakes written" and gap(d, E) == (True, True) and "carried" not in row(d, E), "blank: as before, a gap %s" % row(d, E))
    line(t, E).locator("[data-a=rs-nd]").click(); d = doc(t); check(row(d, E)["mark"] == "✗ not done" and gap(d, E) == (False, False) and "carried" not in row(d, E), "not done: as before")
    car(t, E).click(); d = doc(t); m = d["marks"]
    check(on(car(t, E)) and not on(line(t, E).locator("[data-a=rs-nd]")) and [k[-2:] for k in m if E or k] == [".c"] and list(m.values()) == ["y"], "carried clears not done; the mark is <k>.c = y %s" % m)
    check(row(d, E)["mark"] == CAR and row(d, E)["carried"] is True and gap(d, E) == (False, False) and "End check WS62 p.7 __/4 [Main · 3+]: " + CAR in d["summary"], "Phase B reads it carried, never asked %s" % row(d, E))
    check(sum("carried" in r for r in d["rows"]) == 1 and set(d) == {"id","packId","student","lp","date","updatedAt","marks","mt","finished","finishedAt","rows","gaps","summary","_gapKeys"}, "one row has it; the document has no new field")
    check(float(t.evaluate("getComputedStyle(document.querySelector('.rs-score .rs-num')).opacity")) < .5, "the score boxes are greyed")
    line(t, E).locator("[data-a=rs-nd]").click(); check(not on(car(t, E)) and list(doc(t)["marks"].values()) == ["n"], "not done clears carried")
    line(t, E).locator("[data-a=rs-nd]").click(); t.fill(".rs-score .rs-num input", "3"); t.fill(".rs-score > .rs-in", "4: he go"); car(t, E).click(); d = doc(t)
    check("3" in d["marks"].values() and "4: he go" in d["marks"].values() and row(d, E)["mark"] == CAR and "he go" not in d["summary"], "a typed score and mistakes stay in the marks, not in the reading")
    t.locator(".rs-blk", has_text="4 Close").locator(".rs-skip").click(); check(row(doc(t), E)["mark"] == CAR, "a skipped Close still reads carried"); t.locator(".rs-blk", has_text="4 Close").locator(".rs-skip").click()
    t.wait_for_timeout(1200); s = t.evaluate("__MOCK.db.sheets.cue.data"); check(row(s, E) == dict(row(d, E)) and s["marks"] == d["marks"], "saved to the sheet the same way")
    car(t, E).click(); d = doc(t); check(not on(car(t, E)) and row(d, E)["mark"] == "3/4 — mistakes: 4: he go" and "carried" not in row(d, E), "a second tap clears it: the score is back %s" % row(d, E))
    check(not errs, "no page errors %s" % errs[:2]); ctx.close()

    print("== the app's end check: the Main judge line")
    ctx, t, errs = opened(b, sheet([{"type":"app", "label":"4A Spy Hangman · End check", "game":"g1"}, jd("Main · 3/3")])); J = "Main · 3/3"
    met = line(t, J).locator("[data-v=met]"); d = doc(t); check(row(d, J)["mark"] == "(?)" and gap(d, J)[0], "blank: as before")
    met.click(); check(row(doc(t), J)["mark"] == "met", "met: as before"); car(t, J).click(); d = doc(t)
    check(on(car(t, J)) and not on(met) and list(d["marks"].values()) == ["y"] and row(d, J)["mark"] == CAR and row(d, J)["carried"] is True and gap(d, J) == (False, False), "carried clears met and reads the same %s" % row(d, J))
    line(t, J).locator("[data-v=part]").click(); check(not on(car(t, J)) and row(doc(t), J)["mark"] == "part", "part clears carried"); car(t, J).click(); car(t, J).click(); check(doc(t)["marks"] == {}, "a second tap clears it")
    check(not errs, "no page errors %s" % errs[:2]); ctx.close()

    print("== a group")
    ctx, t, errs = opened(b, sheet([sc("End check"), jd("Main · 3/3")], group=["C", "L"]))
    check(car(t, "End check").count() == 1 and car(t, J).count() == 1, "one button a line, not one a student")
    for v in ("met", "not"): line(t, J).locator("[data-v=%s]" % v).nth(0 if v == "met" else 1).click()
    car(t, J).click(); car(t, "End check").click(); d = doc(t)
    check(sorted(k[-2:] for k in d["marks"]) == [".c", ".c"] and row(d, "End check")["mark"] == CAR and row(d, J)["mark"] == CAR, "one mark each; both students' judgements cleared %s" % d["marks"])
    line(t, J).locator("[data-v=met]").nth(1).click(); check(row(doc(t), J)["mark"] == "C (?) · L met", "one student's met clears carried"); ctx.close()

    print("== the red Close cue")
    for name, close, text in [("score line", [sc("End check")], "End check"), ("judge line", [jd("Main · 3/3")], J)]:
        ctx, t, errs = opened(b, sheet(close)); line(t, "1A Look").locator("[data-a=rs-tick]").click(); move(ctx, t, "15:21"); c0 = cues(t); car(t, text).click(); t.wait_for_timeout(80); c1 = cues(t); car(t, text).click(); t.wait_for_timeout(80)
        check(c0 == [NOW] and c1 == [] and cues(t) == [NOW], "%s: carried clears it, taking it back brings it back %s" % (name, [c0, c1])); ctx.close()

    print("== phone and iPad")
    ctx = b.new_context(viewport={"width":1180, "height":820}, has_touch=True); at(ctx, "14:20"); errs = []; db = seed_db([pk(sheet([sc("End check")]))], [{"id":"zed", "name":"Zed"}]); two = []
    for i in range(2):
        g = ctx.new_page(); g.on("pageerror", lambda e: errs.append(str(e))); g.add_init_script("window.__MOCK = %s;" % json.dumps({"db":db, "session":{"user":{"email":"t@x"}}, "share":"car", "delay":200, "echo":300}))
        route(g); g.goto("https://sltimms90.github.io/lesson-games/app/"); g.wait_for_selector("#setSec, main.rs"); g.evaluate("() => { __T.UI.packId = 'cue'; }"); view(g, "rs-open"); g.wait_for_selector("main.rs"); two.append(g)
    ipad, phone = two; car(ipad, "End check").click(); ipad.wait_for_timeout(2500); check(on(car(phone, "End check")), "carried on the iPad shows on the phone")
    line(phone, "End check").locator("[data-a=rs-nd]").click(); phone.wait_for_timeout(2500); check(not on(car(ipad, "End check")) and on(line(ipad, "End check").locator("[data-a=rs-nd]")), "not done on the phone clears it on the iPad")
    both = ipad.evaluate("""() => { const p = __T.getPack('cue'), k = __T.rsLayout(p.runsheet)[2].lines[0].key, r = (x, c) => { const a = { marks:{}, mt:{} }, b = { marks:{}, mt:{} };
      a.marks[k + '.x'] = 'n'; a.mt[k + '.x'] = x; b.marks[k + '.c'] = 'y'; b.mt[k + '.c'] = c; return __T.rsBuildDoc(p, __T.rsMerge(a, b).doc).rows.filter(q => q.label.startsWith('End check'))[0].mark; }; return [r(1, 2), r(2, 1)]; }""")
    check(both == [CAR, "✗ not done"], "each set on a different device before they synced: the newer one counts %s" % both); check(not errs, "no page errors %s" % errs[:2]); ctx.close()

    print("== leaks")
    WIRE = "(() => { window.__wire = []; const P = BroadcastChannel.prototype.postMessage; BroadcastChannel.prototype.postMessage = function(m){ try{ if(this.name !== 'mockseats') window.__wire.push(JSON.stringify(m)); }catch(e){} return P.apply(this, arguments); }; })();"
    BAD = re.compile(r"carried|rs-car|end check|WS62", re.I)
    ctx, t, errs = opened(b, sheet([sc("End check WS62 p.7"), jd("Main · 3/3")]), "15:20", init=WIRE); car(t, E).click(); car(t, J).click(); t.wait_for_timeout(1200)
    seat = make_seat(t); t.evaluate("() => { __T.UI.packId = 'cue'; }"); view(t, "nav-games")
    t.evaluate("document.querySelector('#clsBar [data-a=clink]').click()"); t.wait_for_selector("#slinkUrl"); cls = t.input_value("#slinkUrl"); t.click("[data-a=clink-close]")
    menu_click(t, "[data-a=slink][data-g=g1]"); t.wait_for_selector("#slinkUrl"); hw = t.input_value("#slinkUrl"); t.keyboard.press("Escape")
    if t.locator("[data-a=slink-close]").count(): t.click("[data-a=slink-close]")
    pages = [("class link", student(ctx, cls, errs)), ("student iPad link", seat_device(ctx, seat, errs)), ("homework link", student(ctx, hw, errs))]
    t.wait_for_timeout(1500); view(t, "rs-open"); car(t, E).click(); car(t, E).click(); view(t, "nav-games"); t.click("[data-a=play][data-g=g2]"); t.wait_for_timeout(2500)
    for name, s in pages:
        body = s.evaluate("document.documentElement.outerHTML.replace(/<script[^]*?<\\/script>/g, '').replace(/<style[^]*?<\\/style>/g, '')"); store = s.evaluate("JSON.stringify([Object.assign({}, localStorage), Object.assign({}, sessionStorage), __T.UI, location.href, __T.PACKS])")
        check(not BAD.search(body) and not BAD.search(store), "%s: nothing in the page or what it keeps %s" % (name, (BAD.findall(body) + BAD.findall(store))[:3]))
    check(pages[0][1].locator("#spIn").count() + pages[1][1].locator("#spIn").count() == 2, "the class link and the iPad really were showing the game")
    data = json.dumps(t.evaluate("u => __T.unpackData(u.split('#s=')[1])", hw), ensure_ascii=False); check("castle" in data and not BAD.search(data), "the homework link, unpacked, has none of it")
    wire = "\n".join(t.evaluate("window.__wire")); check(len(wire) > 500 and not BAD.search(wire), "no live message carries it (%d characters checked)" % len(wire))
    check(not errs, "no page errors %s" % errs[:3]); ctx.close(); b.close()
done()
