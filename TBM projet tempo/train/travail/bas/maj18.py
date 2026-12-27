p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) >= 1, a[:110]; s = s.replace(a, b) if n == 0 else s.replace(a, b, n)
def coupe(a, b, t):
    global s
    i = s.index(a); j = s.index(b, i); s = s[:i] + t + s[j:]
# etiquette de pression : support exact, memes colonnes que la grille du decor
r("def collier():\n", '''PRESSION = dict(y=13.25, z=-.14, l=1.93, h=.93)      # etiquette de pression, cote droit du collier [P]


def support_etiquette():
    """Mince support cylindrique sous l'etiquette, facettes aux colonnes de la grille du decor : l'etiquette ne s'enfonce nulle part. Piece et champ."""
    n = max(2, round(PRESSION["l"] / .28)); z = [PRESSION["z"] + (i / n - .5) * (PRESSION["l"] - .006) for i in range(n + 1)]; z = [z[0] - .012] + z + [z[-1] + .012]; y0, y1 = (PRESSION["y"] + c * (PRESSION["h"] / 2 + .010) for c in (-1, 1))
    arc = lambda q, Z: [(-math.sqrt(q * q - a * a), -a) for a in Z]; c = arc(R_COLLIER + .012, z) + arc(R_COLLIER - .03, z[::-1]); return extrusion(c, y0, y1, fin="train_blanc").T(AXEY), prisme(c, AXEY, y0, y1, 0)


def collier():
''')
r('(1.98, 14.45, 3.08), 3260)], "BAS_COLLIER")', '(1.98, 14.45, 3.08), 3260)], "BAS_COLLIER", plaques=[support_etiquette()])')
r('o=K.t(-R_COLLIER, 13.25, -.14), n=K.dt(-1, 0, 0), x=K.dt(0, 0, 1), l=1.93, h=.93,', 'o=K.t(-R_COLLIER, PRESSION["y"], PRESSION["z"]), n=K.dt(-1, 0, 0), x=K.dt(0, 0, 1), l=PRESSION["l"], h=PRESSION["h"],')
# bande : tendue du trou au bord, passe derriere vers s = 3,44
coupe("    L = [((-.56, 2.93, .0), (1, 0, 0)),", "    q = bande(", """    L = [((-.56, 2.93, .0), (1, 0, 0)), ((-.585, 2.935, .105), (.8, 0, .6)), ((-.69, 2.945, .165), (.15, 0, 1)), ((-.87, 2.97, .235), (.3, 0, 1)), ((-1.05, 3.005, .305), (.2, 0, 1)), ((-1.185, 3.055, .325), (-.1, 0, 1)), ((g(3.12) + .035, 3.12, .28), (-.7, 0, .7)),
         ((g(3.18) - .03, 3.18, .17), (-.96, 0, .25)), ((g(3.24) - .055, 3.24, .08), (-1, 0, .05)), ((g(3.30) - .06, 3.30, .0), (-1, 0, 0)), ((g(3.355) - .055, 3.355, -.08), (-1, 0, -.05)), ((g(3.40) - .02, 3.40, -.18), (-.95, 0, -.3)), ((g(3.43) + .04, 3.43, -.29), (-.6, 0, -.8)), ((g(3.445) + .16, 3.445, -.335), (0, 0, -1)),
         ((-.93, 3.44, -.35), (0, 0, -1)), ((-.79, 3.395, -.36), (0, 0, -1)), ((-.675, 3.29, -.35), (0, 0, -1)), ((-.60, 3.15, -.295), (0, 0, -1)), ((-.565, 3.02, -.19), (0, -.45, -.9)), ((-.56, 2.935, -.05), (0, -1, -.1))]
""")
r("repere((-.715, 3.45, -.39), (0, 0, -1.0), (.62, .78, 0))", "repere((-.735, 3.35, -.395), (0, 0, -1.0), (.74, -.67, 0))")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
