# -*- coding: utf-8 -*-
"""fixes.py : tout ce qui ne bouge pas. N = 0 forme basse, 1 forme haute. Chaque fonction rend {nom: (Piece en mm, matrice vers H)}."""
from forme import *
from cotes import *
TL = 4.0 * math.tan(BETA / 2); SA, CA = math.sin(math.radians(PENTE)), math.cos(math.radians(PENTE)); GR = "console_neutre"; NS = "noir_satin"; NM = "noir_mat"
M_G = cadre((0, 0, 0), EU, (0, 1, 0), (0, 0, -1)); H_G = np.linalg.inv(M_G)                 # repere droit : X droite, Y haut, Z arriere, mm


def fin_(L, k):
    """subdivise une suite de valeurs"""
    L = np.asarray(L, float); return L if k <= 1 else np.concatenate([np.linspace(a, b, k + 1)[:-1] for a, b in zip(L[:-1], L[1:])] + [L[-1:]])


def prof(w):
    """profil du couvercle : abscisse w -> (v, n), normale N, tangente T dans le repere du dessus (composantes v, n)"""
    b = BETA
    if w <= VF - TL: return (w, 0.), (0., 1.), (1., 0.)
    if w < VF + TL: f = b * (w - VF + TL) / (2 * TL); return (VF - TL + 4 * math.sin(f), 4 - 4 * math.cos(f)), (-math.sin(f), math.cos(f)), (math.cos(f), math.sin(f))
    if w <= VF + L_AVANT + 1e-6: s = w - VF; return (VF + s * math.cos(b), s * math.sin(b)), (-math.sin(b), math.cos(b)), (math.cos(b), math.sin(b))
    s = w - VF - L_AVANT; e = VF + L_AVANT * math.cos(b), L_AVANT * math.sin(b); g = math.radians(-42.1 - PENTE); return (e[0] + s * math.cos(g), e[1] + s * math.sin(g)), (-math.sin(g), math.cos(g)), (math.cos(g), math.sin(g))


V_FENTE1 = -87.6; V_FENTE0 = float(VC - RA * math.sin(math.radians(TH_F0 - PENTE)))
RANGS = [V_AR, V_FENTE1, -86.9, -85.6, -83.9, -81.6, -77, -71, -64.6, -56.2, -47.6, -39, -30.5, -21.9, -13, -4, 5, 14.5, 24, 33.5, 43, 52.5, V_FENTE0, V_AV, VF - TL, VF, VF + TL, VF + 6.5, VF + 10.7, VF + 27.0, VF + 36.3, VF + 43, VF + L_AVANT, VF + L_AVANT + 44.3]
def f_dos(v): return np.minimum(3.0, .45 * np.maximum(n_v(np.clip(v, V_AR, V_AV)), 0)) * np.clip((np.asarray(v, float) - V_AR) / 9, .25, 1) if True else 0
def r_dos(v): return np.minimum(1.6, .45 * np.maximum(n_v(np.clip(v, V_AR, V_AV)), 0))


def hw(w): return float(bord(w)[0]) if w < 60 else float(bord(60.)[0])


def colonnes(w):
    h = hw(w); g = lambda a, b, x: float(np.interp(w, a, b)) if x is None else x; K = [V_AR, -64.6, -56.2, -47.6, -39, -30.5, -21.9]
    t1, t2 = np.interp(w, [-39, -30.5, -21.9], [.33, .2, (hw(-21.9) - 95.8) / (hw(-21.9) - 74.9)]), np.interp(w, [-39, -30.5, -21.9], [.67, .68, (hw(-21.9) - 81.5) / (hw(-21.9) - 74.9)])
    if w >= -64.6: c3, c4 = -74.9, -57.9
    else: k = h - 40.9; q = hw(-64.6) - 40.9; c3, c4 = -40.9 - k * 34. / q, -40.9 - k * 17. / q
    c1, c2 = (-95.8, -81.5) if w >= -21.9 else (-h + t1 * (h + c3), -h + t2 * (h + c3)); c5 = -40.9; f = 31.7 + float(f_dos(w)) if w <= V_AV else np.interp(w, [V_AV, VF - TL], [31.7, 34.]); c6, c7, c8, c9, c10 = -f, -17.3, 0., 17.3, f
    if w >= -56.2: c12, c13, c14 = 60., 72.5, 85.5
    else: q = hw(-56.2) - 47; k = h - 47; c12, c13, c14 = 47 + k * 13 / q, 47 + k * 25.5 / q, 47 + k * 38.5 / q
    if w > VF + TL: t = min(1., (w - VF - TL) / (10.7 - TL)); c4 += t * (-62 + 57.9); c5 += t * (-49.1 + 40.9); c6 += t * (-37.6 + 34); c7 += t * (-26.1 + 17.3)
    return np.array([-h, c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, 47., c12, c13, c14, h])


