# -*- coding: utf-8 -*-
"""Mastic de l'axe chrome plus haut contre l'oreille et coulure plus courte (28kemb) ; valve rouge raccourcie (ydy4d3) ; boulon du galet sombre (ydy4d3, lksn93)."""
import io
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_corps.py"; s = io.open(F, encoding="utf-8").read()


def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)


r("tourne([(-1.70, 0), (-1.70, .62), (-1.60, .67), (-1.45, .64), (-1.36, .56), (-1.36, 0)], repere((0, YA, ZA), UX, UY)), boudin([(-1.52, YA - .50, ZA - .06), (-1.20, YA - .56, ZA - .10), (-.92, YA - .55, ZA - .12), (-.76, YA - .50, ZA - .12)], [.19, .20, .18, .10]), r=.10)",
  "tourne([(-1.70, 0), (-1.70, .70), (-1.58, .755), (-1.47, .72), (-1.37, .60), (-1.35, 0)], repere((0, YA, ZA), UX, UY)), boudin([(-1.50, YA - .52, ZA - .10), (-1.24, YA - .565, ZA - .16), (-1.04, YA - .565, ZA - .19), (-.91, YA - .53, ZA - .20)], [.17, .155, .14, .085]), r=.10)")
r("b = np.array([x, 15.31, -3.10]); d = norme(np.array([0, -.62, -.40])); p = p + balaye(coude([(x, 15.60, -2.60), (x, 15.60, -2.88), tuple(b)], .16)", "b = np.array([x, 15.36, -3.05]); d = norme(np.array([0, -.62, -.40])); p = p + balaye(coude([(x, 15.60, -2.60), (x, 15.60, -2.88), tuple(b)], .13)")
r("(six_pans(.30, .10, fin=rg, z0=-.02) + revolution([(.07, 0), (.07, .095), (.12, .105), (.17, .075), (.20, .075), (.225, .10), (.27, .105), (.31, .075), (.325, 0)], 12, \"visserie\", seuil=50))",
  "(six_pans(.30, .09, fin=rg, z0=-.02) + revolution([(.06, 0), (.06, .095), (.10, .10), (.13, .072), (.15, .072), (.17, .092), (.205, .098), (.24, .07), (.25, 0)], 12, \"visserie\", seuil=50))")
r("A = MOEIL @ tra(-.10, 0, .49) @ rot(\"Z\", 10); B = MOEIL @ tra(-.10, 0, -.40) @ rot(\"X\", 180) @ rot(\"X\", -9.6) @ rot(\"Z\", 22); r2 = rond(-.012, .035, .235, 16, v)",
  "A = MOEIL @ tra(-.10, 0, .49) @ rot(\"Z\", 10); B = MOEIL @ tra(-.10, 0, -.40) @ rot(\"X\", 180) @ rot(\"X\", -9.6) @ rot(\"Z\", 22); r2 = rond(-.012, .035, .235, 16, n)")
r("p = p + (r2 + crenele(.4375, .27, .115, v).T(tra(0, 0, .035)) + revolution([(-.6, 0), (-.6, .118), (.37, .118), (.40, .09), (.40, 0)], 10, v)).T(A) + (r2 + six_pans(.4375, .17, fin=v, z0=.033)).T(B)",
  "p = p + (r2 + crenele(.4375, .27, .115, n).T(tra(0, 0, .035)) + revolution([(-.6, 0), (-.6, .118), (.37, .118), (.40, .09), (.40, 0)], 10, n)).T(A) + (r2 + six_pans(.4375, .17, fin=n, z0=.033)).T(B)")
io.open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
