"""The design rules in dev/DESIGN.md, measured on every screen (dev/walk.py), at the size actually drawn (after fitStage's zoom).

    python3 design_check.py                      everything (8 at a time: most of it is waiting for screens to settle)
    python3 design_check.py tokens               only the style sheet: sizes, gaps, radii, colours are tokens
    python3 design_check.py --seed normal --sizes ipad,phone --looks bright     a quick look (about a minute)
    python3 design_check.py lesson play1 --seed normal --only run-sheet -v

Fails on: sideways scrolling anywhere, any scrolling of a game on the landscape iPad or desktop; something sticking out of
the screen; a game's name squeezed in beside the buttons on Sam's phone; the "Marked" message over a button, or its undo too small;
two main buttons in the Finish pop-up; the Chalkboard's shading starting again part-way down; text cut off with no ellipsis; a tap target under 44 px, or closer than 8 px to the next, or two on top of each other;
text under the smallest sizes; contrast under 4.5 (3 for large text and control outlines), in every look; a font size, gap,
radius or colour that isn't a token. Phones and split view with the stress seed: NOTE, not FAIL (as in fit.py). So are sizes in a game that fitStage
made smaller to fit the screen (no scrolling wins), except on the landscape iPad with the normal seed. A game zoomed below
0.75 on the iPad with the normal seed is a NOTE too. Exemptions are listed here, each with its reason. The slides' previews on Sam's phone (.sw-prev, .sw-mini) are a
small picture of the student's screen, so its text has no smallest size; the slides' Back / Next bar (.sw-nav) stays put while the list scrolls under it."""
import argparse, collections, os, re, subprocess, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
from playwright.sync_api import sync_playwright
import walk as W

# Squares of a board: their size is the board's, and a board may be 10 across. Not held to 44 px / 8 px apart.
BOARD = ".cell, .bs-c, .bs-h, .ty-box, .ty-in, .ty-h, .cw-c, .key, .td-map canvas, .sn-board, .bcard, .td-c, .td-menu"
# .td-menu (the build menu over the Tower Defence map): td.py holds it clear of the path, on every map, which leaves no room for wider gaps.
# Joined on purpose: the parts of one segmented control, and full-width rows of a list (a line between them, not a gap).
JOINED = ".seg, .rs-seg, .list, .pl-out, .pl-files, .gm-pop, .cw-clues, .sp-all"
# Small print inside a board or a playing card, drawn to the board's own scale.
MARKS = ".bs-h, .ty-h, .bs-c, .ty-box, .cw-c, .cell, .hlc, .sn-tok, .sn-prev, .td-c, .bcard, .mini, .ball, .wheel, .die, .pb-badge, .calledbar, .reel, .wh-mole, .sn-chip .th, .cue-dot, .td-menu"

