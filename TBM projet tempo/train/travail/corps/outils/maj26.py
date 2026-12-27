# -*- coding: utf-8 -*-
"""Flanc droit : le talon commence a Z -1 (vue de droite du 960), et le ventre avant de la jupe s'eteint en rampe douce au lieu d'un bout carre."""
import io
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_corps.py"; s = io.open(F, encoding="utf-8").read()


def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)


r('''plan((0, 0, .9), (0, 0, -1)), r=.02), r=.55)''', '''plan((0, 15.10, .95), (0, .6, -.8)), r=.20), r=.55)''')
r('''plan((-2.4, 15.19, 2.2), (-.05, 1, .12)), plan((0, 14.94, -1.75), (0, .5, -.87)), r=.20), r=.18)''', '''plan((-2.4, 15.19, 2.2), (-.05, 1, .10)), plan((0, 14.82, -1.30), (0, .5, -.87)), r=.22), r=.20)''')
io.open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
