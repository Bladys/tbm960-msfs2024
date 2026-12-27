# -*- coding: utf-8 -*-
"""disj.py : coffret noir des disjoncteurs du flanc droit, tetes, garde d'ESS BUS TIE et gravures."""
from forme import *
from donnees import *
PL = R.PLANS["disj_plaque"]
A0, A1 = -115.35, -123.35                                # bord avant et bord arriere (a, pouces)
H_ = lambda x, y, a: np.array([x, y, a], float)
# lignes de pli du coffret, de bas en haut : (x, y, a du bord avant)
PLIS = [(-21.75, -10.50, -116.35), (-22.55, -2.10, -115.35), (-23.46, -.64, -115.35), (-23.66, 1.30, -115.35)]
# bande haute : meme place que le plan du socle, mais tendue entre les deux plis (sinon 3 mm de jour en bas)
_v = np.array([PLIS[2][0] - PLIS[1][0], PLIS[2][1] - PLIS[1][1], 0.0]); _v /= np.linalg.norm(_v); BD = R.Plan("disj_bande_pli", np.array([PLIS[1][0], PLIS[1][1], -119.4]) + _v * 27.2 / 25.4, _v, (_v[1], -_v[0], 0.0))


def _uv(plan, P): return [tuple(plan.uv(p)[:2]) for p in P]


def coffret():
    """Trois tables (plaque, bande inclinee, tole nue) et leurs chants, percees sous les tetes. Tole nue : plan du haut de la bande au bord superieur."""
    nu = R.Plan("disj_nu", (-23.56, .33, -119.35), tuple(np.array([PLIS[3][0] - PLIS[2][0], PLIS[3][1] - PLIS[2][1], 0])), tuple(np.array([PLIS[3][1] - PLIS[2][1], -(PLIS[3][0] - PLIS[2][0]), 0])))
    p = Piece(); q = lambda i, a: H_(PLIS[i][0], PLIS[i][1], a); tete = lambda u, v: cercle(u, v, 4.9, 10)
    T = [tete(d[2], d[3]) for d in disjoncteurs() if d[5]]; c = _uv(PL, [q(0, PLIS[0][2]), q(0, A1), q(1, A1), q(1, A0)]); c = subdivise(c if aire(c) > 0 else c[::-1], 45); V2, F = peau(c, T, (36, 36), fin="planche", ecart=.3); p = p + en_piece(V2, F, lambda x, y: PL.p(x, y), "planche")
    T = [tete(u, 0 if k in (3, 4, 8) else {5: -.7, 6: -1.3, 7: .9}[k]) for k, u, *_ in BANDE]; c = _uv(BD, [q(1, A0), q(1, A1), q(2, A1), q(2, A0)]); c = subdivise(c if aire(c) > 0 else c[::-1], 45); V2, F = peau(c, T, (36, 30), ecart=.3); W = en_piece(V2, F, lambda x, y: BD.p(x, y), "planche", uv=None); W.uv = [[(a + 2000, b) for a, b in f] for f in W.uv]; p = p + W
    r = 12.0 / 25.4; co = [H_(PLIS[3][0], PLIS[3][1], A0)] + [H_(PLIS[3][0] - (PLIS[3][0] - PLIS[2][0]) * (r - r * math.cos(t)) / 1.95, PLIS[3][1] - (r - r * math.cos(t)), A1 + r - r * math.sin(t)) for t in np.linspace(0, math.pi / 2, 5)]; c = _uv(nu, [q(2, A0), q(2, A1)] + co[1:][::-1] + [co[0]]); c = subdivise(c if aire(c) > 0 else c[::-1], 45); V2, F = peau(c, (), (40, 30), ecart=.3); W = en_piece(V2, F, lambda x, y: nu.p(x, y), "planche"); W.uv = [[(a + 4000, b) for a, b in f] for f in W.uv]; p = p + W
    # fond noir a 8 mm derriere la plaque et la bande : rien ne se voit par le jeu des tiges
    for pl, i in ((PL, 0), (BD, 1)):
        c = _uv(pl, [q(i, PLIS[i][2]), q(i, A1), q(i + 1, A1), q(i + 1, A0)]); c = c if aire(c) > 0 else c[::-1]; p = p + Piece().ajoute([pl.p(x, y, -8.0) for x, y in c], [(0, 1, 2, 3)], [[(x + 6000 + 300 * i, y) for x, y in c]], "noir_mat")
    # chants : 12 mm vers le flanc, normale a la table
    L = [H_(*PLIS[0][:2], A1), H_(*PLIS[1][:2], A1), H_(*PLIS[2][:2], A1)] + co[1:][::-1] + [co[0], H_(*PLIS[2][:2], A0), H_(*PLIS[1][:2], A0), H_(PLIS[0][0], PLIS[0][1], PLIS[0][2])]; N = [PL.n, PL.n * .5 + BD.n * .5, BD.n * .5 + nu.n * .5] + [nu.n] * 5 + [nu.n, BD.n * .5 + nu.n * .5, PL.n * .5 + BD.n * .5, PL.n]; m = len(L); B_ = [a - n / np.linalg.norm(n) * 12 / 25.4 for a, n in zip(L, N)]; F = [(i, (i + 1) % m, (i + 1) % m + m, i + m) for i in range(m)]; o_ = np.mean(L, 0); W = Piece().ajoute(L + B_, F, [[(0.0, 0.0)] * 4 for _ in F], "planche"); W.sens = False
    V0 = np.array(L + B_)
    for i, f in enumerate(W.f):
        a, b, c = V0[f[0]], V0[f[1]], V0[f[2]]
        if np.cross(b - a, c - a) @ ((a + b) / 2 - o_) < 0: W.f[i] = tuple(reversed(f))
    ch = objet(W, "DIS_COFFRET_CHANT", None, BA); deplie(ch, 60); me = ch.data; o = objet(p, "DIS_COFFRET", None, BA); soude(o, .01); quadrangles(o, 1.6); geo.jette  # la table garde ses coordonnees planes
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); ch.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); soude(o, .01); ponderees(o); P.vis_bombee(7.0, 2.0, 3.0, 1.5, "noir_satin").pose("DIS_VIS_01", nu.M(*[(lambda q: (q[0], q[1]))(nu.uv(H_(-23.62, .55, -122.85)))][0])); return nu


