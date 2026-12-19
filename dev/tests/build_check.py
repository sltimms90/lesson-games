"""19 Dec 2026: the built pages are deployable (dev/check_build.py): index.html = app/index.html, and the CSP hash matches the
inline script, so the page isn't blank. Also checks that the check catches both mistakes."""
import os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../.."))
CHK = os.path.join(ROOT, "dev", "check_build.py")
FAILS = []
def check(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: FAILS.append(m)
r = subprocess.run([sys.executable, CHK], capture_output=True, text=True)
check(r.returncode == 0, "this checkout passes: " + (r.stdout.strip() or r.stderr.strip()))
# a page edited after its CSP was stamped (what made the app blank before aa3c78f) must fail
s = open(os.path.join(ROOT, "app", "index.html"), encoding="utf-8").read()
with tempfile.TemporaryDirectory() as d:
    f = os.path.join(d, "edited.html")
    open(f, "w", encoding="utf-8").write(s.replace("<script>", "<script>/* edited */", 1))
    r = subprocess.run([sys.executable, CHK, f], capture_output=True, text=True)
    check(r.returncode == 1 and "doesn't match" in r.stdout, "an edit without re-stamping the CSP hash fails the check")
print("%d failures" % len(FAILS))
