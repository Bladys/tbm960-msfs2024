# -*- coding: utf-8 -*-
"""Retouches : vis basses des ecrans inversees, saillie des voyants MASTER, deux disjoncteurs oublies, normes"""
s = open("elements.py", encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80]); s = s.replace(a, b)
r("s = {0: t[0], 1: t[1], 2: t[3], 3: t[2]}[q]", "s = {0: t[0], 1: t[1], 2: t[2], 3: t[3]}[q]")
r('(660, 369, 710, 407))): boite(n, code, Z2, DE, [("y3", a_), ("y1", d_)], B, .2, 5., 1.5, "poussoir lumineux rectangulaire")', '(660, 369, 710, 407))): boite(n, code, Z2, DE, [("y3", a_), ("y1", d_)], B, .42, 10.7, 1.5, "poussoir lumineux rectangulaire", "saillie mesurée en croisant trois photos (écart 0,02 à 0,03 in)")')
r("pres = range(10) if r < 4 else range(1, 10)", "pres = range(10) if r < 6 else range(1, 10)")
r('boite("micro de l\'enregistreur LDR (grille)", "CEN-005", Z2, AV, [(s1, (87, 205, 187, 302))], B, 0., None, 1.5, "sept trous")', 'boite("micro de l\'enregistreur LDR (grille)", "CEN-005", Z2, DE, [(s1, (87, 205, 187, 302))], B, 0., None, 1.5, "sept trous", "même place sur N960JB, avion d\'après modification")')
r('quad("plaque de la colonne gauche", "", Z3, DE,', 'quad("plaque de la colonne gauche (courte)", "", Z3, AV,')
r('quad("cadre gravé HOUR METER", "GAU-015", Z4, DE,', 'quad("cadre gravé HOUR METER", "GAU-015", Z4, AV,')
r('quad("compteur horaire, façade", "GAU-015", Z4, DE,', 'quad("compteur horaire, façade", "GAU-015", Z4, AV,')
r('quad("compteur horaire, fenêtre", "GAU-015", Z4, DE,', 'quad("compteur horaire, fenêtre", "GAU-015", Z4, AV,')
r('point("HOUR METER, poussoir DISPLAY", "GAU-014", Z4, DE,', 'point("HOUR METER, poussoir DISPLAY", "GAU-014", Z4, AV,')
r('quad("MICRO / MASK, garde", "GAU-017", Z4, DE,', 'quad("MICRO / MASK, garde", "GAU-017", Z4, AV,')
r('point("MICRO / MASK, poussoir", "GAU-016", Z4, DE,', 'point("MICRO / MASK, poussoir", "GAU-016", Z4, AV,')
open("elements.py", "w", encoding="utf-8").write(s); print("ok")
