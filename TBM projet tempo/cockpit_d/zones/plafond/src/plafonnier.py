# -*- coding: utf-8 -*-
"""plafonnier.py : ce qui est encastre dans la garniture du plafond. Repere local de chaque piece (voute.M_plafond), en mm : X vers la droite de l'avion, Y vers l'arriere, Z vers la cabine."""
from forme import *
from donnees import *
import voute as V
CREME = "ciel_poste"      # ciel.py : meme teinte, meme grain et meme echelle que le plafond de la cabine
RET = 1.0      # mm : les parois des creux sont en retrait du trou perce par `coque`, dont le bord et le retour de 3 mm restent caches derriere elles


def pose(nom): p = V.PLACES[nom]; return V.M_plafond(p["x"], p["a"])


def delta(M, XY):
    """Hauteur locale (mm) de la garniture bombee au droit des points (x, y) : les bords suivent la courbe du plafond."""
    X = np.atleast_2d(np.asarray(XY, float)); t = np.zeros(len(X))
    for _ in range(4): p = (M @ np.c_[X, t, np.ones(len(X))].T).T; t = t + (p[:, 1] - V.y_plafond(p[:, 0], p[:, 2])) * 25.4 / -(M[1, 2] * 25.4)
    return t


def normales(C):
    """Normales sortantes a l'onglet d'un contour antihoraire."""
    d = np.roll(C, -1, 0) - C; d = d / np.linalg.norm(d, axis=1)[:, None]; n = np.stack([d[:, 1], -d[:, 0]], 1); m = n + np.roll(n, 1, 0); m = m / np.linalg.norm(m, axis=1)[:, None]; return m / np.maximum((m * n).sum(1), .4)[:, None]


def cote(l, h, r, k, ys=(), f=None, kf=9):
    """Moitie droite d'un contour symetrique, de l'avant (-Y) vers l'arriere (+Y) : [(x, y)]. r : coins ; f : arrondi elliptique de l'avant (projecteurs) ; ys : points de plus sur le cote droit."""
    a, b = l / 2, h / 2; q = []
    if f: q += [(a * math.sin(t), -(b - f) - f * math.cos(t)) for t in np.linspace(math.radians(6), math.pi / 2, kf)]
    else: q += [(a - r + r * math.sin(t), -b + r - r * math.cos(t)) for t in np.linspace(0, math.pi / 2, k + 1)]
    y0, y1 = q[-1][1], b - r; q += [(a, y) for y in sorted(ys) if y0 + .4 < y < y1 - .4]; return q + [(a - r + r * math.cos(t), b - r + r * math.sin(t)) for t in np.linspace(0, math.pi / 2, k + 1)]


def creuse(D_, zf, rim, rho, k, M, fin=CREME, coupe=None, bas=None, ouvert=None, fond=True):
    """Creux moule : bord arrondi (rim : [(agrandi, z)] de dehors vers dedans), parois, conge rho, fond regle z = zf(y). D_ : moitie droite du contour.
    coupe : profondeur ou la paroi change de finition (bas). ouvert : (y0, y1) sans fond."""
    n = len(D_); C = np.array(list(D_) + [(-w, y) for w, y in reversed(D_)], float); N = normales(C); R_, F = [], []; zv = np.vectorize(zf)
    for d, z in rim: Q = C + N * d; R_.append(np.c_[Q, z + delta(M, Q)]); F.append(fin)
    Z = zv(C[:, 1]).astype(float); r = np.minimum(rho, .8 * np.abs(Z))
    if coupe: R_.append(np.c_[C, np.maximum(coupe, Z + r)]); F.append(fin)
    for t in np.linspace(0, math.pi / 2, k + 1): Q = C - N * (r * (1 - math.cos(t)))[:, None]; R_.append(np.c_[Q, zv(Q[:, 1]) + r * (1 - math.sin(t))]); F.append(bas or fin)
    p = empile(R_, fins=F[1:], haut=False)
    if fond:
        W = R_[-1]; m = 2 * n; G_ = [(m - 1 - i, i, i + 1, m - 2 - i) for i in range(n - 1) if not (ouvert and ouvert[0] - .01 < (W[i][1] + W[i + 1][1]) / 2 < ouvert[1] + .01)]; p = p + Piece().ajoute(W, G_, [[(0.0, 0.0)] * 4 for _ in G_], bas or fin)
    return p


