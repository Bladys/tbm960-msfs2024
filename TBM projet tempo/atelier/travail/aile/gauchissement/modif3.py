import sys
f = sys.argv[1]; s = open(f, encoding="utf-8").read()
for a, b in [("(172.05, 185.62), (186.78, 195.3)", "(172.05, 185.72), (187.08, 195.3)"),
    ("[(t0 - .034, h - .16), (t1 - .10, b + .10)], _peau(x, lin(t1 - .19, bf, 4), y_bas)", "[(t0 - .034, h - .16), (t1 - .115, b + .135)], _peau(x, lin(t1 - .235, bf, 4), y_bas)"),
    ("prof = [(-.42, .0), (.0, .0), (.42 * c, .10), (.80 * c, .22), (.95 * c, .42), (c, .68)]", "prof = [(-.42, .0), (.0, .0), (.42 * c, .07), (.80 * c, .15), (.95 * c, .27), (c, .46)]")]:
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
open(f, "w", encoding="utf-8").write(s)
