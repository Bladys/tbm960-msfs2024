# -*- coding: utf-8 -*-
"""Reunion a rayon de conge variable (fonte._u2 n'accepte qu'un rayon constant)."""
import io
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_corps.py"; s = io.open(F, encoding="utf-8").read()


def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)


r('''R_AVANT = 2.335 ''', '''def _u2v(a, b, r):
    """fonte._u2 avec un rayon de conge qui varie d'un point a l'autre."""
    return np.maximum(r, np.minimum(a, b)) - np.hypot(np.maximum(r - a, 0), np.maximum(r - b, 0))


R_AVANT = 2.335 ''')
r('''    f = lambda P: fd._u2(g(P), talon(P), .05 + .15 * np.clip((P[:, 2] + .75) / .5, 0, 1))
''', '''    f = lambda P: _u2v(g(P), talon(P), .05 + .15 * np.clip((P[:, 2] + .75) / .5, 0, 1))
''')
io.open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
