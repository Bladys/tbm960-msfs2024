p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:140]); s = s.replace(a, b)
# 1. plus de fil en relief au bout de l'oeil superieur : une fine rainure
i = s.index("    if haut:                                                                                                                           # fil de bavure ebarbe"); j = s.index("    for a, b, q in ((-3.0, oeil[0] - .085, .49)")
s = s[:i] + s[j:]
# 2. usinages exacts des deux bouts
i = s.index("COINS = ((OEIL_B[0]"); j = s.index("def compas(haut):")
s = s[:i] + '''COINS = ((OEIL_B[0] - .015, OEIL_B[0] - .006, -.17), (OEIL_B[1] + .010, OEIL_B[1] + .002, .50))      # coins ouverts : x de la pointe, x du bord cote oeil, pente du bord cote fourche [P]


def usinages_genou(haut):
    """Outils poses apres la reduction au bout des compas. Superieur : fine rainure du plan de joint des matrices, au bout de l'oeil. Inferieur : bout de fourche dresse a plat, nervure abaissee en pente douce devant la tete du boulon, deux coins ouverts, etroits et profonds, entre l'oeil et la fourche, que le mastic comble [P]. Rend [(Piece, champ)]."""
    if haut:
        c = [(LH + R_OEIL - .018, WCH), (LH + .60, WCH + .080), (LH + .60, WCH - .080)]; a, b = OEIL_H[0] - .05, OEIL_H[1] + .05; return [(extrusion(c, a, b, fin="train_blanc").T(PYZ), prisme(c, PYZ, a, b, 0))]
    a = OEIL_B[0]; c = [(-1.5, LB - .72), (a - .069, LB - .72), (a - .186, LB + .30), (-1.5, LB + .30)]; n = norme((1.02, .117, 0)); T = [(colonne(c, [(.35, 0), (.80, -.45)], ["train_blanc"]), inter(plan((0, 0, .35), (0, 0, -1)), plan((0, LB - .72, .35), norme((0, -1, -1))), plan((a - .069, LB - .72, .35), norme((n[0], n[1], -1))), r=.05))]
    L = [([(-1.3, LB - .36), (a - .006, LB - .36), (a - .006, LB + .3), (-1.3, LB + .3)], .30, .95)] + [([(x, LB - .50), (e, LB - .50), (e, LB + .7), (x + 1.2 * k, LB + .7)], .12, .95) for x, e, k in COINS]
    return T + [(extrusion(c, u, v, fin="train_blanc"), prisme(c, np.eye(4), u, v, 0)) for c, u, v in L]


''' + s[j:]
r("outils=[] if haut else usinages_genou(),", "outils=usinages_genou(haut),")
# 3. mastic des coins : il deborde sur l'arrondi de la plaque et rejoint le cordon
i = s.index("def coins_genou():"); j = s.index("_A = [((0, 0), (.022, 0)")
s = s[:i] + '''def coins_genou():
    """Mastic qui comble les deux coins ouverts du compas inferieur, de part et d'autre de l'oeil, deborde sur le bord de la plaque et rejoint le cordon [P]."""
    T = []; C = [(LB - .300, .452), (LB - .345, .425), (LB - .425, .345), (LB - .507, .20), (LB - .525, .20), (LB - .525, .405), (LB - .470, .415)]
    for (x, e, k), sens, D in zip(COINS, (-1, 1), ({0: (.050, .455), 6: (.030, .507)}, {0: (.040, .455), 6: (.034, .440)})):      # sens : cote de la fourche ; D : debord et w du cote de l'oeil
        n = len(C); f = np.array([(min(x + k * (s - LB + .50) + .004, -.058) if sens > 0 else x + k * (s - LB + .50) - .004, s, w) for s, w in C]); o = np.array([(e - sens * (.003 + D.get(i, (0, 0))[0]), s, D[i][1] if i in D else w) for i, (s, w) in enumerate(C)])
        F = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]; q = Piece().ajoute(np.vstack([f, o]), F, [[(0.0, 0.0)] * len(t) for t in F], "mastic_noir"); v, t = _triangles(q); T.append(q if (np.cross(v[t[:, 0]], v[t[:, 1]]) * v[t[:, 2]]).sum() > 0 else Piece().ajoute(q.v, [t[::-1] for t in F], [[(0.0, 0.0)] * len(t) for t in F], "mastic_noir"))
    return (T[0] + T[1]).T(MB)


''' + s[j:]
# 4. cone de mastic : la base recouvre de nouveau le bout de l'ecrou
r("[.88, 1.0, 1.15, 1.36], [.040, .022, 0, -.045]", "[.88, 1.0, 1.15, 1.36], [.022, .018, 0, -.045]")
r("(.825, 0), (.825, .368), (.89, .366), (.962, .345)", "(.825, 0), (.825, .374), (.89, .372), (.962, .345)")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
