# -*- coding: utf-8 -*-
"""disj.py : panneau de disjoncteurs du flanc droit : structure noire, toles rapportees, disjoncteurs, garde d'ESS BUS TIE, reglette et gravures.
Cotes relevees sur les photos 07a et 07b, cameras calees ensemble (travail/mesures/cam07ab.py) ; moitie avant de la bande : avion F-WWRJ (travail/mesures/tie.py)."""
from forme import *
from donnees import *
PL = R.PLANS["disj_plaque"]                              # n = 0 : dessus de la tole de la plaque
H_ = lambda x, y, a: np.array([x, y, a], float)
_f1, _f2 = np.array(PL.p(0, 114.5, 0)), H_(-23.46, -.64, 0); _d = _f2 - _f1; _d[2] = 0; _d /= np.linalg.norm(_d)
BN = R.Plan("disj_bande_pli", ((_f1[0] + _f2[0]) / 2, (_f1[1] + _f2[1]) / 2, -119.4), _d, (_d[1], -_d[0], 0.0))      # bande haute : 37,3 mm entre ses deux plis, v de -18,65 a 18,65
CB = 3.6                                                 # ligne des boutons de la bande (v)
TIE = (-76.5, 8.5)                                       # axe du levier d'ESS BUS TIE, lu sur F-HAHF et F-WWRJ, cameras calees sur la plaque et la bande (travail/mesures/haf4.py, wwg.py)
UD, UA = 105.0, -102.87                                  # bords arriere et avant de la structure (u)
UE = lambda v: max(UA, -90.2 - .1187 * v)                # bord avant de la structure le long de la plaque
XG = lambda v: -85.6 - .0906 * v if v > -73.5 else -78.94 - 2.06 * (-73.5 - v) / 33.5      # filet de gauche de la plaque
XB = lambda v: -100.0 - .06 * v                          # filet de gauche de la bande


def dehors(p):
    """Tourne vers l'exterieur les faces d'un volume ferme."""
    V = np.asarray(p.v, float); v = sum(np.dot(V[f[0]], np.cross(V[f[i]], V[f[i + 1]])) for f in p.f for i in range(1, len(f) - 1))
    if v < 0: p.f = [tuple(reversed(f)) for f in p.f]; p.uv = [list(reversed(u)) for u in p.uv]
    return p


# ------------------------------------------------------------------ structure et toles
def _plis():
    """Structure noire, 1 mm sous les toles : points (x, y) du bas, des deux plis et du haut, et plan de la tole nue."""
    a, b = PL.p(0, 0, -1.0), BN.p(0, 0, -1.0); A = np.array([[PL.v[0], -BN.v[0]], [PL.v[1], -BN.v[1]]]); t = np.linalg.solve(A, np.array([b[0] - a[0], b[1] - a[1]])); s1 = np.array(a) + PL.v * t[0]; s2 = np.array(BN.p(0, 18.65, -1.0)); s3 = np.array([-23.70, 1.05, 0]); d = s3 - s2; d[2] = 0; d /= np.linalg.norm(d)
    return s1, s2, s3, R.Plan("disj_nu", (s2[0], s2[1], -119.4), d, (d[1], -d[0], 0.0))