RIM = lambda e, z: ([(e, -.5), (e - .1, z * .45), (e * .62, z), (e * .18, z * .85), (0, -.15)], [(e, -.6)] + [(e / 2 + e / 2 * math.cos(t), z * math.sin(t) ** .8) for t in np.linspace(.12, math.pi - .12, 13)] + [(-.02, -.2)])      # bord arrondi : bas, haut


def deux(nom, M, bas, haut, biseau=0.0, coupe=48.0, bh=None, angle=35.0):
    """Une piece deja modelee en bas et en haut."""
    o = objet(bas, nom, M, BA); soude(o, .003); finit(o, biseau, 1, 40, True, coupe); h = objet(haut, nom + "__H", M, HA)
    if bh: biseaute(h, bh, 3, 40)
    h.data.set_sharp_from_angle(angle=math.radians(angle)); return o


def lisse(prof, d=.45, k=4):
    """Arrondit les angles d'un profil (r, z) : forme haute."""
    P_ = [np.array(q, float) for q in prof]; out = [tuple(P_[0])]
    for a, b, c in zip(P_, P_[1:], P_[2:]):
        u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); e = min(d, .45 * lu, .45 * lv); s, t = b + u / lu * e, b + v / lv * e; out += [tuple((1 - w) ** 2 * s + 2 * w * (1 - w) * b + w * w * t) for w in np.linspace(0, 1, k + 1)]
    return out + [tuple(P_[-1])]


def tour2(prof, fins, n, haut, **k):
    """Revolution : profil (r, z) et une finition par troncon ; en haut, angles arrondis."""
    if not haut: return P.tour(prof, n, fins=fins, **k)
    Q = lisse(prof); f = []; P_ = [np.array(q, float) for q in prof]
    for a, b in zip(Q, Q[1:]):
        m = (np.array(a) + np.array(b)) / 2; e = []
        for u, v in zip(P_, P_[1:]): w = v - u; t = np.clip(((m - u) @ w) / max(w @ w, 1e-9), 0, 1); e.append(np.linalg.norm(u + w * t - m))
        f.append(fins[int(np.argmin(e))])
    return P.tour(Q, 128, fins=f, **k)


