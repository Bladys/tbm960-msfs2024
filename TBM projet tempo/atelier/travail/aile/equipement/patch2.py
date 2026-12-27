# -*- coding: utf-8 -*-
import os
f = os.environ["FDW"] + "/pieces_aile_equipement.py"; s = open(f, encoding="utf8").read()
def rempl(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
def bloc_(debut, fin, neuf):
    global s
    i = s.index(debut); j = s.index(fin, i); s = s[:i] + neuf + s[j:]

# ---- petites vis et têtes à empreinte
bloc_("def petite_vis(d, n=8", "def _i(a, b, r)", '''def petite_vis(d, n=8, fin="visserie", h=.5):
    """vis à tête ronde, empreinte en creux ; d : diamètre de la tête"""
    r = d / 2; return revolution([(-.015, r), (.30 * d * h, .95 * r), (.42 * d * h, .46 * r), (.16 * d * h, 0)], n, fin, seuil=55)


def croix(l, w, deg=0.0):
    """contour d'une empreinte cruciforme : demi-longueur l, demi-largeur w"""
    k, t = math.cos(deg * RAD), math.sin(deg * RAD); return [(x * k - y * t, x * t + y * k) for x, y in ((l, -w), (l, w), (w, w), (w, l), (-w, l), (-w, w), (-l, w), (-l, -w), (-w, -w), (-w, -l), (w, -l), (w, -w))]


def tete(contour, creux_, h, prof, fin="visserie", fond="fond_vis", flancs=()):
    """dessus d'une tête de vis ou d'un poussoir : contour direct à la hauteur h, empreinte en creux, et flancs [(contour, z), ...] du bord vers le bas ; dessous ouvert"""
    C, E = [tuple(q) for q in contour], [tuple(q) for q in creux_]; n, m = len(C), len(E); V = [(x, y, h) for x, y in C] + [(x, y, h) for x, y in E] + [(.82 * x, .82 * y, h - prof) for x, y in E]; FA, U, fi = [], [], []; p = C + E
    def tri(B, dec, fi_, k0):
        q = [z for b in B for z in b]
        for t in tessellate_polygon([[Vector((x, y, 0)) for x, y in b] for b in B]):
            a, b, d = (q[i] for i in t); g = (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0])
            if abs(g) > 1e-12: t = tuple(t) if g > 0 else tuple(t[::-1]); FA.append(tuple(k0 + i for i in t)); U.append([(q[i][0] + dec, q[i][1]) for i in t]); fi.append(fi_)
    tri([C, E[::-1]], 0, fin, 0); k = {i: n + m - 1 - (i - n) for i in range(n, n + m)}; FA[:] = [tuple(k.get(i, i) for i in t) for t in FA]
    for i in range(m): j = (i + 1) % m; FA.append((n + j, n + i, n + m + i, n + m + j)); U.append([(8 + .05 * j, 0), (8 + .05 * i, 0), (8 + .05 * i, prof), (8 + .05 * j, prof)]); fi.append(fond)
    tri([[(.82 * x, .82 * y) for x, y in E]], 12, fond, n + m); haut = list(range(n)); hz = 0.0; prec = [(x, y, h) for x, y in C]
    for Q, z in flancs:
        o = len(V); q3 = [(x, y, z) for x, y in Q]; V += q3; dz = math.dist(prec[0], q3[0]); arc = 0.0
        for i in range(n): j = (i + 1) % n; l = math.dist(q3[i], q3[j]); FA.append((haut[i], o + i, o + j, haut[j])); U.append([(20 + arc, hz), (20 + arc, hz + dz), (20 + arc + l, hz + dz), (20 + arc + l, hz)]); fi.append(fin); arc += l
        haut = list(range(o, o + n)); hz += dz; prec = q3
    return Piece().ajoute(V, FA, U, fi)


def vis_ronde_croix(d=.44, n=12, fin="visserie"):
    """vis à tête ronde et empreinte cruciforme"""
    r = d / 2; h = .30 * d; R = lambda k: cercle(0, 0, k * r, n); return tete(R(.62), croix(.42 * r, .115 * r), h, .07, fin, flancs=[(R(.90), .60 * h), (R(.985), -.03)])


def vis_plate(d=.31, n=12, h=.006, prof=.06, fin="visserie", deg=0.0):
    """vis fraisée affleurante, empreinte cruciforme"""
    r = d / 2; return tete(cercle(0, 0, .90 * r, n), croix(.60 * r, .15 * r, deg), h, prof, fin, flancs=[(cercle(0, 0, r, n), h - .010)])


''')
rempl("from geo import Piece, somme, revolution", "from geo import tessellate_polygon, Vector, Piece, somme, revolution")

# ---- cordon de mastic, radome, vis du radar
bloc_("def contour_mastic(n=361):", "def sur_corps(y, a, cote):", '''def contour_mastic(n=361):
    """ligne (u, v) où le corps rencontre la peau : de l'extrados côté emplanture (sous l'oreille), autour de la queue, à l'extrados côté bout d'aile"""
    ce = np.array([-X0, 8.0]); v0 = -1.7; A = np.linspace(math.atan2(v0 - 8.0, 5.9), PI + math.atan2(8.0 - v0, 5.9), n); d = np.stack([np.cos(A), np.sin(A)], 1); t = np.linspace(.5, 24, 471); L = []
    for q in d: X = PEAU.point(ce + t[:, None] * q); f = nacelle(X); i = np.nonzero((f[:-1] < 0) & (f[1:] >= 0))[0][-1]; k = f[i] / (f[i] - f[i + 1]); L.append(ce + (t[i] + k * (t[i + 1] - t[i])) * q)
    L = np.array(L); s = T.longueur(L, False); g = [0.0]
    while g[-1] < s[-1]: q = T.au_long(L, [g[-1]], False)[0]; g.append(g[-1] + (.45 if q[1] < 1.3 else 1.7 if q[1] < 15 else .95 if q[1] < 20 else .32))
    g = np.array(g) * s[-1] / g[-1]; return T.au_long(L, g, False)


''')
bloc_("# --- radome : génératrice", "def generatrice(v)", '''# --- radome : génératrice (abscisse curviligne depuis le plan des vis)
_b = np.r_[np.linspace(0, .80, 7), np.linspace(.80, 1, 5)[1:]] * PI / 2; _bf = np.linspace(0, PI / 2, 2001); _ell = lambda b: np.stack([RD["cylindre"] + 11.1 * np.sin(b), RR * np.cos(b)], -1); _gf = np.vstack([[[Z_JOINT, RR]], _ell(_bf)]); _gs = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_gf, axis=0), axis=1))] + Z_JOINT
''')
rempl("r = .053; A = 2 * PI * np.arange(5) / 5; B = np.concatenate([np.stack([np.r_[r * np.sin(A), 0], q + np.r_[r * np.cos(A), 0]], 1) for q in v]); H = np.tile(np.r_[np.full(5, .003), .026], len(v)); X = C.point(B, H); FA, U = [], []",
      "r = .054; A = 2 * PI * np.arange(6) / 6; B = np.concatenate([np.stack([r * np.sin(A), q + r * np.cos(A)], 1) for q in v]); X = C.point(B, .017); FA, U = [], []      # pastilles hexagonales, à .013 in du fond")
rempl('''        for i in range(len(v)):
            for j in range(5): q = (6 * i + (j + 1) % 5, 6 * i + j, 6 * i + 5); FA.append(q); U.append([(40 * k + B[r_][0], B[r_][1]) for r_ in q])
''', '''        for i in range(len(v)): q = tuple(6 * i + j for j in range(5, -1, -1)); FA.append(q); U.append([(40 * k + B[r_][0], B[r_][1]) for r_ in q])
''')
i, j = s.index("def radar():"), s.index("    k = dict(cote=\"g\")\n    return [dict(p=R, nom=\"EQ_RADOME\"")
s = s[:i] + '''def radar():
    prof = [(Z_JOINT + .03, 0), (Z_JOINT + .03, 5.86), (Z_JOINT + .05, 5.925), (Z_JOINT + .115, 5.925), (Z_JOINT + .12, RR)] + [tuple(q) for q in _ell(_b)[:-1]] + [(RD["cylindre"] + 11.1, 0.0)]; fins = ["antenne_noire", "alu_brosse", "alu_brosse"] + ["antenne_noire"] * (len(prof) - 4)
    R = revolution(prof, 48, "antenne_noire", fins=fins, ang0=0.0).T(MR); rub, pts = bandes(); L = []
    for k in range(8): f = k * PI / 4; n = EX * math.sin(f) + EY * math.cos(f); L.append(F.repere(OR + n * (RR - .004), n, UR) @ rot("Z", 23.0 * k + 11))
    vis = garde_sens(T.seme(vis_ronde_croix(.44, 12), L)); vis.angle = 50.0
    haut = c.coule(coque_haute, (170.9, -5.4, -144.0), (185.1, 2.2, -129.4), "EQ_RADAR_COLLIER", triangles=1150, fin="fuselage_ext", pas=.05); ore = oreilles()
    bas = c.coule(corps_bas, (171.6, -10.8, -144.0), (184.5, -1.0, -129.3), "EQ_RADAR_CORPS", triangles=850, fin="fuselage_ext", pas=.07)
    que = c.coule(queue_bas, (172.6, -9.8, -154.2), (183.6, -5.0, -143.4), "EQ_RADAR_QUEUE", triangles=360, fin="fuselage_ext", pas=.06)
    C = contour_mastic(); mas = T.moulure(PEAU, C, [(-.10, -.03), (.075, -.03), (.055, .016), (-.10, .11)], "mastic_noir", ferme=False)
    E = EMPREINTE[3:-3]; X = np.stack([X0 + E[:, 0], E[:, 1]], 1); lis = T.moulure(PEAU, uv(X[:, 0], X[:, 1], "h"), [(-.02, -.02), (.040, -.02), (.040, .006), (-.02, .034)], "mastic_noir", ferme=False)
    # vis fraisées : deux derrière la fente, deux au bout de la queue, deux sur la peau du bord d'attaque à côté des oreilles
    Mv = []; av = A_FENTE - .48
    for s in (1, -1):
        q = C[np.argmin(np.where(((C[:, 0] + X0) * -s > 0) & (C[:, 1] > 2), np.abs(PEAU.point(C)[:, 2] - av), 99))]; y = PEAU.point(q[None])[0, 1] - .64; p, n = sur_corps(y, av, s); Mv.append(F.repere(p, n, (0, 0, 1)) @ rot("Z", 30 + 20 * s))
    gros = T.seme(vis_plate(.46, 14, .012, .08), Mv); Mb = []
    for s in (1, -1):
        x = X0 + .85 * s; y = np.linspace(-6.0, -9.0, 300); P = np.stack([np.full(300, x), y, np.full(300, A_QUEUE + .62)], 1); f = nacelle(P); i = np.nonzero((f[:-1] < 0) & (f[1:] >= 0))[0][-1]; p = P[i]; Mb.append(F.repere(p, c.gradient(nacelle, p[None])[0], (0, 0, 1)))
    gros = gros + T.seme(vis_plate(.25, 10, .008), Mb) + T.seme(vis_plate(.30, 12), [pose(x, float(G.BOUDIN_H(x)) + G.RETRAIT_VIS_BOUDIN, "h") for x in (183.45, 172.55)])
''' + s[j:]
rempl('dict(p=haut, nom="EQ_RADAR_COLLIER", libelle="Collier du dessus : deux oreilles posées sur le bord d\'attaque et carénage qui meurt sur l\'extrados", ref="[M] F-HEGM, vue de dessus officielle ; [E] congés", eclate=(0, 9, 6), atlas="Y", densite=1.2, niv=5, **k),',
      'dict(p=haut, nom="EQ_RADAR_COLLIER", libelle="Capot du dessus : prolonge le radome et meurt en langue sur l\'extrados", ref="[M] F-HEGM, EBACE 554, TBM 980, vue de dessus officielle ; [E] congés", eclate=(0, 9, 6), atlas="Y", densite=1.2, niv=5, **k),\n            dict(p=ore, nom="EQ_RADAR_OREILLES", libelle="Oreilles du capot : deux lèvres minces qui passent au-dessus du bord d\'attaque sans le toucher", ref="[M] bord et pli mesurés sur quatre photos calées ; [E] épaisseur, filet en relief", eclate=(0, 9, 6), atlas="Y", densite=1.3, niv=5, **k),')
rempl('libelle="Vis fraisées de la queue de nacelle et du collier"', 'libelle="Vis fraisées de la queue de nacelle et du bord d\'attaque"')

# ---- pitot
rempl("trous = somme([revolution([(0, .055), (.004, .048), (.004, 0)], 8,", "trous = somme([revolution([(0, .055), (.004, 0)], 8,")
rempl('"EQ_PITOT_TUBE", triangles=780', '"EQ_PITOT_TUBE", triangles=560')
# ---- purges
i, j = s.index("        M = pose(x, a, \"b\"); D = Decale(x, a, \"b\"); cuv = T.moulure("), s.index('        n = "EXT" if i == 0 else "INT"')
s = s[:i] + '''        M = pose(x, a, "b"); D = Decale(x, a, "b"); cuv = T.moulure(PEAU, D(cercle(0, 0, 1.16, 24)), [(-.14, -.04), (.12, -.04), (.10, .012), (-.14, .016)], "anodise_noir"); br = revolution([(-.05, 1.06), (.012, 1.06), (.030, 1.03), (.030, .64), (.018, .40)], 24, "alu_noir_fond"); jo = revolution([(.02, .580), (.066, .560), (.066, .525), (.02, .49)], 20, "joint_noir")
        t = [(.52 * math.cos(q), max(-.40, min(.40, .52 * math.sin(q)))) for q in np.linspace(0, 2 * PI, 20, endpoint=False)]; po = tete([(.95 * x_, .95 * y_) for x_, y_ in t], croix(.27, .045, 45), .105, .07, "bronze", "interieur_noir", flancs=[(t, .080), (t, -.01)]); vis = T.seme(revolution([(.02, .088), (.046, .070), (.036, 0)], 7, "visserie", seuil=60), [tra(.835 * math.cos(q), .835 * math.sin(q), 0) for q in np.radians(np.arange(8) * 45 + 22.5)])
''' + s[j:]
rempl('dict(p=cuv + (br + jo + po).T(M), nom="EQ_PURGE_" + n,', 'dict(p=garde_sens(cuv + (br + jo + po).T(M)), nom="EQ_PURGE_" + n, ouvert=1,')
# ---- bouchon
rempl("emb = revolution([(-.16, rb - .45), (-.16, rt + .32), (-.23, rt + .32), (-.23, rb + .05), (-1.05, rb - .02), (-1.05, rb - .20), (-.30, rb - .20), (-.24, rb - .45)], 40,", "emb = revolution([(-.16, rb - .45), (-.16, rt + .32), (-.24, rt + .32), (-.24, rb + .02), (-1.05, rb - .02), (-1.05, rb - .20)], 28,")
rempl("joint = revolution([(-.18, rt - .24), (-.065, rt - .24), (-.065, rt - .015), (-.18, rt - .015)], 40,", "joint = revolution([(-.18, rt - .24), (-.065, rt - .24), (-.065, rt - .015), (-.18, rt - .015)], 36,")
rempl("rw = BO[\"x\"], BO[\"a\"], BO[\"d\"] / 2, BO[\"trou\"], BO[\"d_blanc\"] / 2; D = Decale(x, a, \"h\"); M = pose(x, a, \"h\"); n = 44;", "rw = BO[\"x\"], BO[\"a\"], BO[\"d\"] / 2, BO[\"trou\"], BO[\"d_blanc\"] / 2; D = Decale(x, a, \"h\"); M = pose(x, a, \"h\"); n = 40;")
# ---- vis de la palette
rempl('vis = T.seme(T.vis_fraisee(.30, "visserie", "croix", h=.004, n=12), T.reperes(PEAU,', 'vis = T.seme(vis_plate(.30, 12, .004), T.reperes(PEAU,')
open(f, "w", encoding="utf8").write(s)
