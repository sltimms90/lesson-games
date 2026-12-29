"""Pictures of every screen, for comparing before and after a styling change. The screens are in walk.py.

    python3 dev/shots.py OUT                     every group, both seeds (about 15 minutes with 4 at a time)
    python3 dev/shots.py OUT desk play1          some groups (walk.GROUPS, and "print")
    python3 dev/shots.py OUT lesson --only run-sheet --seed normal --sizes ipad,phone

OUT/<group>/<screen>--<size>--<look>.png, stress content under OUT/stress/. Printed pages: OUT/print/*.pdf.
Pictures aren't committed."""
import argparse, os, subprocess, sys
from playwright.sync_api import sync_playwright
import walk as W

def prints(b, out, seed):
    """Bingo cards and the crossword worksheet, as the printer gets them."""
    S = next(iter([W.make_db(b, seed)])); ctx = b.new_context(); errs = []
    pg = W.teacher(ctx, S, errs); pg.add_init_script("window.print = () => {};"); pg.reload(); pg.wait_for_selector("#stuSec"); pg.evaluate("() => { window.print = () => {}; __T.UI.packId = 'every'; __W.go('pack'); }"); pg.wait_for_timeout(200)
    os.makedirs(os.path.join(out, "print"), exist_ok=True)
    for t in ("bingo", "cross"):
        gid = [g for g, ty in S["games"] if ty == t][0]
        pg.evaluate("g => document.querySelector('[data-a=print][data-g=\"' + g + '\"]').click()", gid); pg.wait_for_timeout(400)
        pg.pdf(path=os.path.join(out, "print", "%s-%s.pdf" % (t, seed)), prefer_css_page_size=True, print_background=True)
    ctx.close()

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("groups", nargs="*"); ap.add_argument("--only", action="append"); ap.add_argument("--seed"); ap.add_argument("--sizes"); ap.add_argument("--jobs", type=int, default=4); ap.add_argument("--one", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args(); groups = a.groups or W.GROUPS + ["print"]; seeds = [a.seed] if a.seed else ["normal", "stress"]; out = os.path.abspath(a.out)
    if not a.one:
        jobs = [(g, s) for s in seeds for g in groups]; run = []; bad = 0
        while jobs or run:
            while jobs and len(run) < a.jobs:
                g, s = jobs.pop(0); run.append((g, s, subprocess.Popen([sys.executable, os.path.abspath(__file__), out, g, "--seed", s, "--one"] + sum([["--only", o] for o in a.only or []], []) + (["--sizes", a.sizes] if a.sizes else []))))
            for r in run[:]:
                if r[2].poll() is not None or len(run) and r is run[0] and r[2].wait() is not None: bad += r[2].returncode != 0; run.remove(r)
        sys.exit(1 if bad else 0)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"]); n = 0
        g, s = groups[0], seeds[0]
        if g == "print":
            W.APP = W.app_html(); W.lg.APP = W.APP; prints(b, out, s); print("print %s done" % s); sys.exit(0)
        for v in W.walk(b, g, s, a.only):
            for size, look in W.variants(v):
                if a.sizes and size not in a.sizes.split(","): continue
                v.show(size, look); f = os.path.join(out, "%s--%s--%s.png" % (v.name, size, look)); os.makedirs(os.path.dirname(f), exist_ok=True)
                over = v.pg.locator(".overlay").count() > 0
                if not v.game: v.pg.evaluate("window.scrollTo(0, 0)")
                v.pg.screenshot(path=f, full_page=not (v.game or over), animations="disabled"); n += 1
        print("%s %s: %d pictures" % (g, s, n))
