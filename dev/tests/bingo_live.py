"""22 Dec: live Bingo on two screens, Sam on his phone and the student(s) on the iPad seat.
  - the student's screen (seat / class link): the caller and the student card(s) only, never the teacher's card; a pair
    keeps a card each side of the caller (play3 duo); First call / Next call and tapping their own squares stay theirs;
    no Show the word, Keep going or Finish
  - the teacher's screen: caller and marking on top, then the tabs My card (the teacher's card, default) / Student's card
    (Student cards for a pair, read-only); the tab is this screen's alone (not in run.st, nothing sent, the iPad unchanged)
  - a student's find → Good sentence / Not right yet above My card on Sam's phone; Sam stamps his own card; the Bingo!
    banner for Teacher on both screens, Keep going / Finish on the teacher's only
  - ⚙ in live play: Calls only / Cards on screen; Calls only → the iPad shows just the caller, Sam keeps his tabs
  - the seat gone (after the hold): back to the one-screen Bingo exactly (no tabs)
  - phone 390×844: nothing wider than the screen; iPad landscape and desktop too
bf.py keeps the one-screen layouts; live.py / turns.py the class-link Bingo."""
import os
import lg
lg.APP = lg.APP.replace("var SEAT_HOLD = 90000;", "var SEAT_HOLD = 3000;", 1)
lg.APP = lg.APP.replace("window.__T={", "window.__T={get RUN(){return UI.run},get BG_TAB(){return BG_TAB},", 1)
from lg import *
TODAY = __import__("datetime").date.today().isoformat()
RH, RC = "d" * 32, "e" * 32
words = ["apple", "bread", "chair", "dog", "egg", "fish", "goat", "hat", "ink", "jam", "kite", "lamp", "moon", "nest", "owl", "pen", "queen", "rug"]
def bingo(gid, cards, lines=1): return {"id":gid, "type":"bingo", "title":"Bingo", "block":"\n".join(words), "options":{"size":3, "call":"word", "claim":True, "cards":cards, "code":"LIVE1", "show":"student", "self":True, "lines":lines}}
hannah = {"id":"hannah-lp5", "student":"Hannah", "lp":5, "title":"Hannah · LP5", "date":TODAY, "updatedAt":"x", "liveRoom":RH, "games":[bingo("g1", "Hannah")]}
pair = {"id":"jl-lp28", "student":"Cathy & Lily", "lp":28, "title":"JL · LP28", "date":TODAY, "updatedAt":"x", "liveRoom":RC, "games":[bingo("g3", "Cathy & Lily", 3)]}
db = seed_db([hannah, pair], students=[{"id":"cathy-lily", "name":"Cathy & Lily", "updatedAt":"x"}])
PHONE, IPAD = {"width":390, "height":844}, {"width":1180, "height":820}
def ev(pg, js, arg=None): return pg.evaluate(js, arg)
def wait_room(pg, r, ms=6000):
    try: pg.wait_for_function("r => __T.LIVE.room === r && __T.LIVE.chan", arg=r, timeout=ms); return True
    except Exception: return False
def to_lesson(t, title):
    if ev(t, "__T.UI.view") == "play": t.click("[data-a=lesson]"); t.wait_for_timeout(250)
    if t.locator("[data-a=home]").count(): t.click("[data-a=home]"); t.wait_for_timeout(200)
    go_lesson(t, title); t.wait_for_timeout(300)
    if ev(t, "__T.UI.view") == "sheet" and t.locator("[data-a=nav-games]").count(): t.click("[data-a=nav-games]"); t.wait_for_timeout(200)
def discard(t):
    if ev(t, "__T.UI.view") != "play": return
    t.click("[data-a=finish-ask]"); t.wait_for_timeout(150)
    if t.locator("[data-a=discard]").count(): t.click("[data-a=discard]")
    t.wait_for_timeout(300)
def heads(pg): return pg.locator(".card-head span:first-child").all_text_contents()
def st(pg): return ev(pg, "__T.RUN && JSON.stringify((({_animating,_rev,spinning,drop,nope,fresh,...o})=>o)(__T.RUN.st))")
def same(t, s, ms=6000):
    end = __import__("time").time() + ms / 1000
    while __import__("time").time() < end:
        if st(t) and st(t) == st(s): return True
        t.wait_for_timeout(200)
    return False
