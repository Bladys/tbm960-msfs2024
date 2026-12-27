# -*- coding: utf-8 -*-
"""tour 7, module escalier : corrections du juge appliquees sur avant/tour7_pieces_fus_escalier.py (relancable)."""
R = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/"; s = open(R + "escalier_coffre/avant/tour7_pieces_fus_escalier.py", encoding="utf-8").read()
def change(s, a, b, n=1):
    assert s.count(a) == n, (s.count(a), a[:90]); return s.replace(a, b)
# 2 et 10. dessous des marches
i = s.index("    ga, gr = garni; f0, f1 = -g + .02, g - .02;"); j = s.index("\n\nLIB = {", i)
s = s[:i] + '''    ga, gr = garni; f0, f1 = -g + .02, g - .02; P0 = np.array([u0 + .06 - recul, v - .44]); P1_ = np.array([b[0] - .24, b[1] + .06]); p, (cp, cn) = coussin(P0, P1_, f0, f1, gr, ga, TIRETTE if nom == "MARCHE_BAS" else None)
    met(p, "ESC_%s_DESSOUS" % nom, "ESC_" + nom, LIB[nom][4], "[M] bord roulé ; [E] gorge piquée", tuple(np.array(ECL[nom]) + (0, -5, 0)), detail="CUIR", densite=D_CUIR, ouvert=1)
    r = Piece()
    for c_ in cp: r = r + RB.ruban(c_, cn, "couture_sombre", largeur=.20, leve=.006, ferme=True)
    r.sens = True; met(r, "ESC_%s_DESSOUS_COUTURE" % nom, "ESC_" + nom, "Double piqûre du dessous garni, de part et d'autre de la gorge", "[E]", tuple(np.array(ECL[nom]) + (0, -6, 0)), atlas="U", ouvert=1)


D_CUIR = .5                                                      # similicuir : meme finesse que les housses et l'issue (un seul carreau de grain par planche)
TIRETTE = (2.30, 4.35)                                           # place de la tirette : distance au bord arriere du dessous garni, station f [M] cab960_porte


def coussin(P0, P1_, f0, f1, gr, ga, trou=None):
    """dessous garni d'une marche : bord roule, marge plate, gorge piquee, milieu a peine rembourre ; ouvert au droit de la tirette. Rend la piece, puis les deux lignes de couture et leur normale."""
    l = float(np.linalg.norm(P1_ - P0)); d = (P1_ - P0) / l; n_ = np.array([d[1], -d[0]]); w = f1 - f0; ep = lambda f: gr + (ga - gr) * (np.asarray(f) - f0) / w

    def pt(q, h): q = np.asarray(q, float); e = ep(q[:, 1]) + h; return np.c_[P0 + q[:, :1] * d + e[:, None] * n_, q[:, 1]]

    def tour_(o, r0=.24):
        r = max(r0 - o, .10); x0, x1, y0, y1 = o, l - o, f0 + o, f1 - o; Q = []
        for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)): Q += [(cx + r * math.cos(math.radians(a0 + t)), cy + r * math.sin(math.radians(a0 + t))) for t in (0, 30, 60, 90)]
        return np.array(Q)
    prof = [(0, None), (0, -.105), (.018, -.050), (.055, -.014), (.115, 0), (.66, 0), (.705, -.010), (.735, -.050), (.765, -.010), (.81, .006), (1.05, .022)]; V, U = [], []
    for o, h in prof:
        q = tour_(o); z = -ep(q[:, 1]) + .01 if h is None else np.full(len(q), h); V.append(pt(q, z)); k = tour_(0) - tour_(.05); k = k / np.linalg.norm(k, axis=1)[:, None]; U.append(q + k * np.maximum(-z - .03, 0)[:, None] * (o < .05))
    n = len(V[0]); Fa, Uv = [], []
    for a in range(len(V) - 1):
        for i in range(n): c = [(a, i), (a, (i + 1) % n), (a + 1, (i + 1) % n), (a + 1, i)]; Fa.append(tuple(x * n + y for x, y in c)); Uv.append([tuple(U[x][y]) for x, y in c])
    P = np.concatenate(V); S = np.r_[n_, 0.0]; m = len(prof) - 2; q = P[[m * n, m * n + 1, (m + 1) * n + 1]]
    if np.cross(q[1] - q[0], q[2] - q[0]) @ S < 0: Fa = [f[::-1] for f in Fa]; Uv = [u[::-1] for u in Uv]
    k = list(range(n)); q = P[k]; k = k[::-1] if np.cross(q[1:-1] - q[0], q[2:] - q[0]).sum(0) @ S > 0 else k; Fa.append(tuple(k)); Uv.append([tuple(U[0][i]) for i in k])      # dessus ferme : au bord arriere de la marche du bas, l'oeil passe derriere le tapis et tombait sur l'envers du coussin
    R = Piece().ajoute(P, Fa, Uv, GARNI); dedans_ = [[tuple(x) for x in tour_(prof[-1][0])]]
    if trou: dedans_.append(rect(1.96, 1.20, .30, *trou))
    pl = np.array([x for b_ in dedans_ for x in b_]); W = pt(pl, prof[-1][1]); Fa, Uv = [], []
    for t in tessellate_polygon([[Vector((x, y, 0)) for x, y in b_] for b_ in dedans_]):
        a, b_, c = W[list(t)]; k = np.cross(b_ - a, c - a)
        if np.linalg.norm(k) < 1e-9: continue
        t = tuple(t) if k @ S > 0 else tuple(t)[::-1]; Fa.append(t); Uv.append([tuple(pl[x]) for x in t])
    R = propre(R + Piece().ajoute(W, Fa, Uv, GARNI)); R.sens = True; R.angle = 60.0; T_ = [pt(tour_(o), h) for o, h in ((.52, 0), (.95, .016))]; return R, (T_, tuple(S))


''' + s[j + 2:]
s = change(s, '''    q = dalle(rect(2.05, 1.30, .10), -.95, .03, .03, .02, [(rect(1.65, .86, .16, 0, .04), -.62, .03, "fond_vis")], "chrome") + dalle(rect(1.60, .34, .10, 0, -.20), -.18, -.02, .03, .03, [], "chrome")
    ga, gr = 1.36, .30; f = 5.62; e_ = gr + (ga - gr) * (f + 6.21) / 12.42; P0, P1_ = np.array([13.98, -19.24]), np.array([22.56, -19.43]); d = (P1_ - P0) / np.linalg.norm(P1_ - P0); n_ = np.array([d[1], -d[0]]); o = P0 + 1.25 * d + n_ * e_''',
'''    q = dalle(rect(2.16, 1.40, .38), .010, .075, .030, 0, [(rect(1.74, .98, .24), None, .030, None)], "chrome", pans=2) + dalle(rect(1.90, 1.14, .30), -.66, .030, 0, 0, [(rect(1.74, .98, .24), -.58, 0, "noir_mat", .10)], "noir_satin")      # cadre chrome a levre ronde, cuvette sombre
    pal = dalle(rect(1.40, .70, .16, 0, -.36), -.035, .035, .025, .025, [], "chrome", pans=2) + dalle(rect(1.30, .13, .05, 0, -.655), -.12, .02, .02, .04, [], "chrome"); q = q + pal.T(tra(0, .40, -.10) @ G_rotx(24)) + tige(-.86, .86, .055, 10, "acier_nu", .01).T(repere((0, .40, -.10), (1, 0, 0), (0, 1, 0)))      # palette basculante, son bec replie et son axe
    q = q + dalle([(-.16, -.50), (.16, -.50), (.12, -.30), (-.12, -.30)], -.46, -.36, .02, .02, [], "acier_nu")                                                      # patte de verrou, au fond
    ga, gr = 1.36, .30; s_, f = TIRETTE; e_ = gr + (ga - gr) * (f + 6.21) / 12.42 + .022; P0, P1_ = np.array([13.92 + .06 - .60, -18.80 - .44]), np.array([22.56, -19.43]); d = (P1_ - P0) / np.linalg.norm(P1_ - P0); n_ = np.array([d[1], -d[0]]); o = P0 + s_ * d + n_ * e_''')
