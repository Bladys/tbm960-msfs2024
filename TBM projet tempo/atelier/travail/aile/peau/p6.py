import sys
f = sys.argv[1]; s = open(f, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)
r("lambda x: G.LEVRE_B(x) if x < 190 else G.AILERON_B0(x), \"b\", tr)", "lambda x: A_CI if x < 36.5 else G.LEVRE_B(x) if x < 190 else G.AILERON_B0(x), \"b\", tr)")
r("min(float(f0(x)), -144.2 if x > 231 else 0.0) - marge, 200)", "min(float(f0(x)), -140.3 - .53 * (x - 230.7) if x > 231 else 0.0) - marge, 200)")
open(f, "w", encoding="utf-8", newline="\n").write(s)
