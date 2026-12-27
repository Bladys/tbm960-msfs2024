# remplace la partie main courante de pieces_fus_escalier.py
f="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src/pieces_fus_escalier.py"
s=open("pieces_avant_rampe.py",encoding="utf8").read()
i=s.index("# ================================================================== 2. main courante"); j=s.index("# ================================================================== 3. marchepied du pilote")
new='''# ================================================================== 2. main courante
R_ = "RAMPE"; TT = (K.R_BOUT - K.R_RAC) / np.linalg.norm(K.R_BOUT - K.R_RAC); LT = float(np.linalg.norm(K.R_BOUT - K.R_RAC)); XS = float((K.R_S - K.R_RAC) @ TT); RT = .492      # direction du tube, longueur jusqu'au centre de la boule, vis de la biellette ; rayon : 25 mm
PLAN = K.R_T                                                     # (s, y, z) -> H : plan lace de la rampe, z vers l'arriere, donc vers celui qui regarde
PLANF = np.diag([1.0, 1.0, -1.0, 1.0]); PLANF[2, 3] = K.A_F; zf = lambda a: K.A_F - a      # pieces fixes, contre le montant avant : (x, y, zf(a)) -> H
ZB = dict(arriere=(-.070, .030), biellette=(-.222, -.078), avant=(-.335, -.240))             # epaisseurs de la genouillere : joue arriere, biellette, joue avant


def axe2(o, d):
    """repere du plan de la rampe : origine o, X le long de d, Y a gauche, Z vers l'arriere."""
    d = np.asarray(d, float) / np.linalg.norm(d); M = np.eye(4); M[:2, 0] = d; M[:2, 1] = (-d[1], d[0]); M[:2, 3] = o; return PLAN @ M


def tube_rampe():
    """Tube poli de 25 mm : rainure du dessous, ou plonge puis se couche la biellette ; gorge, et embout en boule [M] F-HAHF, N960DH, N2PD."""
    n = 32; za, zb = -.244, -.048; t = np.linspace(math.asin(zb / RT), math.asin(za / RT) + 2 * math.pi, n - 1); rond_ = [(RT * math.sin(x), -RT * math.cos(x)) for x in t]; m = [za + (zb - za) / 3, zb - (zb - za) / 3]
    plein = rond_ + [(z, -math.sqrt(RT * RT - z * z)) for z in m]; fendu = rond_ + [(za, .315), (zb, .315)]      # sections (z, y) ; la rainure est ouverte vers le bas
    S = lambda x, q, k=1.0: [(x, y * k, z * k) for z, y in q]; x0, x1 = 1.04, XS + .43
    p = loft([S(0, plein, .96), S(.018, plein), S(x0, plein), S(x0, fendu), S(x1, fendu), S(x1, plein), S(LT - .115, plein), S(LT - .10, plein, .97), S(LT - .10, plein, .90)])
    e = revolution([(LT - .11, 0), (LT - .11, .452), (LT - .085, .452), (LT - .085, .492), (LT - .070, .503), (LT, .503)] + [(LT + .503 * math.sin(a), .503 * math.cos(a)) for a in np.radians((15, 30, 45, 60, 75))] + [(LT + .503, 0)], 32, POLI, seuil=40)
    return p + e.T(np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]))


def vis_tube():
    """vis a fente de la biellette, affleurante, et son ecrou ; quatre petites vis de la racine, a 90 deg (deux visibles sur N2PD, une sur N330KT) ; vis de l'embout."""
    p = tete(.47, .13, "fente", "acier_usine", 24, .05, bombe=.25).T(tra(XS, 0, .378) @ rot("Z", 50)) + tige(-.39, .39, .115, 12, "acier_nu").T(tra(XS, 0, 0)) + tete(.42, .12, "six", VIS, 18).T(tra(XS, 0, -.385) @ rot("X", 180))
    v = tete(.20, .035, "six", VIS, 12)
    for a in (0, 90, 180, 270): p = p + v.T(tra(.53, 0, 0) @ rot("X", -a) @ tra(0, 0, RT - .020))
    return p + tete(.13, .02, "six", VIS, 10).T(tra(LT - .34, 0, 0) @ rot("X", 25) @ tra(0, 0, RT - .010))


def col_rampe():
    """Bras noir en col de cygne : une barre ronde du diametre du tube, cintree, a deux meplats qui naissent pres du tube ; elle finit en oeil arrondi perce autour du pivot [M] N2PD, N330KT."""
    A, d = K.R_RAC, -TT; o = np.array([math.cos(math.radians(13)), math.sin(math.radians(13))]); Pm = K.R_P + .035 * np.array([-o[1], o[0]]); c0 = Pm + .60 * o      # l'oeil est un peu plus epais au-dessus du pivot
    C = np.vstack([[A - .30 * d, A + .0 * d, A + .30 * d], [(24.95, 9.150), (24.50, 9.320), (24.10, 9.395), (23.70, 9.405)], [c0]]); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    u = np.r_[t[0], t[1] - .012, t[1] + .10, t[1] + np.array([.25, .42, .60, .80, 1.02, 1.26, 1.50]), np.linspace(t[1] + 1.50, t[-1], 5)[1:]]; f = _spline(t, C, u); e = np.gradient(f, axis=0); e[0] = e[1] = e[2] = d; e[-1] = -o; e /= np.linalg.norm(e, axis=1)[:, None]
    n = 7; S = []; w = lambda q: min(max((q - t[1] - .12) / 1.20, 0), 1)
    for c, x, l in zip(f, e, u):
        r = .455 if l < t[1] - .1 else .474 if l < t[1] else .486 + .029 * w(l); h = (1 - w(l)) ** 1.8; zr, za = .160 + (.985 * r - .160) * h, .400 + (.985 * r - .400) * h; a, b = math.asin(zr / r), math.asin(za / r); T_ = np.linspace(a, -b, n + 1); S.append((c, x, [(r * math.cos(q), r * math.sin(q)) for q in T_]))
    N = lambda x: np.array([-x[1], x[0]]); p = loft([[(*(c + N(x) * y), z) for y, z in q] + [(*(c - N(x) * y), z) for y, z in q[::-1]] for c, x, q in S], NOIR); c, x, q = S[-1]
    g = [any(abs((np.asarray(p.v[i])[:2] - c) @ x) > 1e-6 for i in k) for k in p.f]; p.f, p.uv, p.m = ([v for v, k in zip(w_, g) if k] for w_ in (p.f, p.uv, p.m))      # le dernier bout reste ouvert : l'oeil s'y soude
    a0 = math.degrees(math.atan2(o[1], o[0])); G = [(z, [tuple(c + N(o) * -y)][::-1] + arc(Pm, y, a0 + 270, a0 + 90, 14) + [tuple(c + N(o) * y)]) for y, z in q]
    for (z0, P0), (z1, Q0) in zip(G[:-1], G[1:]): p = p + _mur(P0, Q0, z0, z1, NOIR, 60 + 8 * z1, ferme=False)
    trou = rond(*K.R_P, .328, 24); return p + _tri([direct(G[0][1]), trou], G[0][0], True, NOIR, 80) + _tri([direct(G[-1][1]), trou], G[-1][0], False, NOIR, 90) + _mur(trou[::-1], trou[::-1], G[-1][0], G[0][0], NOIR, 100)


def _spline(t, C, u):
    """spline cubique de Catmull-Rom non uniforme."""
    m = np.gradient(C, t, axis=0); i = np.clip(np.searchsorted(t, u, side="right") - 1, 0, len(t) - 2); h = (t[i + 1] - t[i])[:, None]; s = (u - t[i])[:, None] / h
    return C[i] * (1 + 2 * s) * (1 - s) ** 2 + m[i] * h * s * (1 - s) ** 2 + C[i + 1] * s * s * (3 - 2 * s) + m[i + 1] * h * s * s * (s - 1)


def bagues_rampe():
    """bague de bronze creuse du pivot, dans l'oeil du col."""
    return tube(-.412, .184, .225, .328, 26, LAITON, .02).T(tra(*K.R_P, 0))


def biellette():
    """biellette noire : deux poches peu profondes a bouts ronds qui se font face, petit decrochement du bord bas, renflement du bord haut pres du genou [M] N330KT, N2PD. X va de la vis du tube au genou, Y vers le bas."""
    L_ = K.L_BIEL; z0, z1 = ZB["biellette"]; C = arc((0, 0), .30, 270, 90, 8) + [(.32, .355), (1.46, .355), (1.60, .27), (L_ - .20, .275)] + arc((L_, -.09), .425, 60, -88, 9) + [(4.55, -.522), (4.30, -.510), (4.05, -.478), (3.80, -.428), (3.55, -.372), (3.30, -.330), (3.02, -.31)]
    po = lambda a, b: arc((a, .01), .205, 90, 270, 6) + arc((b, .01), .205, -90, 90, 6)
    p = dalle(C, z0, z1, .018, .018, [(po(.62, 1.21), z1 - .035, 0, None), (po(1.72, 3.98), z1 - .035, 0, None)], NOIR)
    p = p + tete(.24, .012, "rien", "acier_usine", 14, bombe=.6).T(tra(1.41, .01, z0) @ rot("X", 180))      # bouton clair de la face avant, vu sur N960DH ; presque affleurant, puisqu'il entre dans la rainure du tube
    return p + tige(z0 - .006, z1 + .006, .20, 16, "acier_nu", .01).T(tra(L_, 0, 0))


def barre_rampe():
    """Chape noire : joue arriere d'un seul tenant, large du genou au decrochement puis etroite jusqu'au bout carre ; joue avant courte ; ame qui les reunit, ouverte du cote ou la biellette se couche [M] N2PD, N330KT. X va du genou au pivot de la potence, Y vers le bas."""
    L_, k2 = K.L_BAR, float(np.linalg.norm(K.R_K2 - K.R_K)); bout = arc((0, -.01), .385, 90, 240, 9); haut = [(.10, -.50), (.30, -.545), (2.13, -.505), (2.18, -.345)]
    p = dalle(bout[::-1] + [(2.2, .385), (L_ - .55, .385), (L_ + .10, .375), (L_ + .485, .350), (L_ + .50, -.310), (L_ - .13, -.287), (L_ - .46, -.245), (L_ - .66, -.330)] + haut[::-1], *ZB["arriere"], .018, .012, [([(k2 + .34, .035), (L_ - .72, .035), (L_ - .72, .062), (k2 + .34, .062)], ZB["arriere"][1] - .018, 0, None)], NOIR)
    p = p + dalle(bout[::-1] + [(k2, .375)] + arc((k2, 0), .355, 80, -76, 8) + haut[::-1], *ZB["avant"], .012, .018, [], NOIR)
    za, zb = ZB["avant"][1], ZB["arriere"][0]
    p = p + dalle([(k2 + .13, -.30), (k2 + .13, .10), (4.02, .10), (4.16, .355), (L_ - .60, .355), (L_ - .60, -.285)], za, zb, 0, .015, [], NOIR) + dalle(arc((L_, 0), .33, 135, -135, 14) + [(L_ - .62, -.24), (L_ - .62, .24)], -.300, zb, 0, .02, [], NOIR)      # ame, puis bossage du pivot
    return p + tige(za, zb, .125, 12, "acier_nu", 0).T(tra(k2, 0, 0))


def vis_barre():
    """deux tetes a fente, au ton chaud pale, leurs ecrous du cote du nez, bout acier du pivot."""
    k2 = float(np.linalg.norm(K.R_K2 - K.R_K)); v = tete(.44, .085, "fente", "nickel", 20, .045, bombe=.55); e = ecrou(.34, .13, VIS, .05); z1, z0 = ZB["arriere"][1], ZB["avant"][0]; p = v.T(tra(0, 0, z1) @ rot("Z", 35)) + v.T(tra(k2, 0, z1) @ rot("Z", 62))
    return p + e.T(tra(0, 0, z0) @ rot("X", 180)) + e.T(tra(k2, 0, z0) @ rot("X", 180) @ rot("Z", 20)) + dalle(rond(K.L_BAR, 0, .255, 26), z1 - .02, z1 + .020, .015, 0, [], "acier_nu")


def platine_rampe():
    """Sur le montant avant (FUSELAGE) : support du col, platine a cinq vis (une vis et un rivet sont sur la bande noire) et potence qui porte le pivot de la barre [P] N330KT, N2PD. Puis, dans le plan lace, les deux axes fixes et leurs brides de bronze."""
    h = lambda p, z: F.applique(K.R_T, np.r_[p, z])[:2]; I, P = h(K.R_I, -1.02), h(K.R_P, -.96); z = zf; noir = Piece(); vis = Piece()
    noir = noir + dalle([(23.83, 8.17), (24.02, 8.10), (24.60, 8.14), (24.72, 8.28), (24.72, 9.15), (23.50, 9.62)] + arc(P, .50, 78, 262, 10) + [(22.65, 8.61), (22.90, 8.49), (23.25, 8.39), (23.59, 8.30)], z(-196.06), z(-196.29), .04, 0, [], NOIR)      # support du col
    noir = noir + dalle([(24.60, -1.75), (24.54, .20), (24.47, 2.30), (23.87, 2.30), (23.78, 2.26), (23.74, 2.17), (23.72, -.98), (23.69, -1.07), (23.60, -1.14)] + arc(I, .47, 72, 252, 10) + [(22.58, -1.76), (23.41, -2.01), (23.46, -1.80)], z(-196.04), z(-196.20), .025, .025, [], NOIR)      # platine et sa potence, d'une seule tole
    rd = lambda x, y, za, d: tige(z(za), z(za) + .035, d / 2, 16, VIS, .01).T(tra(x, y, 0)); hx = lambda x, y, za, pl, h, fin, a: ecrou(pl, h, fin, .035).T(tra(x, y, z(za)) @ rot("Z", a))
    vis = vis + rd(24.21, 1.90, -196.19, .46) + hx(24.21, 1.90, -196.22, .34, .12, VIS, 12) + rd(24.22, -.11, -196.19, .46) + hx(24.22, -.11, -196.22, .34, .12, VIS, 25)      # platine : deux vis a rondelle
    vis = vis + hx(25.06, -.12, -196.03, .36, .13, VIS, 5) + tete(.21, .055, "six", VIS, 14, bombe=.5).T(tra(24.42, -1.41, z(-196.195))) + tete(.20, .015, "rien", "anodise_noir", 12).T(tra(25.04, -1.03, z(-196.03)))      # sur la bande : vis et rivet ; petite vis du bas
    vis = vis + hx(24.48, 8.46, -196.28, .32, .10, VIS, 8) + rd(23.72, 8.52, -196.28, .42) + hx(23.72, 8.52, -196.31, .32, .10, VIS, 20)      # support du col
    B = lambda p, q: q.T(tra(*p, 0)); axe = B(K.R_P, tige(-.90, -.66, .48, 28, LAITON, .02) + tige(-.67, -.420, .33, 20, LAITON, .01) + tube(-.43, -.10, .135, .215, 18, LAITON, .015) + tige(-.43, -.34, .14, 14, "fond_vis", 0))
    axe = axe + B(K.R_I, tige(-.475, -.345, .47, 28, LAITON, .02) + tige(-1.02, -.465, .30, 20, NOIR, .01) + tige(-.35, -.05, .20, 14, "acier_nu", .01)); return noir, vis, axe


def main_courante():
    MT = axe2(K.R_RAC, TT); MB = axe2(K.R_S, K.R_K - K.R_S); MA = axe2(K.R_K, K.R_I - K.R_K)
    met(tube_rampe(), "RAMPE_TUBE", R_, "Main courante : tube poli et son embout en boule", "[M] [P]", (6, 5, 0), MT); met(vis_tube(), "RAMPE_VIS", R_, "Vis du tube : articulation de la biellette, racine et embout", "[P]", (6, 5, -2), MT, niv=1, densite=1.2)
    met(col_rampe(), "RAMPE_COL", R_, "Col de cygne noir, qui tourne au sommet du montant avant", "[M] [P]", (2, 4, 0), PLAN); met(bagues_rampe(), "RAMPE_BAGUES", R_, "Bague de bronze du col", "[P]", (2, 4, -3), PLAN, densite=1.2)
    met(biellette(), "RAMPE_BIELLE", "RAMPE_BIELLE", "Biellette de la genouillère, articulée dans la rainure du tube", "[M] [P]", (3, -1, -3), MB); met(barre_rampe(), "RAMPE_BARRE", "RAMPE_BARRE", "Barre en chape de la genouillère, qui tient la main courante sortie", "[M] [P]", (0, -2, -5), MA)
    met(vis_barre(), "RAMPE_BARRE_VIS", "RAMPE_BARRE", "Axes de la genouillère", "[P]", (0, -2, -7), MA, densite=1.2)
    n, v, a = platine_rampe(); met(n, "RAMPE_PLATINE", "FUSELAGE", "Support du col, platine et potence noires, vissés sur le montant avant", "[P]", (-2, 0, 4), PLANF); met(v, "RAMPE_PLATINE_VIS", "FUSELAGE", "Vis du support et de la platine", "[P]", (-2, 0, 2), PLANF, niv=1, densite=1.3)
    met(a, "RAMPE_AXE", "FUSELAGE", "Axes fixes de la main courante et de la barre, avec leurs brides de bronze", "[P]", (-2, 2, 3), PLAN)


'''
s=s[:i]+new+s[j:]; assert "carre_rond" not in s[s.index("# ================================================================== 3."):], "carre_rond utilise ailleurs"
open(f,"w",encoding="utf8").write(s); print("ecrit",len(s),"lignes",s.count(chr(10)))