s = change(s, "def tirette():\n", "def G_rotx(a): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return np.array([[1.0, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1]])\n\n\ndef tirette():\n")
s = change(s, '"Tirette chromée encastrée dans le dessous garni, pour tirer l\'escalier depuis la cabine", "[P]"', '"Tirette encastrée dans le dessous garni : cadre chromé, cuvette sombre, palette à charnière et patte de verrou", "[M] place et cadre, cab960_porte ; [E] mécanisme"')
# 9. galet et butees
s = change(s, '(ZE + .135, .17), (ZE + .06, .10), (ZE + .02, 0)], 36, "plastique_blanc", seuil=50).T(tra(14.25, -17.00, 0))', '(ZE + .135, .30), (ZE + .105, .27), (ZE + .105, 0)], 36, "mastic_creme", seuil=50).T(tra(14.25, -17.00, 0)) + (tige(ZE + .095, ZE + .125, .235, 20, "inox", .012) + tete(.30, .085, "six", "acier_nu", 16).T(tra(0, 0, ZE + .120))).T(tra(14.25, -17.00, 0))      # galet de nylon ivoire, rondelle et axe a six pans creux')
s = change(s, '(.17, .20), (.17, 0)], 18, "teflon", seuil=30)', '(.17, .20), (.17, 0)], 18, "caoutchouc_noir", seuil=30)')
# 8. marchepied
s = change(s, '[], NOIR); e = dalle(rect(1.00, .58, .08), 2.285, 2.385, .02, .02)', '[(rect(.60, .20, .09), 2.24, .02, None)], POLI); e = dalle(rect(1.00, .58, .08), 2.285, 2.385, .02, .02)')
s = change(s, '"Marche basse noire, antidérapante, à embouts polis", "[M] [P]"', '"Barreau du bas en alliage poli, entre ses deux embouts", "[O] fait 90 : barre basse polie ; [M]"')
i = s.index('; met(bande_marche(dalle(rect(.96, .54, .09), -2.30, 2.30, .03, .03)).T(M_BARR)'); j = s.index("\n", i); s = s[:i] + s[j:]
s = change(s, '"""barreau noir du bas, embouts polis contre les jambes [M] N960DH ; [P] TBM 980, 910."""', '"""barreau poli du bas, embouts polis contre les jambes [M] N960DH ; [P] TBM 980, 910."""')
s = change(s, "for q, a, t in ((-.13, 0, 0), (-.08", "for q, a, t in ((-1.15, 0, 0), (-.55, 0, 0), (-.13, 0, 0), (-.08")
s = change(s, "for x, z in ((c, zi), (l - c, zi), (l, zi + c), (l, zo - c), (l - c, zo), (c, zo), (0, zo - c), (0, zi + c))])", "for x, z in ((c, zi), (.25 * l, zi), (.31 * l, zi + dg), (.69 * l, zi + dg), (.75 * l, zi), (l - c, zi), (l, zi + c), (l, zo - c), (l - c, zo), (.75 * l, zo), (.69 * l, zo - dg), (.31 * l, zo - dg), (.25 * l, zo), (c, zo), (0, zo - c), (0, zi + c))])")
s = change(s, "        S.append([(*(a + u * x), z) for x, z in ((c, zi)", "        dg = .085 if 14 <= k <= len(P) - 7 else 0.0      # ame evidee des deux cotes, du dessous du cran au-dessus du talon\n        S.append([(*(a + u * x), z) for x, z in ((c, zi)")
s = change(s, "(2.885, .318), (2.92, .28), (2.92, 0)], 24, POLI, ferme=False, seuil=30))", "(2.885, .318), (2.92, .28), (2.92, 0)], 24, POLI, ferme=False, seuil=30) + tete(.40, .07, \"six\", \"acier_nu\", 16).T(tra(0, 0, 2.915)))")
open(R + "avion/src/fuselage/pieces_fus_escalier.py", "w", encoding="utf-8", newline="\n").write(s); print("ecrit escalier")