JS = r"""([size, game, side, stress, only, BOARD, JOINED, MARKS]) => {
 const out = [], W = innerWidth, H = innerHeight, de = document.documentElement;
 const top = [...document.querySelectorAll('.overlay, .spad-ov')].pop(), root = top || document.body;
 const nm = e => { const c = (typeof e.className === 'string' ? e.className : '').trim().split(/\s+/).filter(Boolean).slice(0, 3).join('.'); return e.tagName.toLowerCase() + (c ? '.' + c : '') + (e.dataset && e.dataset.a ? '[' + e.dataset.a + ']' : ''); };
 const where = e => { const p = e.parentElement; return (p && p !== document.body && !e.className ? nm(p) + ' > ' : '') + nm(e); };
 const say = (rule, e, what) => out.push([rule, e ? where(e) : '', what, e ? (e.textContent || e.value || '').trim().slice(0, 40) : '']);
 const zoom = e => e.currentCSSZoom || 1;
 const cs = new Map(), S = e => { let c = cs.get(e); if (!c) cs.set(e, c = getComputedStyle(e)); return c; };
 const seen = e => { if (!e.checkVisibility({ opacityProperty:false, visibilityProperty:true })) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
 const scroller = e => { for (let a = e.parentElement; a && a !== document.body; a = a.parentElement) { const o = S(a); if (/auto|scroll/.test(o.overflowY + o.overflowX) && (a.scrollHeight > a.clientHeight + 1 || a.scrollWidth > a.clientWidth + 1)) return a; } return null; };
 // ---- colour
 const cv = document.createElement('canvas'); cv.width = cv.height = 1; const cx = cv.getContext('2d', { willReadFrequently:true }), memo = {};
 const rgb = s => memo[s] || (memo[s] = (() => { const m = s.match(/^rgba?\(([\d.]+), ([\d.]+), ([\d.]+)(?:, ([\d.]+))?\)$/); if (m) return [+m[1], +m[2], +m[3], m[4] == null ? 1 : +m[4]]; cx.clearRect(0, 0, 1, 1); cx.fillStyle = s; cx.fillRect(0, 0, 1, 1); const d = cx.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; })());
 const over = (a, b) => [0, 1, 2].map(i => a[i] * a[3] + b[i] * (1 - a[3])).concat([1]);
 const lum = c => { const v = c.slice(0, 3).map(x => { x /= 255; return x <= .03928 ? x / 12.92 : Math.pow((x + .055) / 1.055, 2.4); }); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
 const con = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
 const back = e => { // what's behind e's text; null when it's a picture or gradient (the page's own pattern counts as its colour)
   const st = []; for (let a = e; a; a = a.parentElement) { const c = S(a); if (c.backgroundImage !== 'none' && a !== document.body && a !== de) return null; const b = rgb(c.backgroundColor); st.push(b); if (b[3] === 1) break; if (c.position === 'fixed' && b[3] > 0) break; if (c.position === 'absolute' && a.offsetParent && a.previousElementSibling && b[3] < 1 && b[3] > 0) return null; }
   let c = rgb(S(document.body).backgroundColor); for (const b of st.reverse()) c = over(b, c); return c; };
 const fade = e => { let o = 1; for (let a = e; a && a !== document.body; a = a.parentElement) o *= +S(a).opacity; return o; };
 const off = e => !!e.closest(':disabled, label:has(:disabled), [aria-disabled=true], .notmine, .off, .rs-blk.skip .rs-body, .hmlife, .todo, .dim, .gone');
 // ---- scrolling
 if (only !== 'contrast') {
  if (de.scrollWidth > W + 1) say('sideways', null, 'page ' + de.scrollWidth + ' > ' + W);
  if (game && !top && (size === 'ipad' || size === 'desktop') && de.scrollHeight > H + 1) say('game-scrolls', null, 'page ' + de.scrollHeight + ' > ' + H);
 }
 if (/gradient/.test(S(document.body).backgroundImage) && de.dataset.look === 'chalk' && de.getBoundingClientRect().height < H - 1) say('seam', null, 'the shading ends at ' + Math.round(de.getBoundingClientRect().height) + ' of ' + H);
 const ttl = document.querySelector('header.bar:not(.nav) > .t'), hb = ttl && ttl.parentElement;   // a game on Sam's phone: its name on a line of its own, the buttons still on one
 if (game && size === 'phone' && only !== 'contrast' && hb && hb.querySelector(':scope > [data-a=lesson]')) { const r = ttl.getBoundingClientRect(), bs = [...hb.querySelectorAll('.btn')].map(b => b.getBoundingClientRect()); if (r.width < W * .9 || bs.some(b => b.bottom > r.top + 1 || Math.abs(b.top - bs[0].top) > 1)) say('title-line', ttl, Math.round(r.width) + ' px wide, header ' + hb.offsetHeight + ' px high'); }
 if (top && only !== 'contrast' && top.querySelector('[data-a=finish]')) { const m = [...top.querySelectorAll('.btn:not(.ghost, .ok, .no, .danger, .ic)')].filter(seen); if (m.length > 1) say('one-main', m[1], m.map(b => b.textContent.trim()).join(' + ')); }   // the Finish pop-up has one clearly main button
 const all = [...root.querySelectorAll('*')].filter(e => !e.closest('svg') && !/^(SCRIPT|STYLE|OPTION|DATALIST|BR)$/.test(e.tagName) && !e.closest('#print') && seen(e));
 // ---- text: size, contrast, cut off
 for (const e of all) {
  const c = S(e), txt = [...e.childNodes].some(n => n.nodeType === 3 && /[\p{L}\p{N}]/u.test(n.data)), field = /^(INPUT|TEXTAREA|SELECT)$/.test(e.tagName) && !/checkbox|radio|file/.test(e.type || '');
  if (!txt && !field) continue;
  const px = parseFloat(c.fontSize) * zoom(e), bold = +c.fontWeight >= 700, mark = e.closest(MARKS);
  if (only !== 'contrast') {
   const inGame = game && side !== 'T' && e.closest('main.stage') && !top && size === 'ipad' && !stress, sam = size !== 'desktop' && (side === 'T' ? size === 'ipad' && !stress && e.closest('main.stage') : !game && e.closest('main.rs, main.pl'));   // side T: Sam's own screen of a live game
   const min = mark || e.closest('.sw-prev, .sw-mini') ? 0 : field && (size === 'phone') ? 16 : inGame ? 18 : sam ? 16 : 13;
   if (px < min - .05) say('text-size', e, Math.round(px * 10) / 10 + ' < ' + min + (inGame ? ' (in a game)' : sam ? ' (mid-lesson)' : field ? ' (input)' : ''));
   if (/hidden|clip/.test(c.overflowX) && c.textOverflow !== 'ellipsis' && e.scrollWidth > e.clientWidth + 2 && !e.closest('.reel, .calledbar')) say('cut-off', e, e.scrollWidth + ' > ' + e.clientWidth);
   if (e.matches('button, .btn, .cell, .ty-box, .chip, .pill, .rs-tag, .kx-tag') && c.overflowX === 'visible' && e.scrollWidth > e.clientWidth + 2) say('spills', e, e.scrollWidth + ' > ' + e.clientWidth);
  }
  if (!off(e)) {
   const b = back(e); if (b) { let f = rgb(c.color); f = over([f[0], f[1], f[2], f[3] * fade(e)], b); const k = con(f, b), need = px >= 24 || (px >= 18.66 && bold) ? 3 : 4.5; if (k < need - .02) say('contrast', e, k.toFixed(1) + ' < ' + need); }
  }
 }
 // ---- controls
 const sel = 'button, a[href], select, textarea, input, summary, label, [role=button], [data-a]';
 let ctl = all.filter(e => e.matches(sel) && !(e.tagName === 'LABEL' && !e.querySelector('input')) && !/^(HEADER|MAIN)$/.test(e.tagName));
 ctl = ctl.filter(e => !(e.tagName === 'INPUT' && e.closest('label')) && !e.closest('.ro, .livepill, .spad-back') && S(e).pointerEvents !== 'none' && !(e.parentElement && e.parentElement.closest(sel) && ctl.includes(e.parentElement.closest(sel))));
 for (const e of ctl) {
  const c = S(e), bw = parseFloat(c.borderTopWidth) * (c.borderTopStyle === 'none' ? 0 : 1);
  if (bw > 0 && !off(e) && !e.closest(BOARD) && !(e.closest(JOINED) && !e.closest('.seg, .rs-seg'))) { const p = back(e.parentElement); if (p) { const o = fade(e.parentElement) * +c.opacity, m = s => { const x = rgb(s); return over([x[0], x[1], x[2], x[3] * o], p); }; const k = Math.max(con(m(c.borderTopColor), p), con(m(c.backgroundColor), p)); if (k < 2.98) say('outline', e, k.toFixed(1) + ' < 3'); } }
 }
 if (only === 'contrast') return out;
 const fixed = e => { for (let a = e; a; a = a.parentElement) if (S(a).position === 'fixed' && a !== top) return true; return false; }, sticky = e => !!e.closest('header.bar, .sw-nav')   /* .sw-nav: the slides' Back / Next, always on screen; the list scrolls under it */;
 const box = ctl.filter(e => !(top ? false : fixed(e))).map(e => [e, e.getBoundingClientRect()]);
 for (const [e, r] of box) {
  if (e.closest(BOARD) || e.closest('.gst-stripe')) continue;   // the demo guest's one thin line (a test keeps it thin); never on a student's screen
  if (r.width < 43.5 || r.height < 43.5) say('tap-size', e, Math.round(r.width) + '×' + Math.round(r.height));
 }
 for (let i = 0; i < box.length; i++) for (let j = i + 1; j < box.length; j++) {
  const [a, p] = box[i], [b, q] = box[j]; if (q.top > p.bottom + 9 || q.left > p.right + 9 || p.left > q.right + 9 || p.top > q.bottom + 9) continue;
  if (sticky(a) !== sticky(b) || a.contains(b) || b.contains(a)) continue;
  const ox = Math.min(p.right, q.right) - Math.max(p.left, q.left), oy = Math.min(p.bottom, q.bottom) - Math.max(p.top, q.top);
  const pop = !!a.closest('.gm-pop') !== !!b.closest('.gm-pop') || !!a.closest('.td-menu') !== !!b.closest('.td-menu') || !!a.closest('.td-pause') !== !!b.closest('.td-pause'); if (pop) continue;
  if (scroller(a) !== scroller(b)) continue;
  if (ox > 1 && oy > 1) { if (!(a.closest(BOARD) && b.closest(BOARD))) say('overlap', a, 'with ' + where(b)); continue; }
  const ja = a.closest(JOINED); if (ja && ja === b.closest(JOINED)) continue; if (a.closest(BOARD) || b.closest(BOARD) || a.closest('.gst-stripe') || b.closest('.gst-stripe')) continue;
  if (ox > 0 && -oy < 7.5 || oy > 0 && -ox < 7.5) say('tap-gap', a, Math.round((ox > 0 ? -oy : -ox) * 10) / 10 + ' px to ' + where(b));
 }
 // ---- sticking out
 for (const e of all) { const r = e.getBoundingClientRect(); if ((r.right > W + 2 || r.left < -2) && !scroller(e) && !e.closest('.calledbar, .wheelbox, .hlc') && S(e).visibility !== 'hidden') say('off-screen', e, Math.round(r.left) + '…' + Math.round(r.right) + ' of ' + W); }
 for (const e of all) { if (!e.matches('button, input, select, textarea, .tag, .chip, .pill') ) continue; const p = e.parentElement, r = e.getBoundingClientRect(), q = p.getBoundingClientRect(); if (r.right > q.right + 2.5 && !scroller(e) && !/absolute|fixed/.test(S(e).position) && S(p).display !== 'contents' && S(p).display !== 'inline') say('sticks-out', e, Math.round(r.right - q.right) + ' px past ' + nm(p)); }
 const st = document.querySelector('main.stage'), z = st ? zoom(st) : 1; if (game && size === 'ipad' && z < .75) say('zoom', st, 'drawn at ' + z.toFixed(2));
 return out; }"""