def couvercle(N):
    kr, kc = (1, 1) if N == 0 else (4, 5); W = fin_(RANGS, kr); C = np.array([fin_(colonnes(w), kc) for w in W]); PR = [prof(w) for w in W]; P = np.array([[(u, p[0][0], p[0][1]) for u in c] for c, p in zip(C, PR)]); iw = lambda w: int(np.argmin(np.abs(W - w)))
    mq = np.ones((len(W) - 1, C.shape[1] - 1), bool); T = dict(volant=(1, 2, -21.9, VF + 27.0), ailerons=(3, 5, -64.6, -47.6), dos=(6, 10, V_AR, V_AV), volets=(12, 14, -56.2, 5), plume=(5, 7, VF + 10.7, VF + 36.3))
    for c0, c1, w0, w1 in T.values(): mq[iw(w0):iw(w1), c0 * kc:c1 * kc] = False
    U = C; V = np.repeat(W[:, None], C.shape[1], 1); ilot = 0.0; dess = grille(P, GR, vers=(0, 0, 1), masque=mq, uv=(U, V), ilot=ilot)
    # ---- arete arrondie et chant, de l'avant gauche a l'avant droit, sans le dos
    kf = 3 if N == 0 else 9; phis = np.linspace(0, np.pi / 2, kf + 1); per = [(i, 0, -1) for i in range(len(W) - 1, -1, -1)] + [(0, j, 0) for j in range(1, 6 * kc + 1)], [(0, j, 0) for j in range(10 * kc, C.shape[1])] + [(i, C.shape[1] - 1, 1) for i in range(1, len(W))]; out = [dess]; Yv = np.array([0, SA, CA])
    for L in per:
        G = []
        for i, j, c in L:
            p0 = P[i, j]; (v, n), nn, tt = PR[i]; nn, tt = np.array([0, *nn]), np.array([0, *tt])
            if j in (0, C.shape[1] - 1): q = bord(W[i])[1] if W[i] < 60 else np.array([1., 0.]); s = -1 if j == 0 else 1; d = np.array([s * q[0], 0, 0]) + q[1] * tt
            else: d = -tt
            d /= np.linalg.norm(d); col = [p0 + R_BORD * math.sin(f) * d - R_BORD * (1 - math.cos(f)) * nn for f in phis]; h = app(M_PONT, col[-1][None])[0]; yj = float(y_joint(h[2])); dy = min(-.3, (yj - h[1]) * MM)
            dh = d - (d @ Yv) * Yv; dh /= max(np.linalg.norm(dh), 1e-9); w1 = col[-1] + dy * Yv; col += [col[-1] + t * dy * Yv for t in (() if N == 0 else (.25, .5, .75))] + [w1 + .3 * Yv, w1 - .35 * dh - .0 * Yv, w1 - 1.6 * dh]
            G.append(col)
        G = np.array(G); out.append(grille(G, GR, loin=app(I_PONT, np.array([[0, -1.5, -119.5]]))[0], uv=uv_vraies(G)))
    # ---- chants des trous
    prf = {"volant": [(.4, 1.0)], "ailerons": [(.4, 1.3), (-10.5, 1.3), (-10.5, 18.)], "plume": [(.4, 7.)]}
    for k, bas_ in prf.items():
        c0, c1, w0, w1 = T[k]; i0, i1, j0, j1 = iw(w0), iw(w1), c0 * kc, c1 * kc; B = [(i0, j, 0, 1) for j in range(j0, j1)] + [(i, j1, -1, 0) for i in range(i0, i1)] + [(i1, j, 0, -1) for j in range(j1, j0, -1)] + [(i, j0, 1, 0) for i in range(i1, i0, -1)]; G = []
        for m, (i, j, a, b) in enumerate(B):
            if (i, j) == (i0, j0): a, b = 1, 1
            elif (i, j) == (i0, j1): a, b = -1, 1
            elif (i, j) == (i1, j1): a, b = -1, -1
            elif (i, j) == (i1, j0): a, b = 1, -1
            (_, nn, tt) = PR[i]; nn, tt = np.array([0, *nn]), np.array([0, *tt]); e = np.array([a, 0, 0]) + b * tt; pr = [(0, 0), (.12, .4), (.4, .8)] + bas_ if N == 0 and k == "ailerons" else [(0, 0), (.4, .4)] + bas_ if N == 0 else [(0, 0), (.05, .15), (.16, .28), (.28, .36), (.4, .4)] + bas_; e2 = np.array([e[0], *(e[1:] * .19)]); G.append([P[i, j] + x * (e if x > -5 else e2) - z * nn for x, z in pr])
        G = np.array(G); nh = len(pr) - len(bas_) + (0 if k == "plume" else 0); w = grille(G, NM, fi=True, fins=lambda i, j, n_=nh: GR if j < n_ - 1 else NM); s_ = sum(float(np.cross(G[q, 1] - G[q, 0], G[(q + 1) % len(G), 1] - G[q, 0]) @ np.array([0, *PR[B[q][0]][1]])) for q in range(len(G)))
        if s_ < 0: w.retourne()
        out.append(w)
        if k != "volant": out.append(disque(G[:, -1], NM, (0, 0, 1) if k == "ailerons" else (0, -math.sin(BETA), math.cos(BETA))))
        else:                                           # carter noir autour du volant : deux joues et un pourtour rond, sous la tole
            o_ = app(I_PONT, PV[None])[0]; n0, n1 = j1 - j0, i1 - i0; L = G[:, -1]; g_ = [L[(n0 + i) % len(L)] for i in range(n1 + 1)]; d_ = [L[(2 * n0 + n1 + i) % len(L)] for i in range(n1 + 1)]                     # bord droit (u max) de l'arriere vers l'avant ; bord gauche de l'avant vers l'arriere
            a0_, a1_ = [math.atan2(p[2] - o_[2], p[1] - o_[1]) for p in (g_[-1], g_[0])]; a1_ = a1_ if a1_ > a0_ else a1_ + 2 * np.pi; t_ = np.linspace(a0_, a1_ - 2 * np.pi, 26 if N == 0 else 90); R_C = 109.5; arcs = {}
            zc_ = np.c_[o_[1] + R_C * np.cos(t_), o_[2] + R_C * np.sin(t_)]; sb_, cb_ = math.sin(BETA), math.cos(BETA); prof_ = np.minimum(zc_[:, 1], -(zc_[:, 0] - VF) * sb_ + zc_[:, 1] * cb_)                         # profondeur sous la tole : le carter ne ressort ni du dessus ni du pan avant
            t_ = np.linspace(*t_[[np.nonzero(prof_ < -1.3)[0][0], np.nonzero(prof_ < -1.3)[0][-1]]], len(t_))
            for sg_, bo in ((1, g_), (-1, d_[::-1])):
                u_ = bo[0][0]; ar_ = np.array([(u_, o_[1] + R_C * math.cos(t), o_[2] + R_C * math.sin(t)) for t in t_]); arcs[sg_] = ar_; pl_ = np.vstack([np.array(bo)[:, 1:], ar_[:, 1:]]); out.append(region(pl_, [], lambda q, u=u_: np.c_[np.full(len(q), u), q], NM, (-sg_, 0, 0)))
            tour_ = {s: np.vstack([[b_[-1]], arcs[s], [b_[0]]]) for s, b_ in ((1, g_), (-1, d_[::-1]))}; out.append(grille(np.stack([tour_[1], tour_[-1]]), NM, loin=(0, 1e3, 0) if False else None)); m_ = out[-1]; s_ = sum(float(np.cross(m_.v[q[1]] - m_.v[q[0]], m_.v[q[2]] - m_.v[q[0]]) @ (np.array([m_.v[q[0]][0], o_[1], o_[2]]) - m_.v[list(q)].mean(0))) for q in m_.f); out[-1] = m_.retourne() if s_ < 0 else m_
    # ---- porte des volets
    i0, i1, j0, j1 = iw(-56.2), iw(5), 12 * kc, 14 * kc; B = [P[i0, j][:2] for j in range(j0, j1)] + [P[i, j1][:2] for i in range(i0, i1)] + [P[i1, j][:2] for j in range(j1, j0, -1)] + [P[i, j0][:2] for i in range(i1, i0, -1)]; g = coins(PORTE, R_PORTE, 5 if N == 0 else 10); g = g[np.r_[True, np.linalg.norm(np.diff(g, axis=0), axis=1) > 1e-3]]; g = dens(g, 6.0 if N == 0 else 1.5); ge = rentre(g, -.35)
    out.append(region(B, [ge], lambda q: np.c_[q, np.zeros(len(q))], GR, (0, 0, 1), pas=9.0 if N == 0 else 3.0, uv=lambda q: q, ilot=ilot))
    out.append(puits(ge, [(0, 0), (.35, -.35), (.35, -3.0)] if N == 0 else [(0, 0), (.1, -.04), (.25, -.15), (.35, -.35), (.35, -1.5), (.35, -3.0)], NS)); gi = rentre(g, .9); out.append(puits(gi, [(-.9, -3.0), (0, -3.0), (0, -3.3)], "fente_noire")); out.append(puits(gi, [(0, -3.3), (0, -6.0)], "fente_noire")); out.append(puits(np.array([(61.5, -73.), (81., -73.), (87.5, -60.), (87.5, 3.), (61.5, 3.)]), [(0, -6.02), (0, -25.)], NM, NM))        # tole verte de la porte, puis logement noir ou passe le secteur du levier
    return {"CONSOLE_DESSUS": (somme(out), M_PONT)}