def structure():
    """Cadre noir luisant en trois pans, ouvert sous les toles, bords arrondis et retour de 6 mm vers le flanc."""
    s1, s2, s3, NU = _plis(); c, re = 1.1, 6.0; v1 = float(PL.uv(s1)[1]); vb0, vb1 = float(BN.uv(s1)[1]), 18.65; vn = float(NU.uv(s3)[1]); e = lambda P_, t: [tuple(q) for q in rentre(P_, t)]
    g = lambda haut, dv: adouci([(-83.5, -112.0), (UD, -112.0), (UD, haut), (UE(haut), haut), (UE(106.7), 106.7), (-81.5, -73.5)], [3.0, 3.0, 0, 0, 0, 0], 45)
    O = g(v1, 0); I = e(g(v1 + c, 0), c); I = [(x, v1) if y > v1 - .6 else (x, y) for x, y in I]; k = len(O); ih = [i for i in range(k) if O[i][1] > v1 - .01]      # indices des deux points du pli
    p = Piece(); T = tole_plaque(); V2, F = peau(subdivise(I, 60), [rentre(T, 1.2)], (500, 500), "noir_brillant"); p = p + en_piece(V2, F, lambda x, y: PL.p(x, y, -1.0), "noir_brillant")
    B_ = [(UA + c, vb0), (UD - c, vb0), (UD - c, vb1), (UA + c, vb1)]; V2, F = peau(B_, [rentre(tole_bande(), 1.0)], (500, 500)); W = en_piece(V2, F, lambda x, y: BN.p(x, y, -1.0), "noir_brillant"); W.uv = [[(a + 300, b) for a, b in f] for f in W.uv]; p = p + W
    N_ = [(UA + c, 0.0), (UD - c, 0.0)] + [(UD - c, vn - c), (UA + c, vn - c)]; V2, F = peau(N_, (), (500, 500)); W = en_piece(V2, F, lambda x, y: NU.p(x, y, 0.0), "noir_satin"); W.uv = [[(a + 600, b) for a, b in f] for f in W.uv]; p = p + W
    # tour : (point haut, bord, fond)
    mit = lambda a, b: (a + b) / (1 + a @ b); mm = 1 / 25.4; Q = []
    def pt(pl, i, o, n, N): f = [o[q] + (i[q] - o[q]) * .7 / c for q in (0, 1)]; Q.append((np.array(pl.p(*i, n)), np.array(pl.p(*o, n)) - N * c * mm, np.array(pl.p(*f, n)) - N * re * mm))      # fond rentre de 0,7 mm : il passe dans le retour horizontal du flanc
    dr = [i for i in range(k) if i <= ih[0]]; ga = [i for i in range(k) if i >= ih[1]]
    for i in dr[:-1]: pt(PL, I[i], O[i], -1.0, PL.n)
    pt(PL, I[ih[0]], O[ih[0]], -1.0, mit(PL.n, BN.n)); pt(BN, B_[2], (UD, vb1), -1.0, mit(BN.n, NU.n)); pt(NU, N_[2], (UD, vn), 0.0, NU.n); pt(NU, N_[3], (UA, vn), 0.0, NU.n); pt(BN, B_[3], (UA, vb1), -1.0, mit(BN.n, NU.n)); pt(PL, I[ih[1]], O[ih[1]], -1.0, mit(PL.n, BN.n))
    for i in ga[1:]: pt(PL, I[i], O[i], -1.0, PL.n)
    # joue avant : derriere le retour du flanc, elle ferme le jour entre ce retour et la tole nue, qui est 9 mm plus loin (releve sur les nappes de `coque`)
    f2, f0, f1 = Q[len(dr) + 4][2], Q[len(dr) + 3][2], Q[len(dr) + 2][2]; AW = -115.27; W_ = [(f0[0], f0[1]), (f2[0], f2[1]), (-22.72, -1.5), (-22.76, -.4), (-22.54, 0.0), (-22.27, .5), (-22.0, 1.0), (-21.86, 1.3), (-22.02, 2.45), (f1[0], 2.45), (f1[0], f1[1])]
    V2, F = peau([(x * 25.4, y * 25.4) for x, y in W_], (), (500, 500)); g_ = lambda f: f if np.cross(np.r_[V2[f[1]], 0] - np.r_[V2[f[0]], 0], np.r_[V2[f[2]], 0] - np.r_[V2[f[0]], 0])[2] < 0 else tuple(reversed(f)); F = [g_(tuple(f)) for f in F]; W = en_piece(V2, F, lambda x, y: np.array((x / 25.4, y / 25.4, AW)), "noir_satin"); W.uv = [[(a + 1300, b) for a, b in f] for f in W.uv]; p = p + W
    for u_, a_, b_ in ((1500, f0, f1), (1600, f2, f0)): l = float(np.linalg.norm(b_ - a_)) * 25.4; p = p + Piece().ajoute([a_, b_, np.array((b_[0], b_[1], AW)), np.array((a_[0], a_[1], AW))], [(0, 1, 2, 3)], [[(u_, 0), (u_ + l, 0), (u_ + l, 2), (u_, 2)]], "noir_satin")
    m = len(Q); V_ = [q[j] for j in range(3) for q in Q]; F, U, M_ = [], [], []; s, bande_ = 0.0, 0; mi = np.mean([q[1] for q in Q], 0)
    for i in range(m):
        j = (i + 1) % m; l = float(np.linalg.norm(Q[j][1] - Q[i][1])) * 25.4
        if s + l > 235: s = 0.0; bande_ += 1
        for a, h0, h1 in ((0, 0.0, 1.55), (1, 1.55, 1.55 + re - c)):
            f = (a * m + i, a * m + j, (a + 1) * m + j, (a + 1) * m + i); u = [(900 + s, h0 + 20 * bande_), (900 + s + l, h0 + 20 * bande_), (900 + s + l, h1 + 20 * bande_), (900 + s, h1 + 20 * bande_)]; A, B, C = V_[f[0]], V_[f[1]], V_[f[2]]
            if np.cross(B - A, C - A) @ ((A + B) / 2 - mi) < 0: f = f[::-1]; u = u[::-1]
            F.append(f); U.append(u); M_.append("noir_brillant")
        s += l
    o = objet(p.ajoute(V_, F, U, M_), "DIS_COFFRET", None, BA); soude(o, .01); quadrangles(o, 1.2); ponderees(o); nu0 = R.Plan("nu0", (-23.56, .33, -119.35), (-.20, 1.94, 0), (1.94, .20, 0)); f = P.vis_bombee(7.0, 2.0, 3.0, 1.5, "noir_satin")
    for i, u in enumerate((92.0, -92.0)): q = NU.uv(nu0.p(u, -1.2, 0)); f.pose("DIS_VIS_%02d" % (i + 1), NU.M(q[0], q[1]))


