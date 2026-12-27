# -*- coding: utf-8 -*-
"""Flanc droit : le bourrelet du dos se prolonge sous le talon avec le meme contour ; le talon y meurt sans encoche."""
import io
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_corps.py"; s = io.open(F, encoding="utf-8").read()


def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)


r('''    f = union(f, inter(union(ar, prisme(pied, PXZ, yb, 16.3, .02), r=.02), cone, r=.30), r=.40)
''', '''    pd = [(-.74, -1.2), (-.74, -2.32)] + [(z * .992, x * .992) for z, x in arr(-1)[2:]] + [(-1.6, 0)]
    f = union(f, inter(union(ar, prisme(pied, PXZ, yb, 16.3, .02), prisme(pd, PXZ, yb, 16.3, .02), r=.02), cone, r=.30), r=.40)
''')
r('''    f = union(f, inter(prisme(td, PXZ, yb, 16.2, .0), plan((-2.4, 15.19, 2.2), (-.05, 1, .10)), plan((0, 14.82, -1.30), (0, .5, -.87)), r=.22), r=.20)
''', '''    g, talon = f, inter(prisme(td, PXZ, yb, 16.2, .0), plan((-2.4, 15.19, 2.2), (-.05, 1, .10)), plan((0, 14.82, -1.30), (0, .5, -.87)), r=.22)
    f = lambda P: fd._u2(g(P), talon(P), .05 + .15 * np.clip((P[:, 2] + .75) / .5, 0, 1))
''')
io.open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