def larg(v):
    """demi-largeur de la fente a l'abscisse v (coins arriere arrondis)"""
    e = RA * math.radians(TH_F1 - float(th_v(v))); return LFENTE if e >= R_F else LFENTE - (R_F - math.sqrt(max(0., R_F ** 2 - (R_F - max(e, 0)) ** 2)))
def D_LEV(u, l=LFENTE):
    """profondeur (mm sous le dessus du dos) des levres de toile fixes, a la distance u du milieu"""
    u = np.abs(np.asarray(u, float)); c = 8.8; d = np.where(u < c, 3.2 + 3.0 * np.clip((c - u) / (c - .5), 0, 1) ** 2.1, 3.2 + 2.8 * np.clip((u - c) / (LFENTE - c), 0, 1) ** 2.2); return d
U_LEV = [1., .84, .67, .51, .37, .24, .13, .03]


def dos(N):
    """dos d'ane de la manette : flancs, dessus en arc, fente"""
    kr = 1 if N == 0 else 4; W = fin_([w for w in RANGS if w <= V_AV + 1e-6], kr); W = W[::-1]; out = []; nf, nr, nm = (2, 2, 1) if N == 0 else (6, 6, 6)                 # de l'avant vers l'arriere
    def section(sg, v):
        n = float(n_v(v)); f, r = float(f_dos(v)), float(r_dos(v)); s = [(LDOS + f - f * math.sin(a), f - f * math.cos(a)) for a in np.linspace(0, np.pi / 2, nf + 1)]; z0, z1 = f, max(f, n - r); s += [(LDOS, z0 + (z1 - z0) * k / (nm + 1)) for k in range(1, nm + 1)] + [(LDOS - r + r * math.cos(a), z1 + (n - z1) * math.sin(a)) for a in np.linspace(0, np.pi / 2, nr + 1)]; return [(sg * u, v, z) for u, z in s]
    nk = nf + 1 + nm + nr + 1; rc = 2.2; n_e = float(n_v(V_AR)); nw = n_e - 1.7; vw = lambda n: -92. + (n + 3) * math.tan(math.radians(PENTE))
    def arriere(u):
        """colonne de la face arriere"""
        L = []
        for k in range(nk):
            if k < nf + 1 + nm + 1: n = -3 + (nw + 3) * k / (nf + 1 + nm); L.append((u, vw(n), n))
            else: a = np.pi / 2 * (k - (nf + 1 + nm)) / nr; L.append((u, vw(nw) + (V_AR - vw(nw)) * (1 - math.cos(a)), nw + (n_e - nw) * math.sin(a)))
        return L
    def coin(sg, t):
        a = np.array(section(sg, V_AR)); b = np.array(arriere(sg * (LDOS - rc))); o = []; th = t * np.pi / 2
        for k in range(nk): p, q = a[k], b[k]; o.append((q[0] + (p[0] - q[0]) * math.cos(th), p[1] + (q[1] - p[1]) * math.sin(th), p[2] * math.cos(th) ** 2 + q[2] * math.sin(th) ** 2))
        v = o[0][1]; s_ = np.clip((V_AR - v) / 3.0, 0, 1); o[0] = (o[0][0], v, -3 * (1 - math.sqrt(max(0, 1 - s_ ** 2)))); return o       # pied : suit l'arrondi arriere du dessus
    ka = 2 if N == 0 else 6; tr = np.linspace(0, 1, ka + 1)[1:-1]; ux = np.linspace(-(LDOS - rc), LDOS - rc, 7 if N == 0 else 41); cg, cd = [coin(-1, t) for t in tr], [coin(1, t) for t in tr[::-1]]
    S = [section(-1, v) for v in W] + cg + [arriere(u) for u in ux] + cd + [section(1, v) for v in W[::-1]]; out.append(grille(np.array(S), GR, loin=(0, -20, -400), uv=uv_vraies(S)))
    # ---- chant arriere du couvercle sous le dos, et petits raccords des pieds
    Yv = np.array([0, SA, CA]); kf = 3 if N == 0 else 9; ph = np.linspace(0, np.pi / 2, kf + 1); uf = LDOS + float(f_dos(V_AR)); h0 = app(M_PONT, np.array([[0, -92., -3.]]))[0]; dy = min(-.3, (float(y_joint(h0[2])) - h0[1]) * MM); dh = np.array([0, -1., 0]); dh -= (dh @ Yv) * Yv; dh /= np.linalg.norm(dh)
    def bas(u): p0 = np.array([u, -92., -3.]); w1 = p0 + dy * Yv; return [p0] + [p0 + t * dy * Yv for t in (() if N == 0 else (.25, .5, .75))] + [w1 + .3 * Yv, w1 - .35 * dh, w1 - 1.6 * dh]
    out.append(grille(np.array([bas(u) for u in [-uf, *ux, uf]]), GR, loin=app(I_PONT, np.array([[0, -1.5, -119.5]]))[0]))
    for sg, C in ((-1, cg), (1, cd[::-1])):
        A = [np.array([sg * uf, V_AR - R_BORD * math.sin(f), -R_BORD * (1 - math.cos(f))]) for f in ph]; B = [A[0]] + [np.array(c[0]) for c in C] + [np.array([sg * (LDOS - rc), -92., -3.])]; Lb = cum(np.array(B)); q = np.linspace(0, 1, len(A)); B2 = [np.array([np.interp(t, Lb / Lb[-1], np.array(B)[:, i]) for i in range(3)]) for t in q]
        if N == 0:
            L = A + B[::-1][:-1]; from_ = Piece(); T = []; ia, ib = list(range(len(A))), [0] + list(range(len(L) - 1, len(A) - 1, -1)); i = j = 0                                         # eventail entre les deux courbes
            while i < len(ia) - 1 or j < len(ib) - 1:
                if j == len(ib) - 1 or (i < len(ia) - 1 and i / (len(ia) - 1) <= j / (len(ib) - 1)): t = (ia[i], ia[i + 1], ib[j]); i += 1
                else: t = (ia[i], ib[j + 1], ib[j]); j += 1
                if len(set(t)) == 3: T.append(t)
            V = np.array(L); dec = 700.0; UV = [[(V[i][0] + dec, V[i][2] + V[i][1]) for i in t] for t in T]; q_ = sum(np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]]) for t in T); T = T if q_ @ np.array([0, -1, 1.]) > 0 else [t[::-1] for t in T]; UV = [[(V[i][0] + dec, (V[i][2] + V[i][1]) / math.sqrt(2)) for i in t] for t in T]; out.append(from_.ajoute(V, T, UV, GR))
        else: out.append(grille(np.array([[a + (b - a) * t for t in np.linspace(0, 1, 5)] for a, b in zip(A, B2)]), GR, vers=(0, -1, 1)))
    # ---- dessus
    kb = 1 if N == 0 else 6; C = []
    for v in W: l = larg(v) + .5; b = LDOS - float(r_dos(v)); C.append(fin_([-b, -(b + l) / 2, -l, -l / 3, l / 3, l, (b + l) / 2, b], kb))
    C = np.array(C); P = np.array([[(u, v, float(n_v(v))) for u in c] for c, v in zip(C, W)]); iw = lambda w: int(np.argmin(np.abs(W - w))); mq = np.ones((len(W) - 1, C.shape[1] - 1), bool); i0, i1 = iw(V_FENTE0), iw(V_FENTE1); mq[i0:i1, 2 * kb:5 * kb] = False; S_ = RA * np.radians(th_v(W)); out.append(grille(P, GR, vers=(0, 0, 1), masque=mq, uv=(C, np.repeat(-S_[:, None], C.shape[1], 1))))
    ce = np.array([0, VC, NC]); j0, j1 = 2 * kb, 5 * kb; B = [(i0, j, 0, 1) for j in range(j1, j0, -1)] + [(i, j0, 1, 0) for i in range(i0, i1)] + [(i1, j, 0, -1) for j in range(j0, j1)] + [(i, j1, -1, 0) for i in range(i1, i0, -1)]; G = []
    for i, j, a, b in B:
        p = P[i, j]; r = p - ce; r[0] = 0; r /= np.linalg.norm(r); t = np.cross((1, 0, 0), r); t = t if t[1] < 0 else -t                                                               # t : vers l'arriere le long de l'arc
        e = np.array([-np.sign(p[0]), 0, 0]) * .5 if abs(p[0]) > 1 and b == 0 else np.zeros(3)
        if b: e = b * .5 * t + (np.array([-np.sign(p[0]) * .5, 0, 0]) if j in (j0, j1) else 0)
        elif i in (i0,): e = e + .5 * t
        elif i == i1: e = e - .5 * t
        pr = [(0, 0), (.3, .15), (1, .7), (1, 7.0)] if N == 0 else [(0, 0), (.15, .03), (.4, .15), (.7, .35), (.9, .55), (1, .8), (1, 3), (1, 7.0)]; G.append([p + x * e - z * r for x, z in pr])
    G = np.array(G); w = grille(G, GR, fi=True); k_ = 0.
    for f in w.f: q = np.cross(w.v[f[1]] - w.v[f[0]], w.v[f[2]] - w.v[f[0]]); k_ += q[0] * w.v[list(f)].mean(0)[0]
    out.append(w.retourne() if k_ > 0 else w)
    # ---- levres de toile : deux coussins bombes et une fente au milieu
    ku = 1 if N == 0 else 5; Wl = W[i0:i1 + 1]; uu = fin_(U_LEV, ku)
    for sg in (-1, 1):
        G = []
        for v in Wl: l = larg(v); th = math.radians(float(th_v(v)) - PENTE); c = [(x * l, RA - float(D_LEV(x * l))) for x in uu]; c += [(uu[-1] * l, RA - 11.), (0., RA - 11.)]; G.append([(sg * u, VC - r * math.sin(th), NC + r * math.cos(th)) for u, r in c])
        out.append(grille(np.array(G), "toile", vers=(0, 0, 1)))
    return {"CONSOLE_DOS": (somme(out), M_PONT)}