# The "Marked" message (3 seconds after a judging tap), put on every screen of Sam's games and their results: over no button, on screen, ↶ thumb-sized.
MARKED = r"""([size, long, scroll]) => { if (document.querySelector('.overlay, .spad-back') || !__W.undoToast) return [];
 __W.undoToast(__T.UI.run, 'x', { textContent: long ? 'She has never been to the seaside before this' : 'Good' }); if (scroll) { window.scrollTo(0, 99999); window.dispatchEvent(new Event('scroll')); }
 const t = document.querySelector('.toast.undo'), out = [], W = innerWidth, H = innerHeight, bx = t.classList.contains('two') ? [...t.children] : [t], u = t.querySelector('button').getBoundingClientRect(), hb = document.querySelector('header.bar'), under = hb ? hb.getBoundingClientRect().bottom - 1 : -1;
 for (const b of bx) { const r = b.getBoundingClientRect();
  if (r.left < 0 || r.top < 0 || r.right > W || r.bottom > H) out.push(['marked', 'toast', 'off the screen ' + [r.left, r.top, r.right, r.bottom].map(Math.round), '']);
  for (const e of document.querySelectorAll('#app button, #app a[href], #app input, #app select, #app textarea, #app summary, .livepill')) { const q = e.getBoundingClientRect(); if (!q.width || getComputedStyle(e).visibility === 'hidden' || e.closest('main') && q.top < under) continue;   // slid under the bar: not to be tapped anyway
   if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > .5 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > .5) out.push(['marked', 'toast', 'over ' + (e.dataset.a || e.tagName) + ' “' + e.textContent.trim().slice(0, 20) + '”', '']); } }
 if (u.width < 43.5 || u.height < 43.5) out.push(['marked', 'toast', '↶ is ' + Math.round(u.width) + '×' + Math.round(u.height), '']);
 t.remove(); window.scrollTo(0, 0); return out; }"""

