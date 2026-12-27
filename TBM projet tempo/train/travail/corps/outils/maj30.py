# -*- coding: utf-8 -*-
"""Selle entre les deux oreilles (congés de 1,0 et 0,75 pouce, lus par les entailles que les alesages y laissent), trompette du longeron gauche, flanc droit au rayon du 960."""
import io
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_corps.py"; s = io.open(F, encoding="utf-8").read()


def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)


r("(-103, 2.05, 2.37, 16.00, 15.25, .16), (-88, 2.045, 2.365, 16.00, 15.30, .16),\n        (-64, 2.07, 2.46,", "(-103, 2.035, 2.37, 16.00, 15.25, .16), (-88, 2.02, 2.365, 16.00, 15.30, .16),\n        (-64, 2.06, 2.46,")
r("(16.0, 16.3, 16.46, 16.6, 16.82, 17.05, 17.27, 17.41, 17.6, 17.75), (2.62, 2.56, 2.45, 2.31, 2.20, 2.14, 2.07, 1.98, 1.88, 1.845)", "(16.0, 16.6, 16.82, 17.05, 17.27, 17.41, 17.6, 17.75), (2.15, 2.17, 2.16, 2.12, 2.05, 1.96, 1.87, 1.835)")
r("f = union(f, union(boite, _bande(1), r=.36), r=.10)", "f = union(f, union(boite, _bande(1), r=.30), r=.10)")
r('''    def h(P):
        x, y, z = P.T; q = .06 + .26 * np.clip((z - .25) / .6, 0, 1); return _u2v(g(P), gd(P), q + .78 * _s((x + 1.95) / .5)[0])
''', '''    def h(P): return _u2v(g(P), gd(P), .06 + .28 * np.clip((P[:, 2] - .25) / .6, 0, 1))
''')
r('''    return lambda P: _u2v(h(P), pg(P), .42 + .18 * _s((.85 - P[:, 0]) / .3)[0] + .43 * _s((P[:, 0] - 1.05) / .35)[0])
''', '''    # selle : entre les joues, la surface du fut remonte vers chacune par un conge que les alesages entament
    def arc(xj, s_, q): cx = xj + s_ * q; cz = math.sqrt((K.R_CORPS + q) ** 2 - cx * cx); a1 = math.atan2(-cx, -cz); a0 = -s_ * math.pi / 2; return [(cz + q * math.cos(a), cx + q * math.sin(a)) for a in np.linspace(a0, a1 if abs(a1 - a0) < math.pi else a1 - math.copysign(2 * math.pi, a1), 9)]
    ps = [(1.0, x1 - .10), (arc(x1, 1, 1.0)[0][0], x1 - .10)] + arc(x1, 1, 1.0) + arc(x0_, -1, .75)[::-1] + [(arc(x0_, -1, .75)[0][0], x0_ + .10), (1.0, x0_ + .10)]
    selle = _pres(prisme(ps, PXZ, YA - 1.0, YA + 1.03, .0), (x1 - .1, YA - 1.0, 1.0), (x0_ + .1, YA + 1.03, 2.8), 1.0)
    k = lambda P: _u2v(h(P), pg(P), .42 + .43 * _s((P[:, 0] - 1.05) / .35)[0]); return lambda P: fd._u2(k(P), selle(P), .30)
''')
io.open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