# ------------------------------------------------------------------ caisse
X_K = 77.0; D_K = 36.0; X_P = 60.0; D_C = 120.0                               # arete arriere (relevee sur E et sur la figure 7.5.2) ; hauteur du raccord sous le couvercle
def tour_caisse(N):
    """stations d'un demi-tour, de l'avant du flanc au milieu arriere : haut (x, a), bas (x, a), normale (x, a), poids e (0 : regle ; 1 : ramene vite au plan arriere)"""
    k = 1 if N == 0 else 4; at = fin_([-109.1, -111.4, -113.2, -114.44, -115.6, -116.6635, -118.6, -120.31], k); ab = np.interp(at, [-120.31, -115.6, -109.1], [-122.6, -116.4, -109.8]); G = [((101.6, a), (104.1, b), (1., 0.), 0.) for a, b in zip(at, ab)]
    m = (CD[:, 1] < -8) & (CD[:, 0] > X_K - .2); L = cum(CD[m]); d = np.linspace(0, L[-1], (14 if N == 0 else 44) + 1)[1:]; I = lambda A: np.interp(d, L, A[m]); cu, cv, nu, nv = I(CD[:, 0]), I(CD[:, 1]), I(ND[:, 0]), I(ND[:, 1])
    q = np.array([(104.1, -122.6), (103.6, -123.12), (X_K, -124.28), (X_K - 8, -124.28)]); q[:, 1] *= MM; bb = np.vstack([q[:1], coins(q, [0, 6., 5., 0], 4 if N == 0 else 12)[1:-1]]); bb = np.vstack([bb[:1], bb[1:]]); Lb = cum(bb); bb = bb / [1, MM]; t = np.linspace(0, 1, len(d) + 1)[1:]
    # on garde les points des arrondis : la derniere station tombe au bout de l'arrondi arriere
    bx, ba = np.interp(t * Lb[-1], Lb, bb[:, 0]), np.interp(t * Lb[-1], Lb, bb[:, 1]); s = t; e = np.clip((s - .72) / .28, 0, 1) ** 2 * (3 - 2 * np.clip((s - .72) / .28, 0, 1)); G += [((u + n, -120 + (v + z) * CA / MM), (x, a), (n, z), w) for u, v, n, z, x, a, w in zip(cu, cv, nu, nv, bx, ba, e)]; nk = len(G)
    m = (CD[:, 1] < -60) & (CD[:, 0] <= X_K); o = np.argsort(CD[m][:, 0]); f = lambda A, u: float(np.interp(u, CD[m][o, 0], A[m][o])); x1 = bx[-1]
    for u in (np.r_[72., 67., 63.5, 60., 55., 50., np.linspace(50, 0, 5)[1:]] if N == 0 else np.r_[np.linspace(x1, 60, 8)[1:], np.linspace(60, 50, 6)[1:], np.linspace(50, 0, 26)[1:]]):
        ut = 50 + (u - 50) * (X_K - 50) / (x1 - 50) if u > 50 else u; n = f(ND[:, 0], ut), f(ND[:, 1], ut); G.append(((ut + n[0], -120 + (f(CD[:, 1], ut) + n[1]) * CA / MM), (u, -124.28), n, 1.))
        if abs(u - X_P) < 1e-6: nk = len(G)
    return G, nk