def tete(col=None):
    """Disjoncteur : ecrou six pans dont l'alesage se referme en cone sur la tige, tete ronde (ou collerette) fermee dessous, tige claire. Enfonce, aucun jour ; tire de 6 mm, la bande claire apparait."""
    from plafonnier import tour2
    r, s, z1, ch, plat = 3.8, 9.0, 2.6, 5.57, 11.6; hx = P.six(plat); zc = z1 - .95; th = [math.radians(30 * i) for i in range(12)]; i0 = 0 if hx(0.0) > plat / 2 * 1.1 else 1
    co = [(hx(th[(i0 + 2 * i) % 12]) * math.cos(th[(i0 + 2 * i) % 12]), hx(th[(i0 + 2 * i) % 12]) * math.sin(th[(i0 + 2 * i) % 12])) for i in range(6)]; an = lambda q, z: [(q * math.cos(th[(i0 + k) % 12]), q * math.sin(th[(i0 + k) % 12]), z) for k in range(12)]
    V = [(x, y, 0.0) for x, y in co] + [(x, y, z1 - .5) for x, y in co] + an(ch, z1) + an(r + .35, z1) + an(2.95, zc); F, U = [], []; L = plat / math.sqrt(3); pl = lambda f: [(V[i][0] * (1 + .25 * (i >= 36)), V[i][1] * (1 + .25 * (i >= 36))) for i in f]
    for i in range(6):
        j = (i + 1) % 6; F.append((i, j, 6 + j, 6 + i)); U.append([(i * L, 20), ((i + 1) * L, 20), ((i + 1) * L, 20 + z1 - .5), (i * L, 20 + z1 - .5)]); k, m, e = 12 + 2 * i, 12 + 2 * i + 1, 12 + 2 * j
        for f in ((6 + i, 6 + j, m), (6 + i, m, k), (6 + j, e, m)): F.append(f); U.append(pl(f))
    for c0, c1 in ((12, 24), (24, 36)):
        for i in range(12): j = (i + 1) % 12; f = (c0 + i, c0 + j, c1 + j, c1 + i); F.append(f); U.append(pl(f))
    fixe = Piece().ajoute(V, F, U, ["noir_satin"] * len(F)); T = lambda t, i, q: hx(t) if i < 2 else q; hf = P.tour([(1, -.2), (1, z1 - .45), (ch, z1 - .02), (r + .5, z1), (r + .35, z1 - .15), (2.95, zc)], 120, "noir_satin", dessus=False, a0=0, rayon=T); cl = "blanc_collerette"
    if col: rc = 6.0; n = 16; mp = [(2.9, -4.6), (2.9, z1 + .15), (rc, z1 + .15), (rc, s - 2.6), (rc - .8, s - 1.7), (r - .2, s - 1.7), (r - .2, s - .3), (r - .5, s)]; mf = [cl, col, col, col, col, "noir_satin", "noir_satin"]; hp = mp; hf2 = mf
    else: n = 12; zb = zc + .95 * (r - 2.95) / (r + .35 - 2.95) + .1; mp = [(2.9, -4.6), (2.9, zb), (r, zb), (r, s - .45), (r - .45, s)]; mf = [cl, "tete_disj", "tete_disj", "tete_disj"]; hp = [(2.9, -4.6), (2.9, zb), (r, zb), (r, s - 2.7), (r - .24, s - 2.4), (r - .24, s - 2.1), (r, s - 1.8), (r, s - .3), (r - .3, s)]; hf2 = [cl] + ["tete_disj"] * 7
    return P.Famille(("disjoncteur_zone", col), {"FIXE": fixe, "MOBILE": P.tour(mp, n, fins=mf)}, {"FIXE": hf, "MOBILE": tour2(hp, hf2, 72, True)}, None, {"MOBILE": ("translation", (0, 0, 1), (0, 0, 0), {"ENFONCE": 0, "TIRE": 6.0}, False)})


