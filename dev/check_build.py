"""Stops a blank-page deploy (19 Dec 2026). Fails (exit 1) if:
  - index.html (the student page) and app/index.html differ: dev/build.py wasn't run after an edit;
  - the Content-Security-Policy's script hash doesn't match the page's one inline script: the browser would refuse to
    run it and the page would be blank (commit aa3c78f fixed one of these).
Run by the GitHub Action .github/workflows/check-build.yml on every push, and by dev/tests/build_check.py.
    python3 dev/check_build.py            # this checkout
    python3 dev/check_build.py FILE...    # check other copies (each one's own hash only)"""
import base64, hashlib, os, re, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

def problems(s, name):
    out = []
    scripts = re.findall(r"<script>(.*?)</script>", s, re.S)
    if len(scripts) != 1: return ["%s: expected exactly one inline <script>, found %d" % (name, len(scripts))]
    csp = re.findall(r'<meta http-equiv="Content-Security-Policy" content="([^"]*)">', s)
    if len(csp) != 1: return ["%s: expected one Content-Security-Policy <meta>, found %d" % (name, len(csp))]
    want = "'sha256-%s'" % base64.b64encode(hashlib.sha256(scripts[0].encode("utf-8")).digest()).decode()
    have = re.findall(r"'sha256-[A-Za-z0-9+/=]+'", csp[0])
    if have != [want]: out.append("%s: the CSP script hash %s doesn't match the inline script (%s): run python3 dev/build.py" % (name, have, want))
    return out

def main(args):
    if args:
        bad = [m for f in args for m in problems(open(f, encoding="utf-8").read(), f)]
    else:
        app = open(os.path.join(ROOT, "app", "index.html"), encoding="utf-8").read()
        stu = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
        bad = problems(app, "app/index.html")
        if app != stu: bad.append("index.html and app/index.html differ: run python3 dev/build.py")
    for m in bad: print("FAIL " + m)
    if not bad: print("PASS build: index.html = app/index.html, and the CSP hash matches the inline script")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
