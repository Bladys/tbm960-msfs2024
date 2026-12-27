# -*- coding: utf-8 -*-
"""Bourrelet arriere d'une seule venue : le contour derriere la boite file jusqu'au dos, reuni sans conge au bourrelet du dos, puis le tout raccorde au fut (plus de pli vertical)."""
import io
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_corps.py"; s = io.open(F, encoding="utf-8").read()


def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)


r('''    ar = inter(cylindre((0, yb, 0), (0, 15.52, 0), 2.36, .26), plan((0, 0, -1.3), (0, 0, 1)), r=.02); f = union(f, ar, r=.50)
''', '''    # bourrelet du dos et, derriere la boite, son prolongement un peu plus large qui file jusqu'a l'arete arriere de la boite
    ar = inter(cylindre((0, yb, 0), (0, 15.54, 0), 2.36, .28), plan((0, 0, -1.3), (0, 0, 1)), r=.02); pied = [(.6, 1.2), (.6, 2.48), (-.30, 2.50), (-.62, 2.46)] + [(q * math.cos(math.radians(a)), q * math.sin(math.radians(a))) for a, q in ((112, 2.545), (120, 2.505), (128, 2.475), (136, 2.445), (146, 2.41), (157, 2.385), (168, 2.367), (178, 2.355))] + [(-1.6, 0)]
    f = union(f, union(ar, prisme(pied, PXZ, yb, 15.56, .30), r=.02), r=.45)
''')
r('''    # bourrelet rond derriere la boite, de l'arete arriere jusqu'au bourrelet du dos
    pied = [(.6, 1.2), (.6, 2.48), (-.30, 2.50), (-.62, 2.46), (-.95, 2.355), (-1.25, 2.16), (-1.50, 1.96), (-1.75, 1.70), (-2.0, 1.32), (-1.7, .6)]
    f = union(f, prisme(pied, PXZ, yb, 15.56, .30), r=.30)
''', '')
io.open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