def tetes():
    F = {}; n = 0; bo = P.tour([(5.6, 0), (5.6, .5), (5.2, .8)], 20, "noir_satin"); bh = P.tour(lisse_([(5.6, -.1), (5.6, .5), (5.2, .8), (4.2, .8), (4.05, .68), (3.9, .68), (3.75, .8)]), 96, "noir_satin")
    for k, rg, u, v, nom, amp, col in disjoncteurs():
        if amp is None: continue
        code = "DIS_%03d" % k
        if amp == "": P.Famille(("bouchon",), {"FIXE": bo}, {"FIXE": bh}).pose(code, PL.M(u, v)); continue
        if col not in F: F[col] = tete(col)
        F[col].pose(code, PL.M(u, v)); n += 1
    for k, u, nom, amp, col in BANDE:
        if col not in F: F[col] = tete(col)
        F[col].pose("DIS_%03d" % k, BD.M(u, VB[k])); n += 1
    return n


def lisse_(p):
    from plafonnier import lisse; return lisse(p, .2, 3)


VB = {3: 0.0, 4: 0.0, 5: -.7, 6: -1.3, 7: .9, 8: 0.0}
TIE = (-82.3, 10.4)


def ess_bus_tie():
    """Inverseur couche (NORM a gauche, EMER a droite) sous sa garde rouge a charniere en haut."""
    M = BD.M(*TIE); q = 17.0; f = P.inverseur_levier(15.0, "noir", trois=False, plat=11.0); f.pose("DIS_001", BD.M(TIE[0], TIE[1], .8, 90.0), positions={"EMER": -q, "NORM": q})
    # garde : capot en U, 25 x 17, 18 mm de haut, fenetre ; charniere en haut, equerre noire
    l, h, z1, e = 25.0, 17.6, 19.0, 1.1; yh, zh = 11.2, 5.0
    for ou in (BA, HA):
        hh = ou == HA; w = l / 2; p = Piece(); pr = [(yh + 1.8, zh - 1.6), (yh + 1.8, z1 - 4.5), (yh - 2.0, z1), (-h / 2 + 2.6, z1), (-h / 2, z1 - 3.2), (-h / 2, 1.6), (yh - 2.4, 1.6)]
        for s in (-1, 1): A = np.eye(4); A[:3, 0], A[:3, 1], A[:3, 2] = (0, 1, 0), (0, 0, 1), (1, 0, 0); T = np.eye(4); T[0, 3] = s * (w - e / 2); p = p + bloc(pr, [(0, -e / 2), (0, e / 2)], "rouge_garde", bas=True).T(T @ A)
        li = w - e; ex = [(yh + 1.8, zh - 1.6), (yh + 1.8, z1 - 4.5), (yh - 2.0, z1), (3.4, z1), (-3.4, z1), (-h / 2 + 2.6, z1), (-h / 2, z1 - 3.2), (-h / 2, 1.6)]; it = [(yh + .7, zh - 1.6), (yh + .7, z1 - 5.0), (yh - 2.5, z1 - e), (3.4, z1 - e), (-3.4, z1 - e), (-h / 2 + 3.1, z1 - e), (-h / 2 + e, z1 - 3.7), (-h / 2 + e, 1.6)]; X = [-li, -7.0, 7.0, li]; V_, F = [], []
        for Q in (ex, it): V_ += [(x, y, z) for y, z in Q for x in X]
        n = len(ex) * 4
        for i in range(len(ex) - 1):
            for j in range(3):
                if i == 3 and j == 1: continue
                a = (i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + j + 1, i * 4 + j + 1); F += [a, tuple(b + n for b in reversed(a))]
        for j in range(3): F.append((j, j + 1, j + 1 + n, j + n)); a = (len(ex) - 1) * 4 + j; F.append((a + 1, a, a + n, a + 1 + n))
        g = [3 * 4 + 1, 3 * 4 + 2, 4 * 4 + 2, 4 * 4 + 1]
        for i in range(4): a, b = g[i], g[(i + 1) % 4]; F.append((a, a + n, b + n, b))
        p = p + Piece().ajoute(V_, F, [[(0.0, 0.0)] * len(a) for a in F], "rouge_garde"); T = tra(0, -yh, -zh); o = objet(p.T(T), "DIS_002" + ("__H" if hh else ""), M @ tra(0, yh, zh), ou, recalcul=True); soude(o, .01); biseaute(o, .42 if hh else .32, 4 if hh else 1, 40)
        fx = tole(rect(27.5, 22.0, 1.5, 0, 1.6, 8 if hh else 45), [cercle(0, 0, 7.0, 48 if hh else 14)], .9, .22, 0, "noir_satin", z=.8, haut=hh); m = Piece()
        for s in (-1, 1): m = m + bloc([(yh - 1.9, .8), (yh + 1.9, .8)] + [(yh + 1.9 * math.cos(t), zh + 1.9 * math.sin(t)) for t in np.linspace(0, math.pi, 17 if hh else 7)], [(0, -.6), (0, .6)], "noir_satin", bas=True).T(np.array([[0, 0, 1, s * (w + .85)], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
        if ou == BA: finit(o, 0, 1, 40, True, 50); k = objet(m, "DIS_002_FIXE_OREILLES", M, ou); finit(k, .25, 1, 40, True, 50); k2 = objet(fx, "DIS_002_FIXE", M, ou); quadrangles(k2); bpy.ops.object.select_all(action="DESELECT"); k.select_set(True); k2.select_set(True); bpy.context.view_layer.objects.active = k2; bpy.ops.object.join(); ponderees(k2)
        else: o.data.set_sharp_from_angle(angle=math.radians(40)); k = objet(m, "DIS_002_FIXE__O", M, ou); biseaute(k, .3, 3, 40); objet(fx, "DIS_002_FIXE__H", M, ou)
    U = M[:3, 0] / np.linalg.norm(M[:3, 0]); P.note_mouvement("DIS_002", "rotation", -U, (M @ np.array([0, yh, zh, 1]))[:3], {"FERMEE": 0, "OUVERTE": -95})


def tout():
    coffret(); print(tetes(), "tetes"); ess_bus_tie(); reglette()


# ------------------------------------------------------------------ gravures
ROSE, VERT_F, VERT_C, ROUGE, CLAIR = (214, 176, 180), (52, 104, 58), (72, 132, 78), (196, 40, 44), (206, 205, 206)
UE = lambda v: -90.2 - .1187 * v                         # bord avant (en biais) de la plaque : u selon v


def seg(g, pl, a, b, couches, n=.05):
    """Filet droit de a a b (mm) en une seule decalcomanie. couches : [(epaisseur, couleur)] du dessous au dessus."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; l = float(np.linalg.norm(d)) / 2; m = (a + b) / 2; g.dessin(pl, m[0], m[1], [dict(poly=[(-l - e / 2, -e / 2), (l + e / 2, -e / 2), (l + e / 2, e / 2), (-l - e / 2, e / 2)], couleur=c) for e, c in couches], tourne=math.degrees(math.atan2(d[1], d[0])), n=n, nuit=False)


def gravures(g):
    N, k = 3.1, dict(nuit=False)                          # capitales 3,1 mm, mesurees sur la photo 07a
    for n, rg, u, v, nom, amp, col in disjoncteurs():
        if nom is None: continue
        code = "DIS_%03d" % n; com = next((c for c in COMMUNS if n in c[1:]), None); L = nom.split("\n"); w = max(G.largeur(t, N) for t in L); g.texte(PL, u, v + 8.7 + (len(L) - 1) * 1.85, nom, N, etroit=round(min(.95, 16.9 / w if w < 21 else .9), 3), interligne=1.19, **k)
        if amp: g.texte(PL, u, v, amp, 3.0 if len(amp) < 2 else 2.7, noeud=code, n=9.06, style="gras", **k)
        elif amp == "": g.arc(PL, u, v, 4.0, 0, 360, .3, couleur="gris", n=.86, **k)
    for t, a, b in COMMUNS: ua, ub = [d[2] for d in disjoncteurs() if d[0] in (a, b)]; g.texte(PL, (ua + ub) / 2, V_RANG[0] + 12.5, t, N, etroit=.9, **k)
    b = lambda pl, u, v, l, h, c, t, ht=2.6, cc="blanc", **q: g.dessin(pl, u, v, [dict(poly=[(-l / 2, -h / 2), (l / 2, -h / 2), (l / 2, h / 2), (-l / 2, h / 2)], couleur=c), dict(texte=t, x=0, y=0, h=ht, style="gras", couleur=cc)], nuit=False, **q)
    # bande haute : noms sous les boutons, chiffres couches ; bandeaux de barre en haut
    for n, u, nom, amp, col in BANDE: g.texte(BD, u, VB[n] - 10.0, nom, 2.8, etroit=.9, **k); g.texte(BD, u, VB[n], amp, 3.0 if len(amp) < 2 else 2.6, noeud="DIS_%03d" % n, n=9.06, tourne=90, style="gras", **k)
    h1, h0, g0, d0 = 14.6, -24.4, -62.0, 97.0; b(BD, (g0 + 42.4) / 2, h1 - 2.4, 42.4 - g0, 4.4, VERT_F, "BUS 1"); b(BD, (42.4 + 67.4) / 2, h1 - 2.4, 25.0, 4.4, VERT_C, "BUS 2"); b(BD, (68.2 + d0) / 2, h1 - 2.4, d0 - 68.2, 4.8, "blanc", "BUS 4", cc="noir")
    for p in ([(g0, h1), (68, h1)], [(g0, h0), (68, h0)], [(g0, h1), (g0, h0)], [(42.4, h1), (42.4, h0)]): g.trait(BD, p, .5, **k)
    g.trait(BD, [(68.0, h1), (68.0, h0), (d0, h0), (d0, h1)], .9, **k)
    g.trait(BD, [(-99.6, h1), (g0 - 2.4, h1), (g0 - 2.4, h0), (-99.6, h0)], .5, boucle=True, **k); g.texte(BD, TIE[0], -13.6, "ESS BUS TIE", 2.8, etroit=.9, **k); g.texte(BD, TIE[0] - 9.0, -6.6, "NORM", 2.2, etroit=.92, **k); b(BD, TIE[0] + 9.2, -6.6, 9.2, 3.6, "rouge", "EMER", 2.2)
    # bandes de barre le long du bord avant, en biais comme lui
    inc = 90 + math.degrees(math.atan(.1187))
    for t, v1, v0, c in BARRES: vm, l = (v0 + v1) / 2, v1 - v0 - .6; b(PL, UE(vm) + 5.4, vm, l, 4.6, {"clair": CLAIR, "vert_fonce": VERT_F, "vert_clair": VERT_C, "rouge": ROUGE}[c], t, 2.8 if l > 28 else 2.5, "rouge" if c == "clair" else "blanc", tourne=inc)
    # filets : blanc borde de rouge autour des barres essentielles, blanc ailleurs, vert entre barres, rouge autour de BATT BUS
    ESS, BL, VE, RO = [(1.35, (150, 34, 40)), (.75, ROSE)], [(.7, "blanc")], [(.6, (92, 150, 98))], [(1.7, ROUGE)]; hr = 14.5; r1, r2, r3, r4, r6, r7 = [V_RANG[i] + hr for i in (1, 2, 3, 4, 6, 7)]; d, ht, ba = 97.2, 104.3, -104.4; xg = lambda v: UE(v) + 2.3; xi = lambda v: UE(v) + 8.4; m1 = (U_COL[6] + U_COL[7]) / 2; e = (U_COL[5] + U_COL[6]) / 2
    for a, z in (((xg(r2), r2), (xg(ht), ht)), ((xg(ht), ht), (d, ht)), ((d, ht), (d, r3)), ((xg(r2), r2), (m1, r2)), ((m1, r2), (m1, r3)), ((m1, r3), (d, r3))): seg(g, PL, a, z, ESS)
    for a, z in (((xg(r2) + .2, r2 - 1.6), (xg(ba), ba)), ((xg(ba), ba), (d, ba)), ((d, ba), (d, r3 - 1.6))): seg(g, PL, a, z, BL)
    seg(g, PL, (xi(r1), r1), (d - 1.4, r1), BL); seg(g, PL, (xi(r4), r4), (d - 1.0, r4), VE); seg(g, PL, (xi(r6), r6), (d - 1.0, r6), VE); seg(g, PL, (xi(r7) - 5.0, r7), (e, r7), RO); seg(g, PL, (e, r7), (e, ba + 1.4), RO)


def reglette():
    """DRO_010 : barre lumineuse des disjoncteurs, sous le bord bas droit de la planche ; sa face de verre regarde vers le bas et l'arriere."""
    M = R.PLANS["bas"].M(509, -75.5, 0); A = np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]); pr = [(-4.2, -9.0), (4.2, -9.0), (4.2, 6.0), (.6, 6.0), (-4.2, 1.2)]
    if aire(np.array(pr)) < 0: pr = pr[::-1]
    for ou in (BA, HA):
        h = ou == HA; s = "__H" if h else ""; c = bloc(pr, [(0, -31.0), (0, 31.0)], "noir_satin", bas=True).T(A); o = objet(c, "DRO_010" + s, M, ou); biseaute(o, .9 if h else .7, 4 if h else 1, 30);
        # verre : bande de 58 x 5,6 sur le pan incline, a 0,25 mm devant
        e = np.array([0, 4.8, 4.8]) / math.hypot(4.8, 4.8); nn = np.array([0, -1, 1]) / math.sqrt(2); C = np.array([0, -1.8, 3.6]); T = np.eye(4); T[:3, 0], T[:3, 1], T[:3, 2], T[:3, 3] = (1, 0, 0), e, nn, C; v = P.coussin(57.0, 4.6, 1.2, [(0, -.3), (0, .15), (.3, .4)] if not h else [(0, -.3), (0, .1), (.1, .28), (.35, .4)], 2 if not h else 8, "verre_plafonnier").T(T); w = objet(v, "DRO_010_VITRE" + s, M, ou)
        if ou == BA:
            deplie(o, 50); ponderees(o)
            ponderees(w); l = P._disque_uv(P.coussin(56.2, 3.8, .8, [(0, .46)], 2, "CKP_VOYANTS")); l = objet(l.T(T), "DRO_010_LUM", M, BA); ponderees(l); l["cellule"] = "BLANC"; P.VOYANTS.append(dict(noeud="DRO_010_LUM", couleur="BLANC", cellule="BLANC"))
        else: o.data.set_sharp_from_angle(angle=math.radians(40))