def tole_plaque():
    """Contour de la tole de la plaque (u, v)."""
    g = lambda v: XG(v) - 1.25; return adouci([(g(-107.3), -107.3), (101.5, -107.3), (101.5, 110.2), (g(110.2), 110.2), (g(-73.5), -73.5)], [1.5, 2.0, 4.5, 4.5, 0], 45)      # coins du bas presque vifs : les filets y vont jusqu'au coin


def tole_bande(): return [(XB(-16.75) - .75, -16.75), (102.3, -16.75), (102.3, 17.2), (XB(17.2) - .75, 17.2)]


def coffret():
    structure()
    for nom, pl, c in (("DIS_PLAQUE", PL, tole_plaque()), ("DIS_BANDE", BN, tole_bande())):
        o = objet(tole(c, (), 1.0, .22, 0, "planche", z=0.0), nom, pl.M(), BA); quadrangles(o); ponderees(o); objet(tole(c, (), 1.0, .28, 0, "planche", z=0.0, haut=True), nom + "__H", pl.M(), HA)


# ------------------------------------------------------------------ disjoncteurs
ZT, ZC = 10.6, 7.4                                       # dessus de la tete enfoncee, dessus du col


def _ecrou(haut_, plat=13.8, z1=2.8):
    """Ecrou six pans, sommets a gauche et a droite."""
    rs = plat / math.sqrt(3); fin = "noir_brillant"
    if haut_:
        t = 2 * np.pi * np.arange(120) / 120; r = np.minimum(plat / 2 / np.cos(np.mod(t, math.pi / 3) - math.pi / 6), rs - .16); z = z1 - np.maximum(0, r - 6.45) * .58; q = lambda k, h: np.c_[np.broadcast_to(k, r.shape) * np.cos(t), np.broadcast_to(k, r.shape) * np.sin(t), np.broadcast_to(h, r.shape)]
        return empile([q(r, -.1), q(r, z - .16), q(r - .05, z - .05), q(r - .17, z + .05), q(np.minimum(r - .2, 6.5), np.minimum(z + .08, z1 - .03)), q(6.3, z1), q(4.6, z1)], fin, haut=False)
    c = lambda q, h: [(q * math.cos(math.radians(60 * i)), q * math.sin(math.radians(60 * i)), h) for i in range(6)]; V = c(rs, 0.0) + c(rs, z1 - .52) + c(rs - .92, z1) + c(5.25, z1); F, U = [], []
    for i in range(6):
        j = (i + 1) % 6; F.append((i, j, 6 + j, 6 + i)); U.append([(i * rs, 20), ((i + 1) * rs, 20), ((i + 1) * rs, 20 + z1 - .52), (i * rs, 20 + z1 - .52)])
        for a, b in ((6, 12), (12, 18)): f = (a + i, a + j, b + j, b + i); F.append(f); U.append([(V[q][0] * (1.03 if q < 12 else 1), V[q][1] * (1.03 if q < 12 else 1)) for q in f])
    return Piece().ajoute(V, F, U, [fin] * len(F))