# ---------- the style sheet ----------
# Pictures drawn in CSS (a coin, the bingo ball's shine, a mole's eyes, the backs of playing cards): their colours are the picture's own.
DRAWN = (".gcoin", ".ball", ".wh-mole::before", ".hlc .b", ".td-f.back", ".sn-tok")
def tokens():
    """Font sizes, gaps, paddings, margins, radii and colours outside :root are tokens. Returns [(rule, selector, what)]."""
    src = open(os.path.join(W.HERE, "../../app/index.html"), encoding="utf-8").read()
    css = re.sub(r"/\*.*?\*/", "", src[src.index("<style>") + 7:src.index("</style>")], flags=re.S); bad = []
    def blocks(s, media=""):
        i = 0
        while i < len(s):
            j = s.find("{", i)
            if j < 0: return
            head = s[i:j].strip(); d = 1; k = j + 1
            while d: d += {"{":1, "}":-1}.get(s[k], 0); k += 1
            body = s[j + 1:k - 1]
            if head.startswith(("@media", "@supports")):
                if "print" not in head: yield from blocks(body, head)
            elif not head.startswith("@"): yield media, head, body
            i = k
    def rules(sel, body):
        if sel.startswith(":root") and "body" not in sel: return
        look = "data-look" in sel or sel.startswith(DRAWN)   # a look's own page pattern
        for dec in re.split(r";(?![^(]*\))", body):
            if ":" not in dec: continue
            p, v = [x.strip() for x in dec.split(":", 1)]
            if p.startswith("--"): continue
            raw = re.sub(r"var\([^()]*(\([^()]*\))?[^()]*\)", "V", v)
            if p == "font-size" or p == "font":
                if p == "font" and v == "inherit": continue
                size = raw if p == "font-size" else re.sub(r"/.*$", "", re.sub(r"^\s*(italic\s+)?(\d{3}\s+)?", "", raw))
                if re.search(r"[\d.]+(px|vw|vh|cq)", size) and not re.search(r"V|cq", size): bad.append(("token-type", sel, "%s:%s" % (p, v)))
                w = re.match(r"\s*(?:italic\s+)?(\d{3})\s", v) if p == "font" else None
                if w and w.group(1) not in ("400", "700"): bad.append(("token-weight", sel, "%s:%s" % (p, v)))
            elif p == "font-weight" and v not in ("400", "700", "inherit"): bad.append(("token-weight", sel, "%s:%s" % (p, v)))
            elif re.match(r"^(row-gap|column-gap|gap|(padding|margin)(-(top|right|bottom|left|block|inline))?)$", p):
                # allowed: tokens, 0, auto, percentages / vh (a page's own room), em (space that goes with its text), calc() and env() on tokens
                if any(float(n) not in (0,) for n in re.findall(r"(?<![\w.])-?([\d.]+)px", raw)): bad.append(("token-space", sel, "%s:%s" % (p, v)))
            elif p == "border-radius" and re.search(r"[\d.]+px", raw): bad.append(("token-radius", sel, "%s:%s" % (p, v)))
            elif p == "box-shadow" and v != "none" and not look and re.search(r"rgba?\(|#", raw): bad.append(("token-shadow", sel, "%s:%s" % (p, v)))
            if not look and p != "box-shadow" and re.search(r"#[0-9A-Fa-f]{3,8}\b|rgba?\(", re.sub(r"url\([^)]*\)", "", raw)) and "mask" not in p: bad.append(("token-colour", sel, "%s:%s" % (p, v)))
    for _, sel, body in blocks(css): rules(sel, body)
    js = src[src.index("</style>"):]
    js = re.sub(r"function (printBingo|printTaboo|printCw|printAuction)\b.*?\n\}", "", js, flags=re.S)
    for st in re.findall(r'style="([^"]*)"', js):
        if "mm" in st or "pt" in st: continue   # a printed page
        rules("style=", re.sub(r"' \+.*?\+ '", "V", st))
    bad += [("token-breakpoint", m, "") for m in re.findall(r"@media (\([^{]*(?:min|max)-width[^{]*)\{", css) if not set(re.findall(r"(?:min|max)-width:(\d+)px", m)) <= {"385", "440", "560", "600", "640", "700", "760", "780", "820", "900", "980"}]
    return bad