# ------------------------------------------------------------------ bouches d'air et plafonniers
def bouches():
    fx = [(45, -1.0), (45, .5), (44.2, 1.7), (42.3, 2.6), (40.2, 2.8), (38.6, 2.2), (38.4, .6), (36.9, .6), (36.8, 2.0), (36.2, 2.4), (31.8, 2.4), (30.9, 1.7), (29.4, -2.4), (26.6, -6.6), (23.2, -9.8), (19.5, -11.6), (19.5, -34.0), (7.0, -34.0)]; ff = ["alu_satine"] * 6 + ["noir_mat"] + ["alu_peint_gris"] * 4 + ["alu_gris"] * 4 + ["noir_mat"] * 2
    R_, zc = 19.0, -12.0; sph = [(R_ * math.sin(t), zc + R_ * math.cos(t)) for t in np.radians([112, 95, 78, 61, 46])]; col = [(12.0, 3.1), (12.0, 4.4), (12.7, 4.7), (12.7, 5.7), (12.0, 6.0), (12.0, 7.6), (12.7, 7.9), (12.7, 8.9), (12.0, 9.2), (12.2, 10.6), (14.0, 12.4), (13.9, 13.1), (12.9, 13.2), (11.3, 11.2), (11.2, 4.0), (11.0, -8.0)]; fb = ["chrome_noir"] * (len(sph) + len(col) - 4) + ["chrome_noir", "noir_mat", "noir_mat"]
    # formes basses : memes profils sans les nervures du col ni les doubles conges (la carte de relief les rend)
    fb_ = [(45, -1.0), (45, .6), (43.5, 2.3), (40.2, 2.8), (38.5, 2.2), (38.4, .6), (36.9, .6), (36.7, 2.3), (31.6, 2.35), (29.5, -2.2), (25.6, -7.8), (19.5, -11.6), (19.5, -34.0), (7.0, -34.0)]; f1 = ["alu_satine"] * 5 + ["noir_mat"] + ["alu_peint_gris"] * 2 + ["alu_gris"] * 3 + ["noir_mat"] * 2
    cb = sph + [(12.35, 3.1), (12.35, 9.2), (12.3, 10.6), (14.0, 12.4), (13.9, 13.1), (12.9, 13.2), (11.3, 11.2), (11.0, -8.0)]; g1 = ["chrome_noir"] * (len(cb) - 4) + ["chrome_noir", "noir_mat", "noir_mat"]
    H = {False: (tour2(fb_, f1, 40, False), tour2(cb, g1, 26, False, dessus=True)), True: (tour2(fx, ff, 128, True), tour2(sph + col, fb[:len(sph) + len(col) - 1], 28, True, dessus=True))}
    for i, (code, nom, pen) in enumerate((("SUP_030_01", "SUP_030_G", 12), ("SUP_030_02", "SUP_030_D", -12))):
        M = pose(nom); Mb = M @ tra(0, 0, zc) @ rot("Y", -pen) @ rot("X", -14.0) @ tra(0, 0, -zc)      # sortie tournee vers la place, un peu vers l'arriere
        if i == 0:
            a = deux(code + "_FIXE", M, H[False][0], H[True][0]); b = objet(H[False][1].T(tra(0, 0, -zc)), code, Mb @ tra(0, 0, zc), BA); finit(b, 0, 1, 40, True, 48); objet(H[True][1].T(tra(0, 0, -zc)), code + "__H", Mb @ tra(0, 0, zc), HA).data.set_sharp_from_angle(angle=math.radians(40))
        else:
            instance(a, code + "_FIXE", M, BA); instance(bpy.data.objects["SUP_030_01_FIXE__H"], code + "_FIXE__H", M, HA)["copie"] = 1; instance(b, code, Mb @ tra(0, 0, zc), BA); instance(bpy.data.objects["SUP_030_01__H"], code + "__H", Mb @ tra(0, 0, zc), HA)["copie"] = 1
        o_, X, Y, Z = V.cadre_plafond(V.PLACES[nom]["x"], V.PLACES[nom]["a"]); P.note_mouvement(code, "rotation", X, (M @ np.array([0, 0, zc, 1]))[:3], {"AVANT": -12, "REPOS": 0, "ARRIERE": 12})


