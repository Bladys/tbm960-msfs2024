import os
S = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/src/"; N = {}
def change(f, L):
    t = N.get(f) or open(S + f, encoding="utf-8").read()
    for a, b in L:
        assert t.count(a) == 1, (f, t.count(a), a[:100]); t = t.replace(a, b)
    N[f] = t; print(f, len(L), "changements")
change("bandeau.py", [
("ZG = -1.2                                              # face du GMC, en retrait de la tole", "ZG = -.1; HT = 1.75                                     # face du GMC, a fleur de la tole ; saillie de ses touches (hauteurs relevees par balayage de plans entre 01b, 01c, 01a et 04a)"),
('(3.93, 18.87, 19.5, 15.0), "CEN_023": (2.44, 18.88, 19.4, 15.0), "CEN_024": (-.71, 18.88, 19.6, 15.0), "CEN_025": (-3.34, 18.92, 23.5, 19.0), "CEN_026": (-5.00, 18.87, 19.5, 15.0)', '(3.93, 18.87, 19.5, 13.5), "CEN_023": (2.44, 18.88, 19.4, 13.5), "CEN_024": (-.71, 18.88, 19.6, 13.5), "CEN_025": (-3.34, 18.92, 23.5, 27.4), "CEN_026": (-5.00, 18.87, 19.5, 13.5)'),
("15.9, -8.6 + ZG)", "15.9, -9.7 + ZG)"),
("p = [(0, -1.6), (0, .15), (.55, .75), (.75, .80)] if not H else [(0, -1.8), (0, .1)] + conge(0, .1, .6, .78, 5)[1:] + [(.95, .82)]", "p = [(0, -1.6), (0, HT - .65), (.55, HT - .05), (.75, HT)] if not H else [(0, -1.8), (0, HT - .7)] + conge(0, HT - .7, .6, HT - .02, 5)[1:] + [(.95, HT + .02)]"),
("H_COUR, H_SPD = 14.5, 29.0 ", "H_COUR, H_SPD = 13.0, 27.4 "),
("corps de 14,4 mm sur 14,5 de haut", "corps de 14,4 mm sur 13 de haut"),
("(5.45, h, 0), (5.45, 11.0, 0), (3.4, 11.0, 0)] if not H", "(5.45, h, 0), (5.45, h - 3.5, 0), (3.4, h - 3.5, 0)] if not H"),
("(5.45, h - .2, 0), (5.45, 11.0, 0), (3.4, 11.0, 0)]\n", "(5.45, h - .2, 0), (5.45, h - 3.5, 0), (3.4, h - 3.5, 0)]\n"),
('q = [(5.0, 12.7), (5.0, h - .8), (4.3, h)] if not H else [(5.0, 12.7), (5.0, h - 1.0)]', 'b = H_COUR - 1.8; q = [(5.0, b), (5.0, h - .8), (4.3, h)] if not H else [(5.0, b), (5.0, h - 1.0)]'),
('"""Boutons du GMC, 15 mm de haut,', '"""Boutons du GMC, 13,5 mm de haut,'),
# MD302 : encastre, face a 0,5 mm au-dessus de la tole, joint noir de 0,8 mm, encoches rondes autour des vis
("MD = (X_(9.28), V_(19.37), 139.7, 60.2, 8.4); MDX = 32.0; MD_IMG = (48.8, 36.6)\n", """MD = (X_(9.28) - .15, V_(19.37) + .15, 139.7, 60.2, 8.4); MDX = 32.0; MD_IMG = (48.8, 36.6)
ZMD = -7.9; JMD, JMD_BAS = .8, .6                      # l'instrument est encastre : sa face depasse de 0,5 mm (vis triangulees sur 01a, 01b, 01c et 04a) ; jour noir autour, plus etroit en bas contre le pli


def _tour_md(H=0):
    \"\"\"Contours du cadre du MD302, memes rangs : N avec les encoches d'angle, D sans. Rend (N, D, E, quarts, cotes).\"\"\"
    l, h = 69.85, 30.1; mx = reparti(-62.0, 62.0, 11); my = reparti(-22.0, 22.0, 11); BO = [(x, -h) for x in mx]; DR = [(l, y) for y in my]; HA = [(-x, h) for x in mx]; GA = [(-l, -y) for y in my]; k = 8 if H else 3; a, b, r, rn = 7.4, 7.2, 2.0, 3.7; kn = 10 if H else 4

    def encoche(sx, sy):
        x, y = sx * (l - a), sy * (h - b); return np.array([(sx * l, y), (x + sx * rn, y)] + [(x + sx * rn * (1 - math.sin(t)), y + sy * rn * (1 - math.cos(t))) for t in np.linspace(0, math.pi / 2, kn + 1)[1:-1]] + [(x, y + sy * rn), (x, sy * h)])
    E = [encoche(-1, -1), encoche(1, -1)[::-1], encoche(1, 1), encoche(-1, 1)[::-1]]; D = []
    for i, (sx, sy, t0) in enumerate(((-1, -1, 180), (1, -1, 270), (1, 1, 0), (-1, 1, 90))): D.append(np.vstack([[E[i][0]], [(sx * (l - r) + r * math.cos(math.radians(t0 + 90 * j / k)), sy * (h - r) + r * math.sin(math.radians(t0 + 90 * j / k))) for j in range(k + 1)], [E[i][-1]]]))
    t = lambda C: np.vstack([C[0], BO, C[1], DR, C[2], HA, C[3], GA]); return t(E), t(D), E, D, (BO, DR, HA, GA)


def cont_md(d, H=0, u=None, v=None):
    \"\"\"Ouverture de la tole autour du MD302, reduite de d ; dans le plan « bandeau » (ou autour de l'origine si u = v = 0).\"\"\"
    C = decale(_tour_md(H)[1], d - JMD); C[:, 1] = np.maximum(C[:, 1], d - 30.1 - JMD_BAS); return C + ((MD[0], MD[1]) if u is None else (u, v))
"""),
('''    """Cadre 139,7 x 60,2 x 8,4 : quatre pattes d'angle en retrait de 3,3 mm, deux fenetres biseautees, cellule en haut. Origine au milieu, z = 0 sur la tole."""
''', '''    """Cadre 139,7 x 60,2 : quatre pattes d'angle noires en retrait de 3,3 mm sous des encoches rondes, deux fenetres biseautees, cellule en haut. Origine au milieu ; face a z = 8,4, tole a z = 7,9 (l'instrument est encastre), joint noir autour."""
'''),
("p = Fab(); F = \"alu_noir_md\"; l, h, e = 69.85, 30.1, 8.4; mx = reparti(-62.0, 62.0, 11); my = reparti(-22.0, 22.0, 11); BO = [(x, -h) for x in mx]; DR = [(l, y) for y in my]; HA = [(-x, h) for x in mx]; GA = [(-l, -y) for y in my]; k = 8 if H else 3; c = .4; zp = e - 3.3; a, b, r, rn = 7.4, 7.2, 2.0, 1.2; kn = 6 if H else 2\n",
 "p = Fab(); F = \"alu_noir_md\"; e = 8.4; c = .4; zp = e - 3.3; zg = zp - 1.7; ZT = -ZMD; N, C, E, D, (BO, DR, HA, GA) = _tour_md(H); O = cont_md(0, H, 0, 0)\n"),
('''
    def encoche(sx, sy):
        x, y = sx * (l - a), sy * (h - b); return np.array([(sx * l, y), (x + sx * rn, y)] + [(x + sx * rn * (1 - math.sin(t)), y + sy * rn * (1 - math.cos(t))) for t in np.linspace(0, math.pi / 2, kn + 1)[1:-1]] + [(x, y + sy * rn), (x, sy * h)])
    E = [encoche(-1, -1), encoche(1, -1)[::-1], encoche(1, 1), encoche(-1, 1)[::-1]]; D = []
    for i, (sx, sy, t0) in enumerate(((-1, -1, 180), (1, -1, 270), (1, 1, 0), (-1, 1, 90))): D.append(np.vstack([[E[i][0]], [(sx * (l - r) + r * math.cos(math.radians(t0 + 90 * j / k)), sy * (h - r) + r * math.sin(math.radians(t0 + 90 * j / k))) for j in range(k + 1)], [E[i][-1]]]))
    tour_ = lambda C: np.vstack([C[0], BO, C[1], DR, C[2], HA, C[3], GA]); N = tour_(E); A = [en3(decale(N, d), z) for d, z in conge(0, e - c, c, e, 5 if H else 1)]; p.mur([en3(tour_(D), .02), en3(tour_(D), zp)], F); p.plan(A, F)
''', '''    p.mur([en3(O, ZT - .3), en3(O, zg), en3(C, zg)], "fond_joint"); A = [en3(decale(N, d), z) for d, z in conge(0, e - c, c, e, 5 if H else 1)]; p.mur([en3(C, zg), en3(C, zp)], "noir_mat"); p.plan(A, F)
'''),
('if not H: t = rond(x, y, 2.7, 12); q = lambda R_, z: en3(rond(x, y, R_, 12), z); p.region([lo, t], zp, F, 0, o); p.mur([en3(t, zp), q(2.55, zp + .05), q(2.55, zp + .7), q(2.3, zp + 1.0)], ["fond_joint", "vis_acier", "vis_acier"]); hx = rond(x, y, 1.35, 6, .3 + i); p.region([rond(x, y, 2.3, 12), hx], zp + 1.0, "vis_acier", 0, (p.ilot(), 0)); p.trou(hx, zp + 1.0, zp - .1, "noir_mat"); continue',
 'zv = zp + 2.4; hx = rond(x, y, 1.6, 6, .3 + i)\n        if not H: t = rond(x, y, 2.85, 14); q = lambda R_, z: en3(rond(x, y, R_, 14), z); p.region([lo, t], zp, "noir_mat", 0, o); p.mur([en3(t, zp), q(2.7, zp + .05), q(2.7, zv - .45), q(2.25, zv)], ["fond_joint", "vis_acier", "vis_acier"]); p.region([rond(x, y, 2.25, 14), hx], zv, "vis_acier", 0, (p.ilot(), 0)); p.trou(hx, zv, zv - 1.3, "noir_mat"); continue'),
('t = rond(x, y, 2.75, 40); q = lambda R_, z: en3(rond(x, y, R_, 40), z); p.region([lo, t], zp, F, 0, o); p.mur([en3(t, zp), q(2.7, zp - .3), q(2.55, zp - .3), q(2.55, zp + .7), q(2.3, zp + 1.0)], ["fond_joint", "fond_joint", "vis_acier", "vis_acier"]); hx = rond(x, y, 1.35, 6, .3 + i); p.region([rond(x, y, 2.3, 40), hx], zp + 1.0, "vis_acier", 0, (p.ilot(), 0)); p.trou(hx, zp + 1.0, zp - .4, "noir_mat")',
 't = rond(x, y, 2.9, 48); q = lambda R_, z: en3(rond(x, y, R_, 48), z); p.region([lo, t], zp, "noir_mat", 0, o); p.mur([en3(t, zp), q(2.85, zp - .3), q(2.7, zp - .3)] + [q(2.15 + .55 * math.cos(a), zv - .55 + .55 * math.sin(a)) for a in np.linspace(0, math.pi / 2, 7)], ["fond_joint", "fond_joint"] + ["vis_acier"] * 7); p.region([rond(x, y, 2.15, 48), hx], zv, "vis_acier", 0, (p.ilot(), 0)); p.trou(hx, zv, zv - 1.4, "noir_mat")'),
# plaque d'immatriculation : bloc de plexiglas de 4,8 mm
('"""Immatriculation (plexiglas biseaute de 2,5 mm sur fond noir) et etiquette HOMESAFE (0,4 mm)."""', '"""Immatriculation (bloc de plexiglas biseaute de 4,8 mm sur fond noir, photo 01b) et etiquette HOMESAFE (0,4 mm)."""'),
('[(0, 0), (0, 1.0), (1.4, 2.4), (1.5, 2.45)] if not H else [(0, 0), (0, .9)] + [(.15 * i, .9 + .15 * i) for i in range(1, 10)] + [(1.45, 2.42), (1.7, 2.45)], k, "plexi_noir"); q.m = [m if min(q.v[i, 2] for i in f) > 2.41 else "plexi_biseau"', '[(0, 0), (0, 3.2), (1.55, 4.72), (1.7, HI)] if not H else [(0, 0), (0, 3.0), (.05, 3.15)] + [(.05 + .15 * i, 3.15 + .157 * i) for i in range(1, 11)] + [(1.65, 4.765), (1.9, HI)], k, "plexi_noir"); q.m = [m if min(q.v[i, 2] for i in f) > HI - .02 else "plexi_biseau"'),
("MICRO = (X_(5.57), V_(20.06))\n", "MICRO = (X_(5.57), V_(20.06)); HI = 4.8\n"),
])
change("ecrans.py", [("R_PLI = 1.4\n", "R_PLI = 1.1\n")] if "R_PLI = 1.4\n" in open(S + "ecrans.py", encoding="utf-8").read() else [("R_PLI = 1.4", "R_PLI = 1.1")])
change("construit.py", [
("; md = lambda d: cadre(BA.MD[0] - 66 + d, BA.MD[0] + 66 - d, BA.MD[1] - 27 + d, BA.MD[1] + 27 - d, 1, 1)\n", "\n"),
("tr = [BA.bourrelet(H)[1], md(0), ca(", "tr = [BA.bourrelet(H)[1], ca("),
("[lambda d: BA.cont_gmc(d, k)])", "[lambda d: BA.cont_gmc(d, k), lambda d: BA.cont_md(d / 1.5, H)])"),
('fixe("GAU_007", BA.md302, B.M(u, v_), 1.25)', 'fixe("GAU_007", BA.md302, B.M(u, v_, BA.ZMD), 1.25)'),
("B.M(u + (2 * k - 1) * BA.MDX, v_, 5.2)", "B.M(u + (2 * k - 1) * BA.MDX, v_, 5.2 + BA.ZMD)"),
('.pose("GAU_008", B.M(u, v_ - 20.9, BA.MD[4]), densite=1.3)', '.pose("GAU_008", B.M(u, v_ - 20.9, BA.MD[4] + BA.ZMD), densite=1.3)'),
])
change("textes.py", [("n=BA.MD[4] + 16.3 + .07", "n=BA.MD[4] + BA.ZMD + 16.3 + .07"), ("z = BA.ZG + .80 + .06", "z = BA.ZG + BA.HT + .06"), ("nuit=False, n=2.45 + .06)", "nuit=False, n=BA.HI + .06)")])
for f, t in N.items(): open(S + f + ".neuf", "w", encoding="utf-8", newline="\n").write(t)
for f in N: os.replace(S + f + ".neuf", S + f)
print("ecrit")