def report(found, verbose=False):
    """found: {(level, rule, element, what kind): [(view, detail, text)]}; one line per element and rule."""
    n = 0
    for (lv, rule, el), rows in sorted(found.items(), key=lambda x: (x[0][0] != "FAIL", x[0][1], -len(x[1]))):
        n += lv == "FAIL"; v, d, t = rows[0]
        print("%s %-12s %s: %s “%s” · %d places, e.g. %s" % (lv, rule, el or "page", d, t.replace("\n", " "), len(rows), ", ".join(dict.fromkeys(r[0] for r in rows)) if verbose else v))
    return n

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("groups", nargs="*"); ap.add_argument("--only", action="append"); ap.add_argument("--seed"); ap.add_argument("--sizes"); ap.add_argument("--looks"); ap.add_argument("--jobs", type=int, default=8); ap.add_argument("-v", action="store_true"); ap.add_argument("--one", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args(); groups = a.groups or ["tokens"] + W.GROUPS; seeds = [a.seed] if a.seed else ["normal", "stress"]
    if a.one:
        found = collections.defaultdict(list); n = 0
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"]); seed = seeds[0]
            for v in W.walk(b, groups[0], seed, a.only):
                for size, look in W.variants(v, full=v.game and seed == "normal"):
                    if size == "phone" and look not in ("bright",): continue   # layout doesn't change with the look: contrast is measured on the iPad
                    if size != "ipad" and look != "bright": continue
                    if a.sizes and size not in a.sizes.split(",") or a.looks and look not in a.looks.split(","): continue
                    v.show(size, look); n += 1
                    z = v.pg.evaluate("() => { const s = document.querySelector('main.stage'); return s ? s.currentCSSZoom || 1 : 1; }")
                    rows = v.pg.evaluate(JS, [size, v.game, "T" if v.name.endswith("-T") else v.side, seed == "stress", "contrast" if look != "bright" else "", BOARD, JOINED, MARKS])
                    if look == "bright" and v.side != "s" and (v.game or v.name.endswith("-result")):
                        for sc in (0, 1): rows += v.pg.evaluate(MARKED, [size, seed == "stress", sc])
                    for rule, el, what, txt in rows:
                        # no scrolling wins over size: a game made smaller to fit is reported, not failed, except on the landscape iPad with an ordinary lesson
                        small = rule in ("text-size", "tap-size", "tap-gap") and v.game and z < .995 and (size != "ipad" or seed == "stress")
                        note = rule == "zoom" or (seed == "stress" and size in ("phone", "split")) or small
                        found["|".join(["NOTE" if note else "FAIL", rule, el])].append(["%s %s %s" % (v.name, size, look), what, txt])
        print(json.dumps([n, found])); sys.exit(0)
    found = collections.defaultdict(list); shown = 0; broken = 0
    if "tokens" in groups:
        for rule, sel, what in tokens(): found[("FAIL", rule, sel)].append(("app/index.html", what, ""))
        groups = [g for g in groups if g != "tokens"]
    jobs = [(g, s) for s in seeds for g in groups]; run = []
    while jobs or run:
        while jobs and len(run) < a.jobs:
            g, s = jobs.pop(0); run.append((g, s, subprocess.Popen([sys.executable, os.path.abspath(__file__), g, "--seed", s, "--one"] + sum([["--only", o] for o in a.only or []], []) + (["--sizes", a.sizes] if a.sizes else []) + (["--looks", a.looks] if a.looks else []), stdout=subprocess.PIPE, text=True)))
        g, s, pr = run.pop(0); o = pr.communicate()[0].strip().split("\n")
        for l in o[:-1]: print(l); broken += l.startswith("FAIL")
        try: n, f = json.loads(o[-1])
        except Exception: print("FAIL %s %s didn't finish: %s" % (g, s, o[-1][:200])); broken += 1; continue
        shown += n
        for k, rows in f.items(): found[tuple(k.split("|", 2))] += rows
    bad = report(found, a.v) + broken
    if not bad: print("PASS the design rules hold on %d screens" % shown)
    print("%d failures (%d screens)" % (bad, shown))