def plafonniers():
    fx = [(45, -1.0), (45, .5), (44.3, 1.7), (42.9, 2.4), (41.6, 2.2), (41.4, .95), (40.0, .95), (39.8, 1.5), (39.1, 1.9), (34.4, 1.0), (33.6, .5), (33.2, .5)]; ff = ["chrome"] * 5 + ["noir_mat"] + ["alu_peint_gris"] * 5; b = lambda r, x=0.0: .5 + x + 2.0 * (1 - (r / 33.2) ** 2); ve = [33.2, 22.0, 9.0]; M0 = None
    fl = [(45, -1.0), (45, .6), (43.6, 2.25), (41.6, 2.2), (41.4, .95), (40.0, .95), (39.6, 1.75), (34.4, 1.0), (33.2, .5)]; f1 = ["chrome"] * 4 + ["noir_mat"] + ["alu_peint_gris"] * 3; bas = P.tour(fl, 40, fins=f1, dessus=False) + P.tour([(r, b(r)) for r in ve], 40, "verre_plafonnier"); haut = tour2(fx, ff, 128, True, dessus=False) + P.champ(33.2, lambda x, y: b(np.hypot(x, y)), 128, 16, "verre_plafonnier"); lum = P._disque_uv(P.tour([(r - .15, b(r, .06)) for r in ve], 40, "CKP_VOYANTS"))
    for i, code in enumerate(("SUP_028", "SUP_029")):
        M = pose(code)
        if i == 0: a = deux(code + "_FIXE", M, bas, haut); l = objet(lum, code + "_LUM", M, BA); ponderees(l)
        else: instance(a, code + "_FIXE", M, BA); instance(bpy.data.objects["SUP_028_FIXE__H"], code + "_FIXE__H", M, HA)["copie"] = 1; l = instance(l, code + "_LUM", M, BA)
        l["cellule"] = "BLANC"; P.VOYANTS.append(dict(noeud=code + "_LUM", couleur="BLANC", cellule="BLANC"))


# ------------------------------------------------------------------ oxygene
PENTE = 21.0
OXY = {"SUP_035": dict(h=53.0, z0=-1.8, L=21.0, bas=[("OXYGEN", 0.0, -15.6, 3.1)], pos=("ON", "OFF")), "SUP_033": dict(h=52.0, z0=-14.2, L=10.6, bas=[("PASSENGER", 0.0, -12.6, 2.6), ("OXYGEN", 0.0, -16.3, 2.6)], pos=("DEPLOY", "STBY"))}


def M_plaque(code):
    """Pose de la petite plaque noire inclinee : origine en son centre, Y vers le fond du creux, Z vers le pilote."""
    q = OXY[code]; c = math.cos(math.radians(PENTE)); return pose(code) @ tra(0, -5.5, q["z0"] - 17.9 * math.tan(math.radians(PENTE))) @ rot("X", -PENTE)