def _anneau(prof, a0, a1, n, fin):
    """Section fermee (r, z) balayee de a0 a a1 degres, bouts fermes."""
    C = [[(r * math.cos(t), r * math.sin(t), z) for r, z in prof] for t in np.radians(np.linspace(a0, a1, n + 1))]; return dehors(empile(C, fin, haut=True, bas=True))


def tete(col=None):
    """Un disjoncteur : ecrou, col referme sur la tige, tete (ou collerette et tete au fond). Enfonce, aucun jour ; tire de 6 mm, la bande claire de la tige apparait."""
    from plafonnier import tour2, lisse
    nb, td, cl = "noir_brillant", "tete_disj", "blanc_collerette"; fb = _ecrou(False) + P.tour([(5.5, 2.6), (5.5, 6.85), (4.95, ZC), (3.93, ZC - .05)], 14, nb, dessus=False); fb.uv = fb.uv[:18] + [[(a + 60, b) for a, b in f] for f in fb.uv[18:]]
    fh = _ecrou(True) + P.tour([(5.5, 2.5), (5.5, 6.75)] + [(5.5 - .65 * (1 - math.cos(t)), 6.75 + .65 * math.sin(t)) for t in np.linspace(.15, math.pi / 2, 9)] + [(4.3, ZC), (4.16, ZC - .14), (4.16, 6.2), (3.6, 6.2)], 96, nb, dessus=False)
    if col:
        rc, ri, z0, z1 = 8.1, 3.3, 8.2, 11.2; mb = P.tour([(3.9, 1.3), (3.9, z0 + .1)], 14, td, dessus=False); k = P.tour([(3.7, z0), (rc, z0), (rc, z1 - .55), (rc - .55, z1), (ri, z1), (ri, ZT)], 18, col, dessus=False); k.uv = [[(a + 40, b) for a, b in f] for f in k.uv]
        a = math.pi / 18 + 2 * math.pi * np.arange(18) / 18; D_ = np.c_[ri * np.cos(a), ri * np.sin(a), np.full(18, ZT)]; F = bouchon(18); mb = mb + k + Piece().ajoute(D_, F, [[(D_[i][0] - 10, D_[i][1]) for i in f] for f in F], td); s = lisse([(3.75, z0), (rc, z0), (rc, z1), (ri, z1), (ri, ZT - .3), (3.75, ZT - .3)], .55, 6)
        mh = P.tour([(3.9, 1.3), (3.9, 6.3)], 72, cl, dessus=False) + P.tour([(3.9, 6.3), (3.9, z0 + .2)], 72, td, dessus=False) + _anneau(s, 90 + 2.6, 450 - 2.6, 120, col) + P.tour([(ri + .3, ZT), (1.2, ZT)], 72, td) + _anneau([(3.8, z0 + .9), (rc - .25, z0 + .9), (rc - .25, z0 + 1.0), (3.8, z0 + 1.0)], 86, 94, 2, "noir_mat")
    else:
        mb = P.tour([(3.9, 1.3), (3.9, ZT - .5), (3.4, ZT)], 14, td); mh = P.tour([(3.9, 1.3), (3.9, 6.3)], 72, cl, dessus=False) + P.tour([(3.9, 6.3)] + [(3.9 - .55 * (1 - math.cos(t)), ZT - .55 + .55 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 8)] + [(2.0, ZT), (.8, ZT)], 72, td)
    return P.Famille(("disjoncteur_zone", col), {"FIXE": fb, "MOBILE": mb}, {"FIXE": fh, "MOBILE": mh}, None, {"MOBILE": ("translation", (0, 0, 1), (0, 0, 0), {"ENFONCE": 0, "TIRE": 6.0}, False)})


