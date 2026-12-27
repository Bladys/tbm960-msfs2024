# -*- coding: utf-8 -*-
"""Bourrelet du bas de jupe : dessus en pente douce (cone) au lieu d'une tablette plate, comme sur la fonderie et sur les vues de cote."""
import io
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_corps.py"; s = io.open(F, encoding="utf-8").read()


def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)


r('''    ar = inter(cylindre((0, yb, 0), (0, 15.54, 0), 2.36, .28), plan((0, 0, -1.3), (0, 0, 1)), r=.02); pied =''', '''    ar = inter(cylindre((0, yb, 0), (0, 16.3, 0), 2.36, .02), plan((0, 0, -1.3), (0, 0, 1)), r=.02); cone = lambda P: (np.hypot(P[:, 0], P[:, 2]) + .82 * (P[:, 1] - 15.32) - 2.50) / 1.2932; pied =''')
r('''    f = union(f, union(ar, prisme(pied, PXZ, yb, 15.56, .30), r=.02), r=.45)
''', '''    f = union(f, inter(union(ar, prisme(pied, PXZ, yb, 16.3, .02), r=.02), cone, r=.30), r=.40)
''')
io.open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