def oxygene():
    tg = math.tan(math.radians(PENTE)); zv = 1.2; q0 = [(3.0 * math.sin(a), zv + 3.0 * math.cos(a)) for a in np.radians([100, 76, 53, 31])] + [(1.45, 4.5)]
    for code, q in OXY.items():
        M, Mp = pose(code), M_plaque(code); zp = lambda y: q["z0"] - .95 - (y + 23.4) * tg; yb = 13.6; zb = zp(yb); b = q["h"] / 2 - RET; ar = [(yb, zb), (17.0, zb + .4), (20.4, zb * .88), (23.6, zb * .64), (b - .9, zb * .32), (b, -.9)]; zf = lambda y: float(zp(y)) if y < yb else float(np.interp(y, [a for a, _ in ar], [z for _, z in ar])); ra = V.PLACES[code]["r"] + .5
        bas = creuse(cote(31.5 - 2 * RET, 2 * b, ra, 2, [yb, 17.0, 20.4]), zf, RIM(2.0 + RET, .7)[0], 2.4, 2, M); haut = creuse(cote(31.5 - 2 * RET, 2 * b, ra, 12, list(np.linspace(13, 21, 18))), zf, RIM(2.0 + RET, .7)[1], 2.6, 8, M); deux(code + "_FIXE", M, bas, haut, coupe=60)
        for ou, pa, ch in ((BA, 30, .25), (HA, 5, .3)):  # plaque, ecrou rond noir et rotule chromee
            t = tole(rect(21, 38.4, 1.6, pas=pa), [cercle(0, 2.5, 3.6, 12 if ou == BA else 48)], .9, ch, 0 if ou == BA else 5, "noir_satin", z=.9, haut=ou == HA).T(np.eye(4)); e = [(6.0, .9), (6.0, 1.7), (5.6, 2.0), (3.5, 2.0), (3.2, 1.6), (3.2, 0.0)]; t2 = tour2(e, ["noir_brillant"] * 5, 20, ou == HA, dessus=False).T(tra(0, 2.5, 0)); o = objet(t, code + "_PLAQUE" + ("" if ou == BA else "__H"), Mp, ou); o2 = objet(t2, code + "_ECROU" + ("" if ou == BA else "__H"), Mp, ou)
            if ou == BA: quadrangles(o); ponderees(o); ponderees(o2)
        L = q["L"]; prof = q0 + [(1.75, L * .45), (2.6, L - 2.9), (2.55, L - 1.4), (1.5, L - .25)]; bl, hl = P.tour(prof, 12, "chrome"), P.tour(lisse(prof, 1.2, 6) + [(.5, L)], 64, "chrome"); T = tra(0, 0, -zv); Ml = Mp @ tra(0, 2.5, zv); o = objet(bl.T(T), code, Ml, BA); ponderees(o); objet(hl.T(T), code + "__H", Ml, HA).data.set_sharp_from_angle(angle=math.radians(50)); U = Ml[:3, 0] / np.linalg.norm(Ml[:3, 0]); P.note_mouvement(code, "rotation", -U, Ml[:3, 3], {q["pos"][0]: -OFF_, q["pos"][1]: OFF_})
    # garde transparente de PASSENGER OXYGEN, charniere a l'arriere, s'ouvre vers le bas : plaque portee par deux noeuds autour de l'axe
    M = pose("SUP_033"); yh, zh = 22.4 - RET, -10.3; Mc = M @ tra(0, yh, zh)       # axe de la charniere
    for ou in (BA, HA):
        h = ou == HA; s = "__H" if h else ""; p = tole([(x, y - yh) for x, y in rect(27.0, 41.0 - RET, 3.0, 0, .6 - RET / 2, 8 if h else 30)], [cercle(0, -10.9 - yh, 7.5, 72 if h else 20), cercle(-7.0, 15.4 - yh, 2.2, 40 if h else 10)], 1.6, .35, 9 if h else 0, "CKP_VERRE", z=.8, dos=True, haut=h); o = objet(p, "SUP_034" + s, Mc, ou)
        if not h: quadrangles(o); ponderees(o)
        nd = somme([P.tour([(1.25, -2.6), (1.9, -2.6), (1.9, 2.6), (1.25, 2.6)] if not h else [(1.25, -2.6), (1.75, -2.6), (1.9, -2.45), (1.9, 2.45), (1.75, 2.6), (1.25, 2.6)], 10 if not h else 56, "noir_satin", dessus=False).T(tra(x, 0, 0) @ rot("Y", 90)) for x in (-7.0, 7.0)]); n_ = objet(nd, "SUP_034_NOEUDS" + s, Mc, ou)
        if not h: ponderees(n_); P.attache(n_, "SUP_034")
        else: n_.data.set_sharp_from_angle(angle=math.radians(40)); n_["attache"] = "SUP_034"
        ax = P.tour([(1.1, -15.7 + RET), (1.1, 15.7 - RET)], 8 if not h else 48, "acier", dessus=True, dessous=True).T(rot("Y", 90)); k = objet(ax, "SUP_034_FIXE" + s, Mc, ou)
        if not h: ponderees(k)
    X = M[:3, 0] / np.linalg.norm(M[:3, 0]); P.note_mouvement("SUP_034", "rotation", X, Mc[:3, 3], {"FERMEE": 0, "OUVERTE": -80})


# ------------------------------------------------------------------ ouvertures noires, molette, projecteurs, haut-parleur
def noires():
    for nom, n2 in (("NOIR_1", "SUP_OUVERTURE_01"), ("NOIR_2", "SUP_OUVERTURE_02")):
        q = V.PLACES[nom]; M = pose(nom); f = lambda h: creuse(cote(q["l"] - 2 * RET, q["h"] - 2 * RET, q["r"] + .5, 10 if h else 2), lambda y: -14.0, RIM(1.5 + RET, .55)[int(h)], 1.5, 4 if h else 1, M, coupe=-3.2, bas="noir_mat"); deux(n2, M, f(False), f(True))