def wide(pg):
    """Anything sideways off the screen (the page or an element), outside pop-ups."""
    return ev(pg, """() => { const W = innerWidth, out = []; if (document.documentElement.scrollWidth > W + 1) out.push('page wide ' + document.documentElement.scrollWidth);
      document.querySelectorAll('#app *').forEach(e => { const r = e.getBoundingClientRect(); if (!r.width || e.closest('.overlay') || getComputedStyle(e).visibility === 'hidden') return; if (r.right > W + 2 || r.left < -2) out.push(e.tagName + '.' + e.className + ' ' + Math.round(r.left) + '-' + Math.round(r.right)); });
      return out.slice(0, 5); }""")
def cur_word(pg): return ev(pg, "(()=>{const g=__T.RUN.st;return g.current?g.items[g.current.idx].w:''})()")
def on_card(pg, k, w): return ev(pg, "([k,w])=>{const g=__T.RUN.st;return g.cards[k].some(i=>i>=0&&g.items[i].w===w)}", [k, w])
def tap_word(pg, w): pg.click(".card [data-a=bg-tap]:has(.w:text-is('%s'))" % w)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = b.new_context(viewport=IPAD); errs = []
    t = teacher(ctx, db, errs); t.wait_for_selector("#stuSec", timeout=8000)
    url = make_seat(t)
    s = seat_device(ctx, url, errs)
    t.set_viewport_size(PHONE)
    to_lesson(t, "Hannah · LP5"); check(wait_room(s, RH), "the seat follows Hannah's lesson")
    t.wait_for_timeout(500); t.click("[data-a=play][data-g=g1]")
    s.wait_for_selector(".card", timeout=6000); t.wait_for_selector(".bgtabs", timeout=6000); s.wait_for_timeout(400)
    # ---- the student's iPad: caller + Hannah's card, never the teacher's
    check(heads(s) == ["Hannah"] and s.locator(".card.teacher").count() == 0, "iPad: Hannah's card only, no Teacher card (%s)" % heads(s))
    check(s.locator(".bgtabs").count() == 0 and s.locator("[data-a=bg-next]").count() == 1, "iPad: no tabs; First call is there")
    check(s.locator("[data-a=bg-tap]").count() == 9, "iPad: Hannah can tap her own squares")
    # ---- Sam's phone: caller, then My card (Teacher) by default
    check(t.locator("[data-a=bg-tab][data-v=me][aria-selected=true]").count() == 1 and heads(t) == ["Teacher"], "phone: My card tab open by default, the Teacher card (%s)" % heads(t))
    check(t.locator("[data-a=bg-tab][data-v=stu]").inner_text().startswith("Student’s card"), "phone: a Student’s card tab")
    yb, yt = ev(t, "document.querySelector('.ball').getBoundingClientRect().top"), ev(t, "document.querySelector('.bgtabs').getBoundingClientRect().top")
    check(yb < yt, "phone: the caller is above the tabs")
    w = wide(t); check(not w, "phone at the start: nothing sideways off the screen %s" % w)
    t.screenshot(path=os.path.join(HERE, "shots", "bingo_live_phone_start.png")); s.screenshot(path=os.path.join(HERE, "shots", "bingo_live_ipad_start.png"))
    # ---- the student calls and finds a word on her card
    s.click("[data-a=bg-next]"); check(same(t, s), "the iPad's First call reaches the phone")
    for _ in range(18):
        wd = cur_word(s)
        if on_card(s, 0, wd): break
        s.click("[data-a=bg-next]"); same(t, s)
    check(on_card(s, 0, wd), "a call on Hannah's card (%s)" % wd)
    s_html0 = s.inner_html(".bgwrap")
    tap_word(s, wd); check(same(t, s), "Hannah taps it on the iPad")
    t.wait_for_selector("[data-a=bg-res][data-o=ok]", timeout=4000)
    check(ev(t, "document.querySelector('[data-a=bg-res]').getBoundingClientRect().bottom < document.querySelector('.bgtabs').getBoundingClientRect().top"), "phone: Good sentence / Not right yet right above My card")
    check(t.locator("[data-a=bg-res][data-o=bad]").count() == 1, "phone: Not right yet too")
    check(s.locator("[data-a=bg-res]").count() == 0, "iPad: no marking buttons")
    w = wide(t); check(not w, "phone with the marking buttons: nothing sideways off the screen %s" % w)
    t.screenshot(path=os.path.join(HERE, "shots", "bingo_live_phone_mark.png"))
    t.click("[data-a=bg-res][data-o=ok]"); check(same(t, s), "Good sentence reaches the iPad")
    check(ev(s, "__T.RUN.st.res[0].claimed") == 1 and s.locator(".card .cell.on").count() >= 1, "Hannah's square is stamped on the iPad")
    # Sam stamps his own card: an uncalled word shakes, a called one stamps (synced, the iPad doesn't change layout)
    called = ev(t, "(()=>{const g=__T.RUN.st;return g.called.concat(g.current?[g.current.idx]:[]).map(i=>g.items[i].w)})()")
    mine = [x for x in called if on_card(t, ev(t, "__T.RUN.st.tk"), x)]
    unc = ev(t, "(()=>{const g=__T.RUN.st,c=g.called.concat(g.current?[g.current.idx]:[]);return g.cards[g.tk].filter(i=>i>=0&&c.indexOf(i)<0).map(i=>g.items[i].w)})()")
    if unc: tap_word(t, unc[0]); t.wait_for_timeout(200); check(ev(t, "__T.RUN.st.marks[__T.RUN.st.tk].length") == 0, "My card: an uncalled word isn't stamped")
    while not mine:
        t.click("[data-a=bg-next]"); same(t, s)
        wd = cur_word(t)
        if on_card(t, ev(t, "__T.RUN.st.tk"), wd): mine = [wd]
    tap_word(t, mine[0]); check(same(t, s), "Sam stamps %s on My card: synced" % mine[0])
    check(t.locator(".card.teacher .cell.on").count() == 1 and ev(s, "__T.RUN.st.marks[__T.RUN.st.tk].length") == 1, "the stamp shows on My card and is in the shared game")
    check(heads(s) == ["Hannah"] and s.locator(".card.teacher").count() == 0, "…and the iPad still shows only Hannah's card")
    # the Student's card tab: a look at Hannah's board, read-only, this screen only
    st0, sent0, ui0 = st(t), ev(t, "__T.LIVE.sent"), ev(t, "localStorage.getItem('lessonGames.ui.v2')")
    t.click("[data-a=bg-tab][data-v=stu]"); t.wait_for_timeout(300)
    check(heads(t) == ["Hannah"] and t.locator(".card .cell.on").count() >= 1, "phone: Student’s card shows Hannah's board with her claimed square (%s)" % heads(t))
    check(t.locator(".card [data-a=bg-tap]").count() == 0, "…read-only on Sam's phone")
    check(st(t) == st0 and ev(t, "__T.LIVE.sent") == sent0 and "stu" not in ev(t, "JSON.stringify(__T.RUN.st)").replace('"stu', ''), "the tab is not in the game state and nothing was sent")
    check(ev(t, "__T.BG_TAB.v") == "stu" and "BG_TAB" not in (ev(t, "localStorage.getItem('lessonGames.ui.v2')") or ""), "the tab lives on this screen only")
    check(heads(s) == ["Hannah"] and s.locator(".card.teacher").count() == 0, "iPad unchanged by the tab")
    check(t.locator("[data-a=bg-tab][data-v=stu] .tabn").count() == 1, "the tab shows how many squares she has")
    w = wide(t); check(not w, "phone, Student’s card: nothing sideways off the screen %s" % w)
    t.screenshot(path=os.path.join(HERE, "shots", "bingo_live_phone_stu.png"))
    t.click("[data-a=bg-tab][data-v=me]"); t.wait_for_timeout(200)
    check(heads(t) == ["Teacher"], "back to My card")
    # ---- ⚙ in live play
    t.click("[data-a=settings]"); t.wait_for_selector(".setpop")
    opts = t.locator("[data-a=bg-show] b").all_text_contents()
    check(opts == ["Calls only", "Cards on screen"] and t.locator("[data-a=bg-self]").count() == 1, "⚙ live: On screen is Calls only / Cards on screen; Students mark their own squares kept (%s)" % opts)
    t.click("[data-a=bg-show][data-v=call]"); same(t, s); s.wait_for_timeout(300)
    check(s.locator(".card").count() == 0 and s.locator(".ball").count() == 1, "Calls only: the iPad shows just the caller")
    check(t.locator(".bgtabs").count() == 1 and heads(t) == ["Teacher"], "…and Sam keeps My card")
    t.click("[data-a=bg-show][data-v=student]"); same(t, s); s.wait_for_timeout(300)
    check(heads(s) == ["Hannah"], "Cards on screen: Hannah's card back on the iPad")
    t.click(".overlay [data-a=settings]"); t.wait_for_timeout(200)
    # ---- Sam gets a line: Bingo! on both screens, the choice on Sam's only
    for _ in range(20):
        if ev(t, "!!__T.RUN.st.banner"): break
        if t.locator("[data-a=bg-next]:not([disabled])").count() == 0 and t.locator("[data-a=bg-res][data-o=ok]").count(): t.click("[data-a=bg-res][data-o=ok]"); same(t, s)
        t.click("[data-a=bg-next]"); same(t, s)
        if ev(t, "__T.UI.view") != "play": break
        wd = cur_word(t)
        if wd and on_card(t, ev(t, "__T.RUN.st.tk"), wd) and t.locator(".card.teacher [data-a=bg-tap]:has(.w:text-is('%s'))" % wd).count(): tap_word(t, wd); same(t, s)
    check(ev(t, "__T.RUN.st.banner && __T.RUN.st.banner.k === __T.RUN.st.tk"), "Sam's line on My card: the Bingo! banner is the Teacher's")
    s.wait_for_selector(".overlay .big", timeout=4000)
    check("Teacher" in s.inner_text(".overlay") and s.locator("[data-a=bg-keep], [data-a=finish]").count() == 0, "iPad: Bingo! for Teacher, no Keep going / Finish: %s" % s.inner_text(".overlay").replace("\n", " "))
    check("Teacher" in t.inner_text(".overlay") and t.locator(".overlay [data-a=bg-keep]").count() == 1 and t.locator(".overlay [data-a=finish]").count() == 1, "phone: Bingo! for Teacher with Keep going / Finish")
    t.screenshot(path=os.path.join(HERE, "shots", "bingo_live_phone_bingo.png"))
    t.click("[data-a=bg-keep]"); check(same(t, s) and not ev(s, "!!__T.RUN.st.banner"), "Keep going clears it on both")
    # ---- iPad landscape and desktop for Sam's screen too
    for vw, nm in [(IPAD, "ipad"), ({"width":1440, "height":900}, "desktop")]:
        t.set_viewport_size(vw); t.wait_for_timeout(400)
        w = wide(t); check(not w and heads(t) == ["Teacher"], "teacher's screen on %s: My card, nothing sideways %s" % (nm, w))
        t.screenshot(path=os.path.join(HERE, "shots", "bingo_live_t_%s.png" % nm))
    t.set_viewport_size(PHONE)
    # ---- the seat goes: after the hold, the one-screen Bingo as before
    s.close(); t.wait_for_timeout(4000)
    check(t.locator(".bgtabs").count() == 0 and heads(t) == ["Hannah"], "seat gone: back to the one-screen layout (%s)" % heads(t))
    discard(t)
    # ---- a pair on the iPad
    s = seat_device(ctx, url, errs)
    to_lesson(t, "JL · LP28"); check(wait_room(s, RC), "the seat follows Cathy & Lily's lesson")
    t.wait_for_timeout(500); t.click("[data-a=play][data-g=g3]")
    s.wait_for_selector(".card", timeout=6000); t.wait_for_selector(".bgtabs", timeout=6000); s.wait_for_timeout(400)
    check(heads(s) == ["Cathy", "Lily"] and s.locator(".play3.duo").count() == 1 and s.locator(".card.teacher").count() == 0, "iPad: a card each side of the caller, no Teacher card (%s)" % heads(s))
    check(heads(t) == ["Teacher"] and t.locator("[data-a=bg-tab][data-v=stu]").inner_text().startswith("Student cards"), "phone: My card, and a Student cards tab")
    t.click("[data-a=bg-tab][data-v=stu]"); t.wait_for_timeout(300)
    check(heads(t) == ["Cathy", "Lily"] and t.locator(".card [data-a=bg-tap]").count() == 0, "Student cards: both boards, read-only (%s)" % heads(t))
    w = wide(t); check(not w, "phone, both student cards: nothing sideways %s" % w)
    t.screenshot(path=os.path.join(HERE, "shots", "bingo_live_phone_pair.png")); s.screenshot(path=os.path.join(HERE, "shots", "bingo_live_ipad_pair.png"))
    s.click("[data-a=bg-next]"); check(same(t, s), "the pair's First call reaches the phone")
    check(heads(t) == ["Cathy", "Lily"], "the open tab stays open across a call")
    discard(t); s.close()
    check(not errs, "no page errors %s" % errs[:3])
done()
