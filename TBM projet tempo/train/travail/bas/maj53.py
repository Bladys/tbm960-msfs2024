p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:140]); s = s.replace(a, b)
r("c = [(L + .47, wc - .113), (L + R_OEIL + .0065, wc), (L + .47, wc + .113)]", "c = [(L + .47, wc - .058), (L + R_OEIL + .008, wc), (L + .47, wc + .058)]")
i = s.index("    else:                                                                                                                              # coins ouverts"); j = s.index("    for a, b, q in ((-3.0, oeil[0] - .085, .49)")
s = s[:i] + s[j:]
i = s.index("def meplat_genou():"); j = s.index("def compas(haut):")
s = s[:i] + '''def usinages_genou():
    """Outils droits du bout du compas inferieur, poses apres la reduction : nervure fraisee a plat devant la tete du boulon, puis deux coins ouverts, etroits et profonds, entre l'oeil et la fourche, que le mastic comble [P]. Rend [(Piece, champ)]."""
    a, b = OEIL_B; c = adouci([(-1.3, LB - .78), (a - .070, LB - .78), (a - .115, LB - .36), (a - .115, LB + .3), (-1.3, LB + .3)], [0, .05, 0, 0, 0], 30); L = [(c, .35, .95)]
    for x, e, k in ((a - .015, a - .006, -.18), (b + .008, b + .002, .136)): L.append(([(x, LB - .56), (e, LB - .56), (e, LB + .7), (x + 1.26 * k, LB + .7)], -.75, .85))
    return [(extrusion(c, u, v, fin="train_blanc"), prisme(c, np.eye(4), u, v, 0)) for c, u, v in L]


''' + s[j:]
r("outils=[] if haut else [meplat_genou()],", "outils=[] if haut else usinages_genou(),")
r("3240 if haut else 3420)]", "3240 if haut else 3340)]")
r("(.850, 0), (.850, .374), (.89, .372)", "(.825, 0), (.825, .374), (.89, .372)")
r("v, t = _defroisse(g, v, t) if nettes else (v, t); v, t = _taille", "v, t = _defroisse(g, v, t); v, t = _taille")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
