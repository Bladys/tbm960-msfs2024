p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:140]); s = s.replace(a, b)
r("    for x, e, k in ((a - .015, a - .006, -.18), (b + .008, b + .002, .136)): L.append(([(x, LB - .56), (e, LB - .56), (e, LB + .7), (x + 1.26 * k, LB + .7)], -.75, .85))",
  "    for x, e, k in COINS: L.append(([(x, LB - .50), (e, LB - .50), (e, LB + .7), (x + 1.2 * k, LB + .7)], .12, .85))")
r('''def usinages_genou():''', '''COINS = ((OEIL_B[0] - .015, OEIL_B[0] - .006, -.17), (OEIL_B[1] + .010, OEIL_B[1] + .002, .28))      # coins ouverts : x de la pointe, x du bord cote oeil, pente du bord cote fourche [P]


def usinages_genou():''')
i = s.index("def coins_genou():"); j = s.index("_A = [((0, 0), (.022, 0)")
s = s[:i] + '''def coins_genou():
    """Mastic qui comble les deux coins ouverts du compas inferieur, de part et d'autre de l'oeil, et deborde en haut sur l'oeil [P]."""
    T = []; C = [(LB - .345, .435), (LB - .425, .345), (LB - .507, .20), (LB - .525, .20), (LB - .525, .405)]; bord_ = {0: .046, 4: .003}
    for (x, e, k), sens in zip(COINS, (-1, 1)):                                                       # sens : cote de la fourche
        p = extrusion(C, 0, 1, fin="mastic_noir").T(PYZ); f = (p.v[:, 0] > .5) == (sens > 0); s, w = p.v[:, 1], p.v[:, 2].copy(); d = np.array([next((v for n, v in bord_.items() if abs(C[n][0] - a) + abs(C[n][1] - b) < 1e-6), 0.0) for a, b in zip(s, w)])
        X = np.where(f, x + k * (s - LB + .50) + sens * .004, e - sens * (.003 + d)); p.v = np.stack([X, s, w + (~f & (d > .01)) * .020], 1); T.append(p)
    return (T[0] + T[1]).T(MB)


''' + s[j:]
r("[.88, 1.0, 1.15, 1.36], [.022, .018, 0, -.045]", "[.88, 1.0, 1.15, 1.36], [.040, .022, 0, -.045]")
r("(.825, 0), (.825, .374), (.89, .372), (.962, .345)", "(.825, 0), (.825, .368), (.89, .366), (.962, .345)")
r("bosse(bosse(cone, .016, 6.5, 1.9), .008, 15.0, .6)", "bosse(bosse(cone, .016, 6.5, 3.1), .007, 13.0, 2.2)")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