def tetes():
    F = {}; n = 0
    for k, rg, u, v, nom, amp, col in disjoncteurs():
        if not amp: continue                             # place nue, ou bouchee : un simple cercle grave sur la tole
        if col not in F: F[col] = tete(col)
        F[col].pose("DIS_%03d" % k, PL.M(u, v)); n += 1
    for k, u, nom, amp, col in BANDE:
        if col not in F: F[col] = tete(col)
        F[col].pose("DIS_%03d" % k, BN.M(u, CB)); n += 1
    return n


def ess_bus_tie():
    """Inverseur couche (NORM a gauche, EMER a droite) sous la meme garde rouge qu'ENGINE MODE, charniere du cote NORM."""
    import superieur as S
    M = BN.M(*TIE, 0.0, 90.0); q = OFF_; P.inverseur_levier(18.0, "bout_blanc").pose("DIS_001", M @ tra(0, 0, 1.0), positions={"NORM": q, "EMER": -q}); S.garde("DIS_002", M, 90, True)


def tout():
    coffret(); print(tetes(), "tetes"); ess_bus_tie(); reglette()


# ------------------------------------------------------------------ gravures
ROSE, VERT_F, VERT_C, ROUGE, CLAIR = (214, 176, 180), (52, 104, 58), (72, 132, 78), (196, 40, 44), (206, 205, 206)


