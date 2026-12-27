import sys
f = sys.argv[1]; s = open(f, encoding="utf-8").read()
for a, b in [("(42, -9.0), (52, -6.0), (96, -4.6), (99, -1.2), (99, 3.0), (66, 3.0)", "(42, -9.0), (52, -4.6), (87, -2.9), (90, -.8), (90, 3.0), (66, 3.0)")]:
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
open(f, "w", encoding="utf-8").write(s)
