# -*- coding: utf-8 -*-
"""Bas de la nervure : un seul arc d'ellipse (16,05 a -.25 de l'arete ; 15,93 a -.57) au lieu de deux pans [C]."""
import io
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_corps.py"; s = io.open(F, encoding="utf-8").read()


def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)


r('''    f = union(f, prisme(adouci([(18.60, 1.3), (18.56, 2.05), (18.47, zf), (16.30, zf), (16.00, zf - .30), (15.90, zf - .62), (15.90, 1.3)], [0, 0, .22, .30, .20, 0, 0]), PYZ, *N["x"], .03), r=.05)
''', '''    haut = adouci([(18.60, 1.3), (18.56, 2.05), (18.47, zf), (16.42, zf)], [0, 0, .22, 0]); bas = [(16.42 - .50 * math.sin(t), zf - .62 * (1 - math.cos(t))) for t in np.linspace(0, math.pi / 2, 10)[1:]]
    f = union(f, prisme(list(haut) + bas + [(15.92, 1.3)], PYZ, *N["x"], .03), r=.05)
''')
io.open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