def molette():
    M = pose("SUP_027"); r7 = .6; q = dict(V.PLACES["SUP_027"]); q["l"] -= 2 * r7; q["h"] -= 2 * r7; yo = 16.4;      # retrait plus petit : la molette passe tout juste
    zf = lambda y: -.9 - max(0.0, min(q["h"] / 2 - abs(y), q["h"] / 2 - yo)) * .17; ze = zf(yo)
    def cadre(h):
        p = creuse(cote(q["l"], q["h"], q["r"] + .4, 8 if h else 2, [-yo, yo]), zf, RIM(1.5 + r7, .75)[int(h)], .5, 3 if h else 1, M, ouvert=(-yo, yo)); w = q["l"] / 2 - .5; R_ = [(-w, -yo), (w, -yo), (w, yo), (-w, yo)]; p = p + empile([plan3(R_, ze), plan3(R_, -4.5)], "noir_mat", haut=False); K_ = [(-5.45, -yo), (5.45, -yo), (5.45, yo), (-5.45, yo)]; K2 = [(-7.0, -24.0), (7.0, -24.0), (7.0, 24.0), (-7.0, 24.0)]; p = p + empile([plan3(K_, -4.5), plan3(K2, -7.0), plan3(K2, -43.0)], "noir_mat", haut=True)
        for s in (-1, 1): e = sorted((s * 5.45, s * w)); p = p + Piece().ajoute([(e[0], -yo, -4.5), (e[1], -yo, -4.5), (e[1], yo, -4.5), (e[0], yo, -4.5)], [(0, 1, 2, 3)], [[(0.0, 0.0)] * 4], "noir_mat")
        return p
    deux("SUP_027_FIXE", M, cadre(False), cadre(True)); R_, zc = 22.0, -19.6; n = 32; A = rot("Y", 90); pr = [(13.0, -5.2), (R_ - .9, -5.2), (R_, -4.4), (R_, 1.2), (R_ - .5, 1.5), (R_ - .5, 1.9), (R_, 2.2), (R_, 4.4), (R_ - .9, 5.2), (13.0, 5.2)]; bas = P.tour([pr[0], pr[1], pr[2], pr[7], pr[8], pr[9]], n, "caoutchouc", dessus=False); N_ = 88; m = N_ * 8; cr = lambda t, i, r: r - .5 * (max(0.0, math.cos(t * N_)) ** .6 if r > R_ - .2 else 0.0)
    haut = P.tour(pr, m, "caoutchouc", dessus=False, a0=0, rayon=cr); Mm = M @ tra(0, 0, zc) @ A; o = objet(bas, "SUP_027", Mm, BA); ponderees(o); objet(haut, "SUP_027__H", Mm, HA).data.set_sharp_from_angle(angle=math.radians(40)); X = M[:3, 0] / np.linalg.norm(M[:3, 0]); P.note_mouvement("SUP_027", "rotation", X, (M @ np.array([0, 0, zc, 1]))[:3], {"OFF": 0, "MINI": 30, "MAXI": 270})
    Me = M_etiquette()
    for ou in (BA, HA):
        o = objet(tole(rect(10.8, 34.6, 1.2, pas=45 if ou == BA else 8), (), 1.2, .15, 0, "blanc_etiquette", z=.4, haut=ou == HA), "SUP_027_ETIQUETTE" + ("" if ou == BA else "__H"), Me, ou)
        if ou == BA: quadrangles(o); ponderees(o)


def M_etiquette(): p = V.PLACES["SUP_027"]; return V.M_plafond(p["x"] - (p["l"] / 2 + 1.5 + 1.2 + 5.4) / 25.4, p["a"])