def caisse(N):
    D_, nk = tour_caisse(N); G = [((-t[0], t[1]), (-b[0], b[1]), (-n[0], n[1]), e) for t, b, n, e in D_] + D_[::-1][1:]; ig, id_ = nk - 1, len(G) - nk; H = []; bour = [(-3.2, 2.5), (-3.2, -1.), (-1.0, -.15), (-.25, -.45), (0, -1.6)] if N == 0 else [(-3.2, 2.5), (-3.2, -1.), (-2.2, -.7), (-1.7, -.4), (-1.3, -.15), (-.9, 0), (-.5, -.1), (-.2, -.45), (-.04, -.95), (0, -1.6)]; RB = 5.0; rou = np.linspace(0, np.pi / 2, 5 if N == 0 else 8); dd = [9., 20., 28., D_K] if N == 0 else np.linspace(3.5, D_K, 12); fr = [.08, .17, .27, .39, .52, .76, 1.] if N == 0 else np.linspace(0, 1, 27)[1:]
    for (tx, ta), (bx, ba), (nx, na), e in G:
        yh = min(float(y_joint(ta)), 2.93 - .34 * (ta + 114.44)); yb = float(y_bas(ba)) + RB / MM; c = [(tx + d * nx, yh * MM + z, -(ta * MM + d * na)) for d, z in bour]; h = (yh - yb) * MM; ds = [1.6] + list(dd) + [D_K + (h - D_K) * f for f in fr]
        for d in ds[1:]:
            q = (d - 1.6) / (h - 1.6); y = yh - d / MM; Dc = D_K + (D_C - D_K) * float(np.clip((abs(bx) - X_P) / (X_K - X_P), 0, 1)) ** .7; W = 1 - (1 - min(1., (d - 1.6) / (Dc - 1.6))) ** (2 - .7 * (Dc - D_K) / (D_C - D_K)); ap = ba + float(a_face(y)) - float(a_face(yb)) if e > 0 else ba; P0 = np.array([tx + (bx - tx) * q, ta + (ba - ta) * q]); P1 = np.array([tx + (bx - tx) * W, ta + (ap - ta) * W]); p = P0 * (1 - e) + P1 * e; c.append((p[0], y * MM, -p[1] * MM))
        z1 = c[-1]; c += [(z1[0] - RB * (1 - math.cos(a)) * nx, yb * MM - RB * math.sin(a), z1[2] + RB * (1 - math.cos(a)) * na) for a in rou[1:]]; c.append((bx - 24 * nx, yb * MM - RB + 2, z1[2] + 24 * na)); H.append(c)
    P = np.array(H); nb = len(bour); jh, jb = nb - 1 + len(dd), nb - 1 + len(dd) + len(fr); mq = np.ones((len(G) - 1, P.shape[1] - 1), bool); mq[ig:id_, jh:jb] = False; 
    # texture deroulee aux longueurs vraies : a chaque hauteur, distance horizontale depuis le milieu arriere ; dans l'autre sens, hauteur vraie, et longueur du profil dans les arrondis
    im, jm = len(G) // 2, nb - 1 + len(dd); Wt = np.zeros(P.shape[:2]); Wt[1:] = np.cumsum(np.hypot(*np.moveaxis(np.diff(P, axis=0)[..., [0, 2]], 2, 0)), 0); Wt = Wt - Wt[im]; Nh = np.array([(g[2][0], 0, -g[2][1]) for g in G]); dP = np.diff(P, axis=1); Ut = np.zeros(P.shape[:2]); Ut[:, 1:] = np.cumsum(np.hypot(dP[..., 1], (dP * Nh[:, None]).sum(-1)), 1); Ut = Ut - Ut[:, jm:jm + 1] - P[:, jm:jm + 1, 1]; out = [grille(P, "simili", loin=(0, -60, 120 * MM), masque=mq, uv=uv_rigides(P, Ut, Wt, mq))]
    # ---- face arriere, avec le trou du selecteur et la trappe
    B = [P[i, jh] for i in range(ig, id_)] + [P[id_, j] for j in range(jh, jb)] + [P[i, jb] for i in range(id_, ig, -1)] + [P[ig, j] for j in range(jb, jh, -1)]; TF = I_FACE @ M_G; b2 = app(TF, np.array(B)); ns = 48 if N == 0 else 180; tr = trappe_contour(1.4, 1 if N == 0 else 4); tr = dens(tr, 16. if N == 0 else 3.); z = b2[:, 2]
    def pose(q):                                      # suit exactement le bord, plan ailleurs
        q = np.asarray(q); d = np.linalg.norm(q[:, None] - b2[None, :, :2], axis=2); i = d.argmin(1); return np.c_[q, np.where(d.min(1) < 1e-6, z[i], 0.)]
    SA = "simili_avant"; f = region(b2[:, :2], [cercle(R_SEL + 1., ns), tr], pose, SA, (0, 0, 1), pas=17. if N == 0 else 6.); f = f + grille(np.stack([leve(cercle(r, ns), h) for r, h in ([(R_SEL + 1., 0), (R_SEL - .2, -.45), (R_SEL - .8, -2.2)] if N == 0 else [(R_SEL + 1 - 1.8 * math.sin(a), -1.8 * (1 - math.cos(a))) for a in np.linspace(0, np.pi / 2, 9)] + [(R_SEL - .8, -2.2)])]), SA, vers=(0, 0, 1), fj=True)
    # bague du selecteur, inscriptions en decalcomanie ; fond noir derriere le bouton
    f = f + tour([(R_SEL - .8, -2.2), (R_BAGUE + .2, -2.2), (R_BAGUE + .2, -.6), (R_BAGUE - .5, 0.), (R_BOUTON + 1.6, 0.), (R_BOUTON + 1.1, -.4), (R_BOUTON + 1.1, -12.)] if N == 0 else [(R_SEL - .8, -2.2), (R_BAGUE + .2, -2.2), (R_BAGUE + .2, -.6), (R_BAGUE + .13, -.33), (R_BAGUE - .07, -.13), (R_BAGUE - .5, 0.), (R_BOUTON + 1.6, 0.), (R_BOUTON + 1.25, -.1), (R_BOUTON + 1.1, -.4), (R_BOUTON + 1.1, -12.)], ns, "noir_brillant", haut=False) + tour([(R_BOUTON + 1.1, -12.), (6., -12.)], ns, NM)
    # trappe sous le selecteur : meme matiere, coins coupes, joint noir
    f = f + puits(tr, [(0, 0), (.25, -.3), (.25, -2.0)], NM, NM); te = trappe_contour(0., 1 if N == 0 else 4); te = dens(te, 16. if N == 0 else 3.); f = f + pile(te, [(0, -1.9), (0, .1), (.35, .45)] if N == 0 else [(0, -1.9), (0, 0), (.05, .2), (.17, .36), (.35, .45)], SA); out.append(f.T(np.linalg.inv(M_G) @ M_FACE))
    # ---- plafond noir a l'avant, sous la planche : il se voit par l'arche des pieds (photo E)
    m_ = [i for i in range(len(G)) if i < len(G) // 2 and G[i][0][1] > -114.6]; out.append(grille(np.array([[P[i, 0], P[len(G) - 1 - i, 0]] for i in m_]), NM, vers=(0, 1, 0)))
    if N == 1:                                       # couture du bas de la gaine, relevee sur E : points tous les 3,4 mm, dans l'arrondi
        jr = jb + 4; k_ = [i for i in range(len(G)) if G[i][1][1] < -114.9]; L_ = P[k_, jr]; nn = np.array([(G[i][2][0], -1., -G[i][2][1]) for i in k_]); nn /= np.linalg.norm(nn, axis=1)[:, None]; l_ = cum(L_); f_ = lambda x, A: np.array([np.interp(x, l_, A[:, c]) for c in range(3)])
        for x in np.arange(4., l_[-1] - 4., 3.4):
            a, b, n_ = f_(x - 1.3, L_), f_(x + 1.3, L_), f_(x, nn); n_ /= np.linalg.norm(n_); lat = np.cross(b - a, n_); lat /= np.linalg.norm(lat); t = np.linspace(0, 1, 7); C = a + (b - a) * t[:, None] + (np.sin(np.pi * t) * .42 - .12)[:, None] * n_ + ((t - .5) * .7)[:, None] * lat; out.append(tube(C, [.16, .32, .40, .42, .40, .32, .16], 6, "fil_gris"))
    # ---- devant (cache) et pied
    a = P[0, nb - 1:-1]; b = P[-1, nb - 1:-1]; out.append(grille(np.stack([a, b]), NM, vers=(0, 0, -1)))
    sous = P[:, -1]; Z = lambda y: -(-115.5 + (y / MM + 15.6) * (-120.0 + 115.5) / (-8. + 15.6)) * MM; n = len(sous); L = cum(sous); t = L / L[-1]; X1 = 83.8; za = 110. * MM
    def boucle(y):
        z = Z(y); q = coins([(-X1, za - 0), (-X1, z), (X1, z), (X1, za)], [0, 14., 14., 0], 4 if N == 0 else 8); d = cum(q); t_ = t.copy(); c_ = (len(q) - 2) // 2
        for k in ((1, 1 + c_) if N == 0 else ()): m_ = int(np.abs(t - d[k + (c_ - 1) // 2] / d[-1]).argmin()); t_[m_ - 2:m_ + 3] = d[k:k + 5] / d[-1]          # cinq stations sur chaque arrondi : le coin n'est plus coupe
        t_ = np.sort(t_)
        return np.stack([np.interp(t_ * d[-1], d, q[:, 0]), np.full(n, y), np.interp(t_ * d[-1], d, q[:, 1])], 1)
    ys = [-9.2, -11.4, -13.6, -15.58] if N == 0 else np.linspace(-9.2, -15.58, 8); Pp = np.stack([sous] + [boucle(y * MM) for y in ys]); out.append(grille(Pp, NM, loin=(0, -11.5 * MM, 114 * MM), uv=uv_rigides(Pp, *uv_vraies(Pp))))
    return {"CONSOLE_CAISSE": (somme(out), M_G)}


TRAPPE = (0., -(5.80 - 2.76) * MM * NR_, 91.4, 28.)
def trappe_contour(d, k):
    """rectangle aux quatre coins coupes a 45 degres (figure 7.5.2), agrandi de d"""
    l, h, c, x, y = TRAPPE[2] / 2 + d, TRAPPE[3] / 2 + d, 3.0, *TRAPPE[:2]; return np.array([(x - l + c, y - h), (x + l - c, y - h), (x + l, y - h + c), (x + l, y + h - c), (x + l - c, y + h), (x - l + c, y + h), (x - l, y + h - c), (x - l, y - h + c)])


# ------------------------------------------------------------------ plancher : puits de la pompe de secours du train (figure 7.5.2)
M_SOL = cadre((0, -15.6, -120.95), EU, (0, 0, 1.), (0, 1., 0)); SOL_L, SOL_H = 2.05 * MM, 5.25 * MM                       # X droite, Y vers l'avant, Z vers le haut ; demi-largeur et demi-longueur du trou
CONT_SOL = np.array([(-46., 120.), (46., 120.), (46., 48.), (24., 30.), (24., -112.), (-24., -112.), (-24., 30.), (-46., 48.)])   # ouverture de la tole, large devant et etroite derriere ; milieu du trou en (0, 0)
def puits_sol(N):
    k = 3 if N == 0 else 10; bord_ = rect(2 * SOL_L - 1., 2 * SOL_H - 1., .8, 1 if N == 0 else 3); o = coins(CONT_SOL, [5, 5, 8, 14, 5, 5, 14, 8], k); f = puits(bord_, [(-3., -.6), (0, -.6), (0, -5.2)], NM); f = f + region(leve(bord_, 0)[:, :2], [o], lambda q: np.c_[q, np.full(len(q), -5.2)], "tole_verte", (0, 0, 1), pas=26. if N == 0 else 8.); f = f + puits(o, [(0, -5.2), (0, -6.8), (.5, -7.0), (.5, -95.), ] if N == 0 else [(0, -5.2), (0, -6.8), (.5, -7.0), (.5, -50.), (.5, -95.)], "tole_verte"); f = f + region(rentre(o, .5), [], lambda q: np.c_[q, np.full(len(q), -95.)], "tole_verte", (0, 0, 1), pas=40. if N == 0 else 10.); return {"CONSOLE_PUITS": (f, M_SOL)}


def toutes(N):
    r = {}
    for f in (couvercle, dos, caisse, puits_sol): raz(); r.update(f(N))
    return r
if __name__ == "__main__":
    for N in (0, 1):
        for k, (p, M) in toutes(N).items(): print(N, k, len(p.v), "sommets", sum(len(f) - 2 for f in p.f), "triangles", app(M, p.v).min(0).round(2), app(M, p.v).max(0).round(2))