def seg(g, pl, a, b, couches, n=.05):
    """Filet droit de a a b (mm) en une seule decalcomanie. couches : [(epaisseur, couleur)] du dessous au dessus."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; l = float(np.linalg.norm(d)) / 2; m = (a + b) / 2; g.dessin(pl, m[0], m[1], [dict(poly=[(-l - e / 2, -e / 2), (l + e / 2, -e / 2), (l + e / 2, e / 2), (-l - e / 2, e / 2)], couleur=c) for e, c in couches], tourne=math.degrees(math.atan2(d[1], d[0])), n=n, nuit=False)


def gravures(g):
    N, il, k = 3.3, 3.69, dict(nuit=False)                # capitales 3,3 mm, lignes au pas de 3,69 mm
    for n, rg, u, v, nom, amp, col in disjoncteurs():
        if nom is None: continue
        L = nom.split("\n"); w = max(G.largeur(t, N) for t in L); g.texte(PL, u + (1.0 if u < -70 and rg in (3, 4, 5) else 0), v + (9.5 if rg == 8 else 10.75) + (len(L) - 1) * il / 2, nom, N, etroit=round(min(1.0, 17.0 / w), 3), interligne=il / N, **k)
        if amp: g.texte(PL, u, v, amp, 3.0 if len(amp) < 2 else 2.6, noeud="DIS_%03d" % n, n=ZT + .06, style="gras", **k)
        elif amp == "": g.arc(PL, u, v, 5.6, 0, 360, .4, couleur="gris", **k)
    for t, a, b in COMMUNS: ua, ub = [d[2] for d in disjoncteurs() if d[0] in (a, b)]; g.texte(PL, (ua + ub) / 2, V_RANG[0] + 10.75 + il, t, N, etroit=.97, **k)
    b = lambda pl, u, v, l, h, c, t, ht=2.6, cc="blanc", **q: g.dessin(pl, u, v, [dict(poly=[(-l / 2, -h / 2), (l / 2, -h / 2), (l / 2, h / 2), (-l / 2, h / 2)], couleur=c), dict(texte=t, x=0, y=0, h=ht, style="gras", couleur=cc)], nuit=False, **q)
    # bande haute : noms sous les boutons, chiffres couches ; bandeaux de barre en haut, cadres
    for n, u, nom, amp, col in BANDE: g.texte(BN, u, -9.6, nom, N, **k); g.texte(BN, u, CB, amp, 3.0 if len(amp) < 2 else 2.6, noeud="DIS_%03d" % n, n=ZT + .06, tourne=90, style="gras", **k)
    S1, S2, S4, D_, H0, H1 = -56.5, 42.8, 70.2, 101.5, -16.1, 16.4; vm, hb = 12.65, 6.5
    b(BN, (S1 + S2) / 2, vm, S2 - S1 - .7, hb, VERT_F, "BUS 1", 3.1); b(BN, (S2 + S4) / 2, vm, S4 - S2 - .7, hb, VERT_C, "BUS 2", 3.1); b(BN, (S4 + D_) / 2, vm, D_ - S4 - .7, hb, "blanc", "BUS 4", 3.1, "noir")
    BL, VE = [(.6, "blanc")], [(.55, (92, 150, 98))]
    for a, z in (((XB(H0), H0), (D_, H0)), ((D_, H0), (D_, H1)), ((D_, H1), (XB(H1), H1)), ((XB(H1), H1), (XB(H0), H0)), ((S4, H1), (S4, H0 + 1.7)), ((S4, H0 + 1.7), (D_ - 1.7, H0 + 1.7)), ((D_ - 1.7, H0 + 1.7), (D_ - 1.7, vm - hb / 2))): seg(g, BN, a, z, BL)
    for a, z in (((S1, H0 + .6), (S1, H1 - .6)), ((S2, H0 + 1.3), (S2, vm - hb / 2)), ((S1 + .6, H0 + .75), (S4 - .6, H0 + .75))): seg(g, BN, a, z, VE)
    g.texte(BN, -79.0, -9.8, "ESS BUS TIE", 3.2, etroit=round(min(1.05, 24.1 / G.largeur("ESS BUS TIE", 3.2)), 3), **k); g.texte(BN, -94.6, -8.7, "NORM", 1.95, etroit=.95, **k); b(BN, -61.9, -8.7, 8.4, 4.3, "rouge", "EMER", 2.4)
    for u, v in ((-89.1, -5.0), (-68.0, -5.0), (-66.7, 14.7)): g.dessin(BN, u, v, [dict(poly=[(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 17)[:-1]], couleur="blanc")], nuit=False)
    # bandes de barre le long du filet de gauche
    for t, v1, v0, c in BARRES:
        a, z = np.array([XG(v0), v0]), np.array([XG(v1), v1]); d = (z - a) / np.linalg.norm(z - a); m = (a + z) / 2 + np.array([d[1], -d[0]]) * 3.55; l = v1 - v0 - .3; b(PL, m[0], m[1], l, 5.3, {"clair": CLAIR, "vert_fonce": VERT_F, "vert_clair": VERT_C, "rouge": ROUGE}[c], t, 3.4 if c == "clair" else 3.6, "rouge" if c == "clair" else "blanc", tourne=math.degrees(math.atan2(d[1], d[0])) - 180)
    # filets : blanc borde de rouge autour des barres essentielles, blanc ailleurs, vert entre barres, rouge autour de BATT BUS
    ESS, BO, BL, VE, RO, RB_ = [(1.5, (150, 34, 40)), (.95, ROSE)], [(1.1, "blanc")], [(.8, "blanc")], [(.6, (92, 150, 98))], [(1.5, ROUGE)], [(1.5, ROUGE), (.95, ROSE)]; ht, r1, r2, r3, r4, r6, r7, ba = FILETS; d, m1, e = 100.2, 42.65, 24.0; xi = lambda v: XG(v) + 6.6
    for a, z in (((XG(r2), r2), (XG(ht), ht)), ((XG(ht), ht), (d, ht)), ((d, ht), (d, r3)), ((XG(r2), r2), (m1, r2)), ((m1, r2), (m1, r3)), ((m1, r3), (d, r3))): seg(g, PL, a, z, ESS)
    for a, z in (((XG(r2 - 1.6), r2 - 1.6), (XG(r7), r7)), ((e, ba), (d, ba)), ((d, ba), (d, r3 - 1.6))): seg(g, PL, a, z, BO)
    seg(g, PL, (xi(r1), r1), (d - 1.2, r1), BL); seg(g, PL, (xi(r4), r4), (d - .9, r4), VE); seg(g, PL, (xi(r6), r6), (d - .9, r6), VE)
    for a, z in (((XG(r7), r7), (e, r7)), ((e, r7), (e, ba)), ((e, ba), (XG(ba), ba)), ((XG(ba), ba), (XG(r7), r7))): seg(g, PL, a, z, RO if a[1] == z[1] == r7 else RB_)
def reglette():
    """DRO_010 : barre lumineuse des disjoncteurs, sous le bord bas droit de la planche ; sa face de verre regarde vers le bas et l'arriere."""
    M = R.PLANS["bas"].M(501.5, -75.5, 0); A = np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]); pr = [(-4.2, -9.0), (4.2, -9.0), (4.2, 6.0), (.6, 6.0), (-4.2, 1.2)]
    if aire(np.array(pr)) < 0: pr = pr[::-1]
    for ou in (BA, HA):
        h = ou == HA; s = "__H" if h else ""; c = bloc(pr, [(0, -31.0), (0, 31.0)], "noir_satin", bas=True).T(A); o = objet(c, "DRO_010" + s, M, ou); biseaute(o, .9 if h else .7, 4 if h else 1, 30);
        # verre : bande de 58 x 5,6 sur le pan incline, a 0,25 mm devant
        e = np.array([0, 4.8, 4.8]) / math.hypot(4.8, 4.8); nn = np.array([0, -1, 1]) / math.sqrt(2); C = np.array([0, -1.8, 3.6]); T = np.eye(4); T[:3, 0], T[:3, 1], T[:3, 2], T[:3, 3] = (1, 0, 0), e, nn, C; v = P.coussin(57.0, 4.6, 1.2, [(0, -.3), (0, .15), (.3, .4)] if not h else [(0, -.3), (0, .1), (.1, .28), (.35, .4)], 2 if not h else 8, "verre_plafonnier").T(T); w = objet(v, "DRO_010_VITRE" + s, M, ou)
        if ou == BA:
            deplie(o, 50); ponderees(o)
            ponderees(w); l = P._disque_uv(P.coussin(56.2, 3.8, .8, [(0, .46)], 2, "CKP_VOYANTS")); l = objet(l.T(T), "DRO_010_LUM", M, BA); ponderees(l); l["cellule"] = "BLANC"; P.VOYANTS.append(dict(noeud="DRO_010_LUM", couleur="BLANC", cellule="BLANC"))
        else: o.data.set_sharp_from_angle(angle=math.radians(40))