def projecteurs():
    q = V.PLACES["SUP_024"]; b = q["h"] / 2; zf = lambda y: -.9 - 26.3 * float(np.clip((y + b) / 60, 0, 1) ** 1.25) if y < b - 44 + .01 else -27.2; ys = [-10, 0, 8, 20, 34, 48]; d = np.array([0, -.91, .4146]); C = np.array([0, 34.5, -19.5])
    def lampe(h):
        n = 20; s = [(11.0 * math.sin(t), 11.0 * math.cos(t)) for t in np.radians([180 - 24, 180 - 50, 180 - 72, 90])]; pr = [(4.5, -10.04)] + s[0:0] + [(8.43, -7.07), (10.46, -3.4), (11.0, 0), (10.3, 3.9), (8.0, 7.55), (8.0, 11.0), (10.0, 11.4), (10.0, 13.0), (9.5, 13.3), (9.5, 14.2), (10.0, 14.5), (10.0, 17.6), (9.6, 18.2), (8.6, 18.2), (8.2, 16.6)]; fi = ["chrome"] * (len(pr) - 1); a = tour2(pr, fi, n, h, dessus=False, dessous=True); g = lambda r, x=0.0: 16.6 + x + 1.0 * (1 - (r / 8.2) ** 2)
        return a + (P.champ(8.2, lambda x, y: g(np.hypot(x, y)), 96, 12, "verre_plafonnier") if h else P.tour([(8.2, g(8.2)), (4.7, g(4.7))], n, "verre_plafonnier"))
    def fixe(h, M):
        y9 = b - RET - 4.0; p = creuse(cote(q["l"] - 2 * RET, q["h"] - 2 * RET, max(4.2, q["r"]), 8 if h else 2, ys if not h else sorted(list(np.linspace(-14, 46, 40)) + [20.0, 34.0]), q["f"] - RET, 48 if h else 10), zf, RIM(1.5 + RET, .7)[int(h)], 4.0, 8 if h else 2, M, ouvert=(20.0, y9)); w = q["l"] / 2 - RET - 4.0
        V2, F = peau([(-w, 20), (w, 20), (w, 34), (w, y9), (-w, y9), (-w, 34)], [cercle(0, 34.5, 8.6, 64 if h else 16)], (500, 500)); p = p + en_piece(V2, F, lambda x, y: (x, y, -27.2), CREME)
        return p + tour2([(11.2, -27.25), (11.2, -26.3), (10.7, -25.8), (9.6, -25.8), (9.1, -26.4), (8.35, -27.4), (8.35, -31.2)], ["noir_satin"] * 5 + ["noir_mat"], 16, h, dessus=True).T(tra(0, 34.5, 0))
    lum = P._disque_uv(P.tour([(8.05, 16.6 + .06), (4.7, 16.6 + 1.0 * (1 - (4.7 / 8.2) ** 2) + .06)], 20, "CKP_VOYANTS")); L = {}
    for i, code in enumerate(("SUP_024", "SUP_025")):
        M = pose(code); Ml = M @ P.cadre_local(C, d, (1, 0, 0)); deux(code + "_FIXE", M, fixe(False, M), fixe(True, M), coupe=60)
        if i == 0: L["b"] = objet(lampe(False), code, Ml, BA); finit(L["b"], 0, 1, 40, True, 48); L["h"] = objet(lampe(True), code + "__H", Ml, HA); L["h"].data.set_sharp_from_angle(angle=math.radians(40)); l = L["l"] = objet(lum, code + "_LUM", Ml, BA); ponderees(l)
        else: instance(L["b"], code, Ml, BA); instance(L["h"], code + "__H", Ml, HA)["copie"] = 1; l = instance(L["l"], code + "_LUM", Ml, BA)
        l["cellule"] = "BLANC"; P.attache(l, code); P.VOYANTS.append(dict(noeud=code + "_LUM", couleur="BLANC", cellule="BLANC")); X = M[:3, 0] / np.linalg.norm(M[:3, 0]); P.note_mouvement(code, "rotation", X, Ml[:3, 3], {"HAUT": -8, "REPOS": 0, "BAS": 8})


def haut_parleur():
    q = V.PLACES["SUP_026"]; M = pose("SUP_026"); ov = lambda d, n: [((q["l"] / 2 + d) * np.sign(math.cos(t)) * abs(math.cos(t)) ** .8, (q["h"] / 2 + d) * np.sign(math.sin(t)) * abs(math.sin(t)) ** .8) for t in 2 * np.pi * (np.arange(n) + .5) / n]; e = 4.7; T = [(e * i, e * j) for i in range(-18, 19) for j in range(-12, 13) if (i + j) % 2 == 0 and (abs(e * i) / (q["l"] / 2 - 3.4)) ** 2.5 + (abs(e * j) / (q["h"] / 2 - 3.4)) ** 2.5 < 1]
    for h in (False, True):
        n = 96 if h else 32; bord = [plan3(ov(1.5, n), 0), plan3(ov(1.4, n), 0), plan3(ov(.4, n), 0)]; dz = (-.5, 0.0, .3); R_ = [np.c_[b[:, :2], z + delta(M, b[:, :2])] for b, z in zip(bord, dz)]; p = empile(R_, CREME, haut=False); V2, F = peau(ov(.4, n), [cercle(x, y, 1.25, 10) for x, y in T] if h else (), (23, 26) if not h else (12, 12), ecart=.42 if not h else 5.0); Z = .3 + delta(M, V2); p = p + Piece().ajoute(np.c_[V2, Z], F, [[tuple(V2[i]) for i in f] for f in F], CREME)
        if h:
            for x, y in T: c = np.array(cercle(x, y, 1.25, 10)); z = .3 + delta(M, c); p = p + empile([np.c_[c, z], np.c_[c, z - 1.8]], fins=["noir_mat"], haut="noir_mat")
        o = objet(p, "SUP_026" + ("__H" if h else ""), M, HA if h else BA)
        if not h: soude(o, .002); quadrangles(o, 3); deplie(o, 70); ponderees(o)
        else: o.data.set_sharp_from_angle(angle=math.radians(40))
    return len(T)


def finitions():
    import ciel; ciel.installe(MA)
    MA.F["alu_gris"] = MA.F["alu_peint_gris"]          # coupelle des bouches d'air : meme peinture que l'anneau, photos 12a et 12b (25/12, avant : metal sombre)
    MA.ajoute("chrome_noir", (150, 148, 146), rug=.16, met=1) if "chrome_noir" not in MA.F else None; MA.ajoute("verre_plafonnier", (150, 154, 160), rug=.38) if "verre_plafonnier" not in MA.F else None; MA.ajoute("blanc_etiquette", (222, 222, 218), rug=.45) if "blanc_etiquette" not in MA.F else None


def tout():
    finitions(); bouches(); plafonniers(); oxygene(); noires(); molette(); projecteurs(); print("haut-parleur :", haut_parleur(), "trous")


def gravures(g):
    k = dict(style="large_gras", nuit=False)
    for code, q in OXY.items():
        M = M_plaque(code); g.trait(M, [(x, y) for x, y in rect(19.2, 36.6, 1.3, pas=45)], .38, boucle=True, nuit=False, n=.96); b, h = q["pos"]; ye = -9.4 if code == "SUP_035" else -7.4
        for t, x, y, ht in q["bas"]: g.texte(M, x, y, t, ht, style="large", nuit=False, n=.96, etroit=.92)
        g.texte(M, -8.2, ye, b, 2.3, align="gauche", style="large", nuit=False, n=.96); g.texte(M, -8.2, 13.2, h, 2.3, align="gauche", style="large", nuit=False, n=.96)
    M = M_etiquette(); g.texte(M, 0, 0, "PANEL EMER\nBRT \u2190 OFF", 2.9, tourne=90, couleur="noir", n=.46, etroit=.93, interligne=1.5, **k)
