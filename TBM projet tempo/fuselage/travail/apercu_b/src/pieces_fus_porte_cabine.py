# -*- coding: utf-8 -*-
"""Porte de cabine du TBM 960 : porte d'une piece a charniere au toit, son encadrement fixe, le seuil et tout le mecanisme.

Tout est decrit porte FERMEE, le plus souvent dans le plan developpe de la porte : (s, e, d)
  s : abscisse le long du contour F.contour("cabine"), e : ecart hors du contour (e < 0 = cote porte), d : hauteur hors de la peau (d < 0 = dedans).
Repere au bord (bord(s, e, d)) : X le long du contour, Y = normale de la peau, Z = e, vers le cadre.
Provenance des cotes : fiche porte_cabine, photos calees (F-HAHF et N960DH ouvertes, N330KT fermee), figure 7.3.x du manuel."""
import math
import numpy as np
import cotes_fuselage as F, surface_fuselage as S, tolerie as T, formes as G, fonte as B, mouv_fus_porte_cabine as MV
from geo import Piece, somme, revolution, extrusion, cercle, boite, tige, tube, tore, rot, tra, six_pans, lisse, objet, booleen, jette
from formes import repere, bloc, rect, adouci, enveloppe, balaye

pi = math.pi
JEU = F.JEU; A0, B0, ANG = F.AXES["PORTE_CABINE"]; A0, B0 = np.array(A0), np.array(B0)
K, CB = F.contour("cabine")
Y_TAB = F.Y_TABLETTE if F.Y_TABLETTE < 10.2 else 9.4          # dessus de la tablette de la porte [M] : voyants et levier interieurs sont au-dessus d'elle sur toutes les photos
EP_TAB = .58                                                    # epaisseur du chant de la tablette [M] photo de la cabine
doux = lambda t: (lambda x: x * x * (3 - 2 * x))(np.clip(t, 0, 1))
rampe = lambda x, a, b: doux((np.asarray(x, float) - a) / (b - a))             # 0 en a, 1 en b


# ------------------------------------------------------------------ contour et reperes
def _allege(C, pas):
    g = [0]
    for i in range(1, len(C)):
        if np.linalg.norm(C[i] - C[g[-1]]) > pas: g.append(i)
    if np.linalg.norm(C[g[-1]] - C[0]) < pas * .6: g.pop()
    return C[g]


C = T.serre(_allege(CB, .52), 1.7, 3.3); W = T._dehors(C); L = T.longueur(C); LT = L[-1]
_sf = np.linspace(0, LT, 1201); _cf = T.au_long(C, _sf); _wf = np.stack([np.interp(_sf, L, np.r_[W, W[:1]][:, i]) for i in (0, 1)], 1); _wf /= np.linalg.norm(_wf, axis=1)[:, None]; _pf = K.point(_cf)
P0, N0 = K.point(C), K.normale(C)                               # points du bord sur la peau, normales
f_av, f_ar, f_ba, f_ha = [np.clip(v, 0, 1) ** 2 for v in (W[:, 1], -W[:, 1], -W[:, 0], W[:, 0])]      # part de chaque cote : avant, arriere, bas, haut
Y, A, X = P0[:, 1], P0[:, 2], P0[:, 0]


def lieu(y, cote):
    """abscisse s du bord avant ("av") ou arriere ("ar") a la hauteur y ; "ba", "ha" : du bord bas ou haut a la station a = y."""
    if cote in ("av", "ar"):
        m = np.nonzero((_pf[:, 2] > -205) if cote == "av" else (_pf[:, 2] < -230))[0]; m = m[np.abs(_wf[m, 1]) > .55]; i = m[np.argmin(np.abs(_pf[m, 1] - y))]
    else:
        m = np.nonzero(_wf[:, 0] < -.7 if cote == "ba" else _wf[:, 0] > .7)[0]; i = m[np.argmin(np.abs(_pf[m, 2] - y))]
    return float(_sf[i])


def ligne(s):
    s = np.atleast_1d(np.asarray(s, float)) % LT; c = np.stack([np.interp(s, _sf, _cf[:, i]) for i in (0, 1)], 1); w = np.stack([np.interp(s, _sf, _wf[:, i]) for i in (0, 1)], 1); return c, w / np.linalg.norm(w, axis=1)[:, None]


def pts(s, e, d):
    """points H aux coordonnees (s, e, d)."""
    c, w = ligne(s); e = np.broadcast_to(np.asarray(e, float), len(c)); return K.point(c + e[:, None] * w, np.broadcast_to(np.asarray(d, float), len(c)))


def bord(s, e, d):
    """reperes 4x4 : X le long du contour, Y normale de la peau, Z vers l'exterieur du contour (le cadre)."""
    c, w = ligne(s); n = len(c); e = np.broadcast_to(np.asarray(e, float), n); d = np.broadcast_to(np.asarray(d, float), n); q = c + e[:, None] * w; O = K.point(q, d); Ny = K.normale(q); Z = K.point(q + .05 * w, d) - O; Z -= (Z * Ny).sum(1, keepdims=True) * Ny; Z /= np.linalg.norm(Z, axis=1, keepdims=True); M = np.zeros((n, 4, 4)); M[:, :3, 0] = np.cross(Ny, Z); M[:, :3, 1] = Ny; M[:, :3, 2] = Z; M[:, :3, 3] = O; M[:, 3, 3] = 1
    return M


# table de la peau du flanc gauche : x et composantes de la normale en fonction de (y, a), pour les champs de fonderie
_ty, _ta = np.linspace(-19.5, 13.5, 67), np.linspace(-250.0, -188.0, 63); _g, _h = np.meshgrid(_ty, _ta, indexing="ij"); _TX = S.flanc(_g.ravel(), _h.ravel(), 1).reshape(*_g.shape, 3)[..., 0]
def x_peau(y, a, T_=_TX):
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); p = np.clip((y - _ty[0]) / (_ty[1] - _ty[0]), 0, len(_ty) - 1.001); q = np.clip((a - _ta[0]) / (_ta[1] - _ta[0]), 0, len(_ta) - 1.001); i, j = p.astype(int), q.astype(int); u, v = p - i, q - j
    return (T_[i, j] * (1 - u) + T_[i + 1, j] * u) * (1 - v) + (T_[i, j + 1] * (1 - u) + T_[i + 1, j + 1] * u) * v
_dx = np.gradient(_TX, _ty, axis=0); _NX = 1 / np.sqrt(1 + _dx ** 2)
n_x = lambda y, a: x_peau(y, a, _NX)
a_bord = lambda y, cote: float(pts(lieu(y, cote), 0, 0)[0, 2])


def moul(prof, fins, C_=None, W_=None, ferme=True, bouts=True):
    """Solide de section variable le long du contour : prof (n, m, 2) = (e, d) de chaque point de la section, pour chaque point du contour."""
    C_, W_ = (C, W) if C_ is None else (C_, W_); n, m = prof.shape[:2]; Q = C_[:, None, :] + prof[..., :1] * W_[:, None, :]; V = K.point(Q.reshape(-1, 2), prof[..., 1].reshape(-1)); s = T.longueur(C_, ferme); pm = prof.mean(0); pp = np.r_[pm, pm[:1]]; H = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pp, axis=0), axis=1))]; sg = float((pp[:-1, 0] * pp[1:, 1] - pp[1:, 0] * pp[:-1, 1]).sum()); Fa, U, M = [], [], []; fins = [fins] * m if isinstance(fins, str) else fins
    for i in range(n if ferme else n - 1):
        j = (i + 1) % n; b = math.floor(s[i] / 90.0) * 500.0
        for q in range(m):
            r = (q + 1) % m; f = (i * m + q, j * m + q, j * m + r, i * m + r); u = [(b + s[i], H[q]), (b + s[i + 1], H[q]), (b + s[i + 1], H[q + 1]), (b + s[i], H[q + 1])]
            if sg > 0: f, u = f[::-1], u[::-1]
            Fa.append(f); U.append(u); M.append(fins[q])
    if not ferme and bouts:
        for i, z in ((0, 1), (n - 1, -1)):
            f = [i * m + q for q in range(m)]; u = [(9000 + z * 40 + x, y) for x, y in prof[i]]
            if (z > 0) != (sg > 0): f, u = f[::-1], u[::-1]
            Fa.append(tuple(f)); U.append(u); M.append(fins[0])
    return Piece().ajoute(V, Fa, U, M)


def tete(d=.12, fin="visserie", n=10):
    """tete de vis bombee, fermee dessous (enfoncee de .02), avec son empreinte."""
    return revolution([(-.02, 0), (-.02, d), (.22 * d, d), (.50 * d, .64 * d), (.55 * d, .36 * d), (.34 * d, .28 * d), (.34 * d, 0)], n, fin, seuil=50)


def anneau(z0, z1, ri, re, n=16, fin="noir_satin"):
    """bague simple a quatre aretes."""
    return revolution([(z0, ri), (z0, re), (z1, re), (z1, ri)], n, fin, ferme=True)


def section(*P, n=None):
    """section donnee par une liste de (e, d), chaque valeur etant un nombre ou un tableau le long du contour -> (n, m, 2)."""
    n = n or len(C); return np.stack([np.stack([np.broadcast_to(np.asarray(e, float), n), np.broadcast_to(np.asarray(d, float), n)], 1) for e, d in P], 1)


def loft(sections, fin, bouts=True):
    """Solide entre des sections fermees (n, m, 3) de meme nombre de points, donnees en H ; fin : une finition ou une par segment."""
    V = np.asarray(sections, float); n, m = V.shape[:2]; fins = [fin] * m if isinstance(fin, str) else fin; H = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.concatenate([V[0], V[0][:1]]), axis=0), axis=1))]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(V.mean(1), axis=0), axis=1))]; Fa, U, M = [], [], []
    nor = np.cross(V[0] - V[0].mean(0), np.roll(V[0], -1, 0) - V[0].mean(0)).sum(0); av = V[1].mean(0) - V[0].mean(0); inv = float(nor @ av) > 0
    for i in range(n - 1):
        for q in range(m):
            r = (q + 1) % m; f = (i * m + q, (i + 1) * m + q, (i + 1) * m + r, i * m + r); u = [(s[i], H[q]), (s[i + 1], H[q]), (s[i + 1], H[q + 1]), (s[i], H[q + 1])]
            if inv: f, u = f[::-1], u[::-1]
            Fa.append(f); U.append(u); M.append(fins[q])
    if bouts:
        for i, z in ((0, True), (n - 1, False)):
            f = [i * m + q for q in range(m)]; w = V[i] - V[i].mean(0); e1 = w[0] / max(np.linalg.norm(w[0]), 1e-9); nn = np.cross(w[0], w[m // 3]); nn /= max(np.linalg.norm(nn), 1e-9); e2 = np.cross(nn, e1); u = [(500 + i * 9 + float(p @ e1), float(p @ e2)) for p in w]
            if z == inv: f, u = f[::-1], u[::-1]
            Fa.append(tuple(f[::-1])); U.append(u[::-1]); M.append(fins[0])
    return Piece().ajoute(V.reshape(-1, 3), Fa, U, M)


# ------------------------------------------------------------------ 1. la porte : tole, rebord clair, chant noir en feuillure
X_ESC = lambda y, a: F.x_escalier(y, a) + .15                   # la porte reste au-dela, entre a -199,9 et -220,3
NICHE = (-199.9, -220.3)


def _place():
    """profondeur disponible derriere la tole au droit de l'escalier releve, le long du bord bas."""
    D = np.linspace(.3, 1.6, 27); E3 = bord(L[:-1], 0, 0)[:, :3, 2]; out = np.full(len(C), 1.6)
    for i in np.nonzero((A < NICHE[0] + .5) & (A > NICHE[1] - .5) & (Y < 0))[0]:
        q = P0[i] - .45 * E3[i] - D[:, None] * N0[i]; ok = q[:, 0] > X_ESC(q[:, 1], np.clip(A[i], *NICHE[::-1])) + .03; out[i] = D[ok].max() if ok.any() else .3
    return out


PLACE = _place(); PLACE = np.minimum(PLACE, (np.roll(PLACE, 1) + PLACE + np.roll(PLACE, -1)) / 3 + .02)
_fd = np.clip(PLACE / 1.20, .3, 1.0) * (.70 - .08 * f_ba)        # hauteur du rebord clair : 0,73 po devant, derriere et en haut, 0,65 po en bas [M]
E_MUR = -1.0 * (1 - f_ba) - .42 * f_ba                          # fond de la feuillure ou passent les verins
_dav = np.clip(-(x_peau(np.clip(Y, -19, 13), A) - 24.12) / 1.02, -1.9, -1.14)                 # place de la main courante repliee : rien a x < 24 devant a = -198,6
D_MUR = np.where(Y > 10.7, -2.42, np.where(A > -205, _dav, -2.42)); D_MUR = D_MUR * (1 - f_ba) - np.minimum(1.24, PLACE - .02) * f_ba
E_DOS = -1.34 * (1 - f_ba) - .80 * f_ba
E_GARNI = -.66 * f_ha - 1.06 * f_av - 1.38 * f_ar - .5 * f_ba  # bord de la garniture de la porte


def _encoche(C1):
    """le bord haut de la tole recule devant les noeuds de la charniere, qui sont visibles du dehors."""
    m = (T._dehors(C1)[:, 0] > .8) & (C1[:, 1] < EN0) & (C1[:, 1] > EN1); i = np.nonzero(m)[0]; a = np.linspace(EN1, EN0, 14); O, t_, n, h = _coupe_axe(a); q = K.de_points(O + .28 * t_); g = [np.array([np.interp(x, C1[i, 1], C1[i, 0]), x]) for x in (EN1, EN0)]; assert np.all(np.diff(i) == 1), i
    return np.concatenate([C1[:i[0]], [g[0]], q, [g[1]], C1[i[-1] + 1:]])


def tole():
    k, C1 = F.panneau("cabine"); C1 = _encoche(C1); tr = [F.dans(k, "F3", JEU), T.decale(CUVETTE, -.14)] + [rond(y, a, R_VE) for y, a in VOY_EXT]; s = np.arange(lieu(-6, "av"), lieu(-6, "ar") + LT * (lieu(-6, "ar") < lieu(-6, "av")), 1.25); c, w = ligne(s)
    return T.tole("PC_TOLE", k, C1, trous=tr, maille=(2.2, 4.6), bord=(1.25, 3.0), aretes=[c - 1.0 * w])


def lisere():
    f = _fd; return moul(section((-.90, -.03), (-.115, -.03), (-.10, -.06), (-.10, -.31 * f), (-.15, -.37 * f), (-.10, -.43 * f), (-.10, -.67 * f), (-.15, -.73 * f), (-.10, -.79 * f), (-.10, -.98 * f), (-.15, -1.04 * f), (-.90, -1.04 * f)), "cadre_porte_gris")


def chant():
    f = _fd; h = -1.02 * f; g = -1.14 * f; m = E_MUR; d = np.minimum(D_MUR, g - .05); return moul(section((E_DOS, h), (-.20, h), (-.20, g + .03), (-.24, g), (m + .05, g), (m, g - .05 * f), (m, d + .05), (m - .05, d), (E_DOS, d)), "peinture_noire")


# ------------------------------------------------------------------ 2. l'encadrement fixe
_yp = np.clip(Y, -20, 40); HAUT_AV = f_av * rampe(Y, 11.0, 13.5) * (1 - rampe(Y, 26.5, 29.0)); HAUT_AR = np.where(A < -230, 1, 0) * rampe(Y, 3.0, 11.5) * (1 - rampe(Y, 27.0, 29.8))       # caissons moules qui cachent les verins, dans l'encadrement


def joint():
    e = .15 * f_ha; return moul(section((.36, -.065), (.03 + e, -.065), (-.055 + e, -.13), (.02 + e, -.22), (-.055 + e, -.33), (.02 + e, -.42), (-.055 + e, -.53), (.02 + e, -.62), (-.055 + e, -.73), (.02 + e, -.82), (.02 + e, -.95), (.36, -.95)), "joint_noir")


def _trajet(s0, s1, pas=1.5):
    """troncon ouvert du contour entre deux abscisses (s croissant, au besoin en passant par l'origine) : points, directions, s."""
    s1 = s1 + LT if s1 < s0 else s1; q = np.r_[L[:-1], L[:-1] + LT]; q = q[(q > s0 + .15) & (q < s1 - .15)]; s = np.r_[s0, q, s1]; c, w = ligne(s); return c, w, s % LT


def _sur(v, s): return np.interp(s, L, np.r_[v, v[:1]])          # valeur v du contour aux abscisses s


S_BAS_AV, S_BAS_AR = lieu(-16.2, "av"), lieu(-16.6, "ar")      # l'habillage descend jusqu'au seuil
S_TAB_AV, S_TAB_AR = lieu(Y_TAB, "av"), lieu(8.2, "ar")        # limite clair / fonce


def bande_noire():
    c, w, s = _trajet(S_BAS_AR, S_BAS_AV); e = _sur(.15 * f_ha, s); return moul(section((.34, -.90), (.0 + e, -.90), (-.03 + e, -.94), (-.03 + e, -1.40), (.34, -1.40), n=len(s)), "peinture_noire", c, w, False)


def habillage(haut):
    """encadrement moule : face inclinee vers la porte, caissons des verins, levre et collerette contre la garniture de cabine."""
    c, w, s = _trajet(S_TAB_AR, S_TAB_AV) if haut else (None, None, None); L_ = [(c, w, s)] if haut else [_trajet(S_BAS_AR, S_TAB_AR), _trajet(S_TAB_AV, S_BAS_AV)]; R = Piece()
    for c, w, s in L_:
        fh, fv, fr, fb = (_sur(v, s) for v in (f_ha, f_av, f_ar, f_ba)); y = _sur(Y, s); a = _sur(A, s); cv, cr = _sur(HAUT_AV, s), _sur(HAUT_AR, s); avb = np.where(a > -205, 1.0, 0.0) * (1 - rampe(y, 10.7, 11.9))
        eL = -.60 * fh - 1.02 * fv - 1.26 * fr; eL = eL * (1 - avb) + .13 * avb; eL = eL * (1 - fb) + .13 * fb; dL = -2.75 - .74 * cv - 1.95 * cr; e6 = np.minimum(-.05, -.30 * fh - .08 * (1 - fh)) * (1 - avb) + .05 * avb; e7 = np.maximum(e6 - .02, eL + .14); e7 = np.where(eL > 0, .26, np.minimum(e7, -.08)); h0 = .15 * fh
        dF = np.maximum(dL + .16, -2.68) + (-.01) * (dL > -2.80)
        P = section((1.15, -2.61), (.40, -2.61), (.20, -2.48), (.20, -1.36), (.02 + h0, -1.36), (-.03 + h0 * .6, -1.43), (e6, -2.42), (e7, dL + .16), (eL + .10, dL + .16), (eL + .10, dF), (eL, dF), (eL, dL + .08), (eL + .10, dL), (np.maximum(.25, eL + .2), dL), (1.09, -2.75), (1.15, -2.69), n=len(s)); R = R + moul(P, "garniture_claire" if haut else "garniture_noire", c, w, False)
    return lisse(R, 40)


# ------------------------------------------------------------------ 3. charniere a piano, baguette, gouttiere
AXE = lambda a: A0 + (B0 - A0) * ((np.asarray(a, float) - A0[2]) / (B0[2] - A0[2]))[..., None]
EN0, EN1 = -198.85, -238.65                                     # echancrure de la tole
CH0, CH1, N_NOEUDS, R_NOEUD = -199.90, -237.60, 32, .17         # noeuds de la charniere : pas 1,18 po


def _coupe_axe(a):
    """section au droit de l'axe : point de l'axe, t (vers l'exterieur, le long de la peau), n (normale), hauteur de l'axe au-dessus de la peau."""
    a = np.atleast_1d(np.asarray(a, float)); O = AXE(a); th = S.theta_x(O[:, 0], a); Q = S.point(th, a); N = S.normale(th, a); h = ((O - Q) * N).sum(1); u = B0 - A0; u = u / np.linalg.norm(u); t = np.cross(N, u); t /= np.linalg.norm(t, axis=1)[:, None]; t *= np.sign(t[:, :1]); n = np.cross(u, t); n *= np.sign((n * N).sum(1, keepdims=True)); return O, t, n, h


def _carte_axe(a, dt):
    """points (u, a) de la peau a la distance dt de l'axe (dt > 0 : cote porte)."""
    O, t, n, h = _coupe_axe(a); return K.de_points(O + np.broadcast_to(np.asarray(dt, float), len(O))[:, None] * t - h[:, None] * n)


def noeuds(mobile):
    p = (CH0 - CH1) / N_NOEUDS; R = Piece(); r = R_NOEUD; sg = 1 if mobile else -1; g = np.radians(np.linspace(-105, 105, 9)); k = [i for i in range(N_NOEUDS) if (i % 2 == 1) == mobile]; ac = np.array([CH0 - p * (i + .5) for i in k]); O, t, n, h = _coupe_axe(ac); u = (A0 - B0) / np.linalg.norm(A0 - B0)
    for j in range(len(k)):
        q = np.stack([-sg * r * np.cos(g), r * np.sin(g)], 1); q = q if sg < 0 else q; hp = -h[j]                      # demi-cercle du cote oppose a la feuille
        c = np.concatenate([q, [(sg * .30, max(hp + .10, r * .55)), (sg * .60, hp + .085), (sg * .60, hp - .02), (sg * .28, min(hp - .03, -r * .4))]]); l = p / 2 - .014
        R = R + loft([O[j] + z * u + c[:, :1] * t[j] + c[:, 1:] * n[j] for z in (-l, l)], "fuselage_ext")
    return R


def baguette():
    """baguette fixe : bande rapportee sur le toit, queues pointues aux deux bouts."""
    a = np.concatenate([[-192.94, -194.6, -196.6], np.linspace(-198.7, -238.8, 13), [-240.2, -241.6, -242.87]]); lo = np.interp(a, [-242.87, -238.8, -198.7, -192.94], [-.72, -1.08, -1.08, -.50]); hi = np.interp(a, [-242.87, -238.8, -198.7, -192.94], [-.64, -.13, -.13, -.42]); C1 = np.concatenate([_carte_axe(a, lo), _carte_axe(a, hi)[::-1]]); return T.tole("PC_BAGUETTE", K, C1, d0=-.03, d1=.075, maille=(1.2, 3.4), bord=(1.0, 3.2), biseau=.03, fin_dos="fuselage_ext")


def feuille():
    """feuille mobile de la charniere, sur la tole de la porte."""
    a = np.linspace(EN0 - .12, EN1 + .12, 13); C1 = np.concatenate([_carte_axe(a, .24), _carte_axe(a, .98)[::-1]]); return T.tole("PC_FEUILLE", K, C1, d0=-.09, d1=.055, maille=(1.2, 3.4), bord=(1.0, 3.2), biseau=.025, fin_dos="fuselage_ext")


def embouts():
    """blocs d'arret aux deux bouts de la charniere."""
    R = Piece(); u = (A0 - B0) / np.linalg.norm(A0 - B0)
    for a0, a1 in ((EN0 - .07, CH0 + .02), (CH1 - .02, EN1 + .07)):
        O, t, n, h = _coupe_axe([a0, a1]); s = [(-.62, -.02), (-.62, .06), (-.20, .16), (-.08, .21), (.10, .21), (.19, .12), (.19, -.10), (.10, -.19), (-.2, -.19)]; R = R + loft([O[j] + np.array([[x * z, 0] for x, _ in s])[:, :1] * t[j] + np.array([[0, (y if y < 0 else y + max(-h[j], 0) * .6) * (z if j else 1)] for _, y in s])[:, 1:] * n[j] for j, z in ((0, 1), (1, 1))], "fuselage_ext")
    return R


def rivets_baguette():
    a = np.arange(-194.4, -241.8, -.68); q = _carte_axe(a, np.interp(a, [-242.87, -238.8, -198.7, -192.94], [-.69, -.74, -.74, -.47])); return T.seme(revolution([(-.02, .095), (.022, .095), (.050, .062), (.062, 0)], 6, "visserie", seuil=70), T.reperes(K, q, .072))


def gouttiere():
    c, w, s = _trajet(lieu(-236.8, "ha"), lieu(-199.3, "ha")); p = moul(section((.2, -1.235), (-.17, -1.235), (-.17, -1.185), (-.235, -1.185), (-.25, -1.20), (-.25, -1.31), (.2, -1.31), n=len(s)), "peinture_noire", c, w, False)
    # deux pattes au tiers et aux deux tiers : l'avant en crochet, l'arriere arrondie avec sa vis
    for a, q in ((-212.2, [(.30, .02), (.18, -.40), (.10, -.80), (-.02, -1.02), (-.22, -.92), (-.34, -.55), (-.34, .02)]), (-226.2, [(-.26, .02), (-.26, -.62), (-.16, -.86), (0, -.93), (.16, -.86), (.26, -.62), (.26, .02)])):
        th = math.radians(20); M_ = bord(lieu(a, "ha"), -.15, -1.27)[0] @ repere((0, 0, 0), (0, math.sin(th), -math.cos(th)), (-1, 0, 0)); p = p + bloc(adouci(q, .07), -.05, .05, .02, "peinture_noire").T(M_)
        if a < -220: p = p + tete(.12, "visserie", 10).T(M_ @ tra(0, -.62, .05))
    return p


# ------------------------------------------------------------------ 4. seuil, gaches
Y_SEUIL, Y_PL = -17.0, F.PLANCHER
AS0, AS1 = -197.55, -239.45                                     # etendue du seuil
CROCHETS = [(21.0, -207.7), (19.35, -221.7), (17.7, -232.8)]     # milieu des trois crochets (x, a), releves sur F-HAHF et N960DH a y = -16,2 [M]
DX_AXE, DY_AXE, Y_GACHE = 1.05, .42, -16.35                      # axe des crochets par rapport a l'axe des gaches
_v = np.array([CROCHETS[0][0] - CROCHETS[2][0], 0, CROCHETS[0][1] - CROCHETS[2][1]]); _v /= np.linalg.norm(_v)
def x_gache(a): return np.interp(a, [q[1] for q in CROCHETS[::-1]], [q[0] - .1 for q in CROCHETS[::-1]])
def rep_gache(a): return repere((float(x_gache(a)), Y_GACHE, a), _v, np.cross((0, 1, 0), _v))                      # Z vers le nez le long du bord, X vers l'exterieur, Y en haut
def x_contremarche(a): return np.interp(a, [-239.5, -232.8, -221.7, -212.0], [15.45, 15.95, 17.55, 18.55])          # sous le plancher a l'arriere, pour laisser passer les crochets


def _bord_seuil(a):
    """x du bord exterieur du seuil (derriere le joint) et hauteur a ne pas depasser sous la porte."""
    am = np.linspace(-200.2, -233.6, 8); s = [lieu(v, "ba") for v in am]; q = pts(s, .02, -.955); r = pts(s, -.10, -1.04); return x_peau(Y_SEUIL, a) + np.interp(a, am[::-1], (q[:, 0] - x_peau(Y_SEUIL, am))[::-1]), np.minimum(-16.93, np.interp(a, am[::-1], r[::-1, 1]) - .09)


def seuil():
    a = np.linspace(AS0, AS1, 14); xo, yt = _bord_seuil(a); xc = x_contremarche(a); g = lambda *P: [np.array([(x[i] if np.ndim(x) else x, y[i] if np.ndim(y) else y, a[i]) for x, y in P]) for i in range(len(a))]
    tole_ = loft(g((xc - .02, Y_SEUIL), (xo - .93, Y_SEUIL), (xo - .93, Y_SEUIL - .08), (xc - .02, Y_SEUIL - .08)), "alu_brosse")
    n = 5; p = []; l = .98 / n
    for i in range(n): x0 = xo - .99 + i * l; p += [(x0 + .015, yt - .075), (x0 + .045, yt), (x0 + l - .055, yt), (x0 + l - .025, yt - .075)]
    profil = loft(g(*p, (xo - .01, Y_SEUIL - .16), (xo - .99, Y_SEUIL - .16)), "alu_brut")
    cm = loft(g((xc - .08, Y_SEUIL - .06), (xc, Y_SEUIL - .06), (xc, -14.41), (18.60, -14.41), (18.60, -14.33), (xc - .08, -14.33)), "plaque_alu")
    nez = loft(g((18.55, -14.43), (18.655, -14.43), (18.67, -14.41), (18.67, Y_PL - .015), (18.645, Y_PL + .035), (18.60, Y_PL + .045), (17.95, Y_PL + .045), (17.95, Y_PL + .012), (18.55, Y_PL + .012)), "bronze")
    return tole_, profil, cm, nez


def gaches():
    """trois gaches : un axe d'acier entre deux joues noires vissees sur le seuil."""
    joue = bloc(adouci([(-.42, 0), (.42, 0), (.36, .58), (.18, .84), (-.18, .84), (-.36, .58)], [0, 0, .1, .15, .15, .1]), -.10, .10, .025, "peinture_noire", bas=.025); pied = bloc(rect(1.05, .46, .10), 0, .13, .03, "peinture_noire"); q = Piece(); h = Y_GACHE - Y_SEUIL
    for sg in (1, -1):
        q = q + joue.T(tra(0, -h + .02, sg * 1.0)) + pied.T(tra(0, -h, sg * 1.33) @ rot("X", -90)) + tete(.10, "cadmium_jaune", 10).T(tra(.30, -h + .125, sg * 1.38) @ rot("X", -90)) + tete(.10, "cadmium_jaune", 10).T(tra(-.30, -h + .125, sg * 1.38) @ rot("X", -90))
    q = q + tige(-1.16, 1.16, .155, 16, "acier_nu", .03); return somme([q.T(rep_gache(a)) for _, a in CROCHETS])


# ------------------------------------------------------------------ 5. bas de la porte : paroi basse, crochets
XPL = (lambda a: np.asarray(F.X_PLANCHER(np.asarray(a, float)), float)) if callable(F.X_PLANCHER) else (lambda a: np.full(np.shape(a), float(F.X_PLANCHER)))      # bord du plancher de cabine
AF_AV, AF_SEP, AF_NICHE = -198.72, -220.62, 7.6                 # flanc avant du caisson, separation caisson / bosse, haut de la niche
Y_SOUS = -14.74                                                 # dessus de ce qui passe sous le bord du plancher
E_P, D_P = -.46, -3.45                                          # paroi basse noire : ecart au bord, profondeur [M]
LARG_CR, Y_PIV, DX_PIV = 1.36, -16.42, 1.45                      # crochets : largeur, axe commun de rotation


def piv_crochet(a): u = (a - CROCHETS[0][1]) / (CROCHETS[2][1] - CROCHETS[0][1]); return np.array([(x_gache(CROCHETS[0][1]) * (1 - u) + x_gache(CROCHETS[2][1]) * u) + DX_PIV, Y_PIV, a])      # point de l'axe commun (repris dans mouv_fus_porte_cabine)


def rep_crochet(a):
    """repere d'un crochet : origine sur l'axe de la gache, X vers le bord de la porte le long de la paroi basse, Y vers le haut, Z vers le nez ; hauteur de la paroi au-dessus de l'axe."""
    q = pts([lieu(a, "ba")] * 2, E_P, [-1.10, D_P]); w = q[0, :2] - q[1, :2]; w /= np.linalg.norm(w); g = np.array([float(x_gache(a)), Y_GACHE]); h = float((q[0, :2] - g) @ np.array([-w[1], w[0]])); return repere((g[0], g[1], a), _v, np.array([w[0], w[1], 0]) - _v * (_v[0] * w[0])), h


def poutre():
    """caisson noir du bas de la porte, en arriere de l'escalier : sa face basse porte les crochets ; coupe au droit de chacun."""
    R = Piece(); g = LARG_CR / 2 + .06; z = [(-198.86, -199.84), (-220.70, CROCHETS[1][1] + g), (CROCHETS[1][1] - g, CROCHETS[2][1] + g), (CROCHETS[2][1] - g, -236.35)]
    for a0, a1 in z:
        a = np.linspace(a0, a1, max(2, int((a0 - a1) / 2.6) + 2)); s = np.array([lieu(v, "ba") for v in a]); S_ = [pts(s, e, d) for e, d in ((E_P, -.69), (E_P, D_P + .16), (E_P - .05, D_P + .04), (E_P - .16, D_P))]; h = pts(s, E_P - .8, -1.02); R = R + loft([np.array([q[i] for q in S_] + [(S_[3][i, 0], min(Y_SOUS, S_[3][i, 1] + (1.6 if a0 < -210 else .30)), S_[3][i, 2]), (h[i, 0] - .12, min(Y_SOUS, h[i, 1] + (.5 if a0 < -210 else -.12)), h[i, 2])]) for i in range(len(a))], "peinture_noire")
    return R


def crochets():
    """les trois crochets, sur un axe commun : plaque doree vue de dessous, encoche de l'axe de gache, levre polie plus large. Poses fermes (verrouilles)."""
    R = Piece()
    for x, a in CROCHETS:
        M_, h = rep_crochet(a); px, py = (np.linalg.inv(M_) @ np.append(piv_crochet(a), 1))[:2]; b = h - .05
        plaque = [(px + .42, b), (.24, b), (.215, .12), (.08, .235), (-.08, .235), (-.20, .12), (-.20, b + .02), (-.30, h + .30), (px - .45, py + .24), (px - .02, py + .26), (px + .25, py + .16)]
        levre = [(-.185, b + .12), (-.185, -.16), (-.28, -.30), (-.42, -.28), (-.74, .02), (-.80, b - .04), (-.80, b + .06), (-.62, h + .26), (-.24, h + .32)]
        R = R + (bloc(adouci(plaque, [.05, .04, .08, .1, .1, .06, 0, .15, .2, .2, .1], 36), -.50, .50, .04, "cadmium_jaune", bas=.04) + bloc(adouci(levre, [0, .05, .08, .08, .15, .05, .05, .15, .04], 36), -.66, .66, .035, "nickel", bas=.035)).T(M_)
    return R


def supports_crochets():
    """axe commun, joues et vis dorees des crochets ; le crochet avant, au droit de l'escalier, est porte par deux joues qui partent du chant."""
    R = Piece(); g = LARG_CR / 2 + .06
    for i, (x, a) in enumerate(CROCHETS):
        M_, h = rep_crochet(a); px, py = (np.linalg.inv(M_) @ np.append(piv_crochet(a), 1))[:2]; R = R + tige(-g - .06, g + .06, .11, 12, "acier_nu", .02).T(M_ @ tra(px, py, 0))
        for sg in (1, -1):
            if i == 0: R = R + bloc(adouci([(px + .42, h), (px + .46, py + .20), (px + .1, py + .34), (-.45, h + .55), (-1.30, h + .36), (-1.30, h)], [.03, .1, .2, .2, .12, .04]), -.05, .05, .02, "peinture_noire", bas=.02).T(M_ @ tra(0, 0, sg * (g + .06)))
    return R


def vis_crochets():
    """deux boulons dores au talon de chaque crochet ; ils tournent avec lui."""
    R = Piece()
    for x, a in CROCHETS:
        M_, h = rep_crochet(a); px, py = (np.linalg.inv(M_) @ np.append(piv_crochet(a), 1))[:2]
        for sg in (1, -1): R = R + tete(.15, "cadmium_jaune", 12).T(M_ @ tra(px + .14, h - .045, sg * .22) @ rot("X", 90))
    return R


# ------------------------------------------------------------------ 6. garnitures de la porte
def x_face(y, a):
    """face vue du caisson, au-dessous de la tablette : relevee sur N960DH et F-HAHF ouverts [M] ; jamais au-dessus du plancher."""
    y, a = np.asarray(y, float), np.asarray(a, float); x = 19.70 - .0385 * (-199.0 - a) - .030 * (9.0 - y); m = XPL(a) + .13; return np.where(y > Y_SOUS, .5 * (x + m + np.sqrt((x - m) ** 2 + .02)), x)


def d_bosse(y, a):
    """profondeur sous la peau de la partie arriere de la garniture basse : panneau bombe a 4,3 po de la peau, arrondi vers le bas et vers l'arriere [M]."""
    y, a = np.asarray(y, float), np.asarray(a, float); D = 4.40 - .045 * (-222.0 - a) - 1.05 * np.clip((-y - .5) / 13.5, 0, 1.1) ** 2 - 1.1 * np.clip((-233.2 - a) / 4.6, 0, 1.2) ** 2.2 - .35 * np.clip((y - 4.5) / 4.5, 0, 1) ** 2; m = (x_peau(y, a) - XPL(a) - .13) * n_x(y, a); return np.where(y > Y_SOUS, .5 * (D + m - np.sqrt((D - m) ** 2 + .05)), D)


def _smax(*v, r=.2):
    """intersection de champs avec arrondi r des aretes."""
    d = v[0]
    for g in v[1:]: d = np.minimum(-r, np.maximum(d, g)) + np.hypot(np.maximum(r + d, 0), np.maximum(r + g, 0)) if r > 0 else np.maximum(d, g)
    return d


def champ_caisson(P):
    x, y, a = P.T; xs, nx = x_peau(y, a), n_x(y, a); d = (x - xs) * nx                                            # d : distance a la peau
    bas = -14.86 + (20.21 - x) * .458 * (a > -205) - y                                                            # suit la paroi basse a l'avant
    corps = _smax(x_face(y, a) - x, bas, r=1.5); corps = _smax(corps, d + 1.30, AF_SEP - a, a - AF_AV, y - (Y_TAB - EP_TAB - .01), r=.12)
    niche = _smax(a - NICHE[0], NICHE[1] - a, y - AF_NICHE, r=.10); return _smax(corps, -niche, r=.12)


def fond_niche():
    """fond de la niche de l'escalier : panneau gauche qui suit la face exterieure de l'escalier releve."""
    a = np.linspace(NICHE[0] + .12, NICHE[1] - .12, 7); s = np.array([lieu(v, "ba") for v in a]); b = pts(s, -.47, -np.minimum(1.10, _sur(PLACE, s) - .06)); Y_ = [None, -14.0, -8.0, 0.0, 5.0, AF_NICHE + .12]; R = []
    for i, v in enumerate(a):
        c = float(np.clip(v, *NICHE[::-1])); y = [float(b[i, 1])] + Y_[1:]; x = [float(X_ESC(q, c)) + .02 for q in y]; R.append(np.array([(p, q, v) for p, q in zip(x, y)] + [(p + .09, q, v) for p, q in list(zip(x, y))[::-1]]))
    return lisse(loft(R, "garniture_noire"), 30)


_ya = np.linspace(-15, 12, 28); _aar = np.array([pts(lieu(v, "ar"), -1.44, 0)[0, 2] for v in _ya])
def _a_ar(y): return np.interp(y, _ya, _aar)


def _logements():
    """cavites de la bosse : passage du pene arriere rentre ; puits du cinquieme voyant interieur (ouverture couverte par sa bague, plus large au fond)."""
    p, d, _ = (np.array(v, float) for v in MV.PENES["PC_PENE_AR"]); q, n = (np.array(v, float) for v in VOY_INT[4]); f = B.cylindre(q - .3 * n, q + .5 * n, .47, .02), B.cylindre(q + .16 * n, q + .55 * n, .74, .02); return B.cylindre(p + .5 * d, p - 1.6 * d, .45, .02), lambda P: np.minimum(f[0](P), f[1](P))


_CYL = []
def champ_bosse(P):
    x, y, a = P.T; xs, nx = x_peau(y, a), n_x(y, a); d = (x - xs) * nx
    q = _smax(d + 1.30, a - (AF_SEP - .04), y - (Y_TAB - EP_TAB - .01), -14.45 - y, r=.10); q = _smax(q, _a_ar(y) - a, -d - d_bosse(y, a), r=.38); return np.maximum(np.maximum(q, -_CYL[0](P)), -_CYL[1](P))


def plaque_flanc():
    """plaque noire vissee du haut du flanc : elle prolonge le chant jusqu'a 3,5 po de la peau, au-dessus de y = -3,6 [M]."""
    y = np.array([-3.6, 0.0, 4.0, Y_TAB - EP_TAB - .08]); a = np.full(4, AF_AV); q = lambda d: x_peau(y, a) - d / n_x(y, a); e, i = q(1.45), q(3.45); C_ = [(e[k], y[k]) for k in range(4)] + [(i[k], y[k]) for k in (3, 2, 1, 0)]; R = bloc(adouci(C_, [.05, 0, 0, .05, .05, 0, 0, .75]), 0, .055, .02, "peinture_noire")
    # parement gris du flanc, a l'interieur de l'arrondi
    y = np.array([-12.6, -8.0, -3.0, 2.0, 6.0, Y_TAB - EP_TAB - .10]); a = np.full(6, AF_AV); e = x_peau(y, a) - 1.45 / n_x(y, a); C_ = [(e[k], y[k]) for k in range(6)] + [(float(x_face(Y_TAB - .5, AF_AV)) + .15, Y_TAB - EP_TAB - .10), (float(x_face(-12.0, AF_AV)) + .15, -12.0)]; xb = np.array([20.0, 21.4, 22.6]); C_ += [(v, -14.72 + (20.21 - v) * .458) for v in xb]
    return (R + bloc(adouci(C_, [.3, 0, 0, 0, 0, .05, .05, 1.2, .6, 0, .3]), 0, .035, .012, "garniture_grise")).T(tra(0, 0, AF_AV - .005))


def garniture_basse():
    _CYL[:] = _logements()
    q = B.coule(champ_caisson, (18.0, -16.2, -221.2), (25.2, Y_TAB - .3, -197.6), "PC_GARNI_BAS", triangles=3000, fin="garniture_noire", pas=.115, bavard=False)
    r = B.coule(champ_bosse, (17.6, -15.0, -239.6), (24.6, Y_TAB - .3, -220.2), "PC_BOSSE", triangles=2400, fin="garniture_noire", pas=.13, bavard=False); return q, r


def retour():
    """retour noir entre le chant avant et le flanc du caisson, au fond de la place de la main courante."""
    y = np.concatenate([[-15.92, -15.6, -15.1, -14.4, -13.7], np.linspace(-12.5, 7.5, 9), [Y_TAB + 1.1]]); sc = np.linspace(lieu(-9, "av"), lieu(-199.2, "ba"), 40); q = pts(sc, _sur(E_DOS, sc) + .14, -1.12)[::-1]; n = len(y); R = []      # dans l'angle du bas, le retour suit le bord interieur du chant
    a0 = np.array([np.interp(v, q[:, 1], q[:, 2]) if v < -9 else pts(lieu(v, "av"), -1.2, 0)[0, 2] for v in y])
    for i in range(n):
        xs = lambda a: float(x_peau(min(y[i], 13), a)); nx = float(n_x(min(y[i], 13), a0[i])); dd = min(max((xs(a0[i]) - 24.08) * nx, 1.24), 1.95); R.append(np.array([(xs(a0[i]) - 1.10 / nx, y[i], a0[i]), (xs(a0[i]) - dd / nx, y[i], a0[i]), (xs(AF_AV - .25) - dd / nx, y[i], AF_AV - .25), (xs(AF_AV - .25) - 1.10 / nx, y[i], AF_AV - .25)]))
    o = objet(loft(R, "peinture_noire") + plaque_flanc(), "PC_RETOUR"); p, d, _ = MV.PENES["PC_PENE_AV"]; ou = objet(tige(-2.2, .6, .36, 20, "peinture_noire", .02).T(repere(p, d, (0, 1.0, 0))), "outil"); o = booleen(o, [ou]); jette(ou); return o


def tablette():
    """tablette plaquee : deborde du caisson, revient en S au ras de l'encadrement a l'avant, et se retrecit d'un cran au droit de la bosse."""
    ar = float(pts(lieu(Y_TAB, "ar"), -1.36, 0)[0, 2]); a = np.concatenate([np.linspace(AF_AV - .02, -204.0, 9), np.linspace(-208.0, -219.4, 4), [-220.35, -220.62, -220.95, -221.35, -221.80, -222.4], np.linspace(-225.5, -235.5, 4), [ar]]); x1 = x_face(Y_TAB - .4, a) - .10 - .62 * (1 - rampe(a, -203.6, -199.6)); x2 = x_peau(Y_TAB, a) - (d_bosse(Y_TAB - .5, a) + .28) / n_x(Y_TAB, a); x = np.where(a > -220.4, x1, x2 - (x2 - x1) * (1 - rampe(-a, 220.35, 221.75))); w = x_peau(Y_TAB, a) - 2.5 / n_x(Y_TAB, a)
    return lisse(loft([np.array([(x[i] + .16, Y_TAB, a[i]), (x[i] + .05, Y_TAB - .035, a[i]), (x[i], Y_TAB - .12, a[i]), (x[i], Y_TAB - EP_TAB + .10, a[i]), (x[i] + .05, Y_TAB - EP_TAB + .02, a[i]), (x[i] + .12, Y_TAB - EP_TAB, a[i]), (w[i], Y_TAB - EP_TAB, a[i]), (w[i], Y_TAB, a[i])]) for i in range(len(a))], "bois_vernis"), 50)


def coussin(contour, trous, d_in, r, maille=(2.4, 4.0), fin="garniture_claire", petits=()):
    """panneau de garniture a bords roules : face vue a d_in, bords releves vers la peau sur un arrondi r."""
    Cc = T.serre(T.propre(T.direct(contour)), 1.5, 3.0); H = [T.serre(T.propre(T.direct(q)), 1.5, 3.0) for q in trous] + [T.propre(T.direct(q)) for q in petits]; rh = [r] * len(trous) + [.045] * len(petits); u = np.radians([0, 30, 60, 90]); tz = [(v * (1 - np.cos(u)), d_in + v * (1 - np.sin(u))) for v in [r] + rh]; an = [(Cc, -1)] + [(h, 1) for h in H]
    Ci, Hi = T.decale(Cc, -r), [T.decale(h, v) for h, v in zip(H, rh)]; Pm, Tr, bo, _ = T.triangule(Ci, Hi, maille); Pb, Tb, bb, _ = T.triangule(Cc, H, (6.0, 9.0)); V = [K.point(Pm, d_in), K.point(Pb, d_in + r + .03)]; n = len(Pm); m = n + len(Pb); Fa = [tuple(f[::-1]) for f in Tr] + [tuple(int(v) + n for v in f) for f in Tb]; U = [[tuple(Pm[i]) for i in f[::-1]] for f in Tr] + [[(Pb[i][0] + 700, Pb[i][1]) for i in f] for f in Tb]
    for q, (c, sg) in enumerate(an):
        t, z = tz[q]; c = c if q == 0 else c[::-1]; k = len(c); ring = []; dq = T._dehors(c)                                      # parcours direct du domaine, matiere a gauche
        for ti, zi in zip(t[:-1], z[:-1]): V.append(K.point(c - ti * dq, zi)); ring.append(np.arange(k) + m); m += k
        ring = [np.array(bb[q])] + [None] * 0 + ring + [np.array(bo[q])]; ring[0] = ring[0] + n; s = T.longueur(c); hz = [0, .03, .03 + r * .52, .03 + r * 1.05, .03 + r * 1.57]
        for h in range(len(ring) - 1):
            A_, B_ = ring[h], ring[h + 1]
            for i in range(k):
                j = (i + 1) % k; b = math.floor(s[i] / 90) * 300; Fa.append((A_[i], B_[i], B_[j], A_[j])); U.append([(1500 + 60 * q + b + s[i], hz[h]), (1500 + 60 * q + b + s[i], hz[h + 1]), (1500 + 60 * q + b + s[i + 1], hz[h + 1]), (1500 + 60 * q + b + s[i + 1], hz[h])])
    return lisse(Piece().ajoute(np.concatenate(V), [tuple(int(v) for v in f) for f in Fa], U, fin), 60)


def garniture_haute():
    c = C + E_GARNI[:, None] * W; q = K.point(c); y = q[:, 1]; y1 = Y_TAB - .20; av = A > -205; m = np.where(av, y > 10.75, y > y1 + .1); i = np.nonzero(m)[0]; j = i[np.nonzero(np.diff(i) > 1)[0]] if np.any(np.diff(i) > 1) else i[-1:]
    # le contour garde est d'un seul tenant : de l'arriere (y croissant) par le haut jusqu'a l'avant (y decroissant), en passant par l'origine
    k0 = int(np.nonzero(m & ~np.roll(m, 1))[0][0]); n = int(m.sum()); ord_ = [(k0 + v) % len(C) for v in range(n)]; c = c[ord_]; ar = np.array([[float(pts(lieu(y1, "ar"), -1.38, 0)[0, 2]), y1]]); a0 = float(pts(lieu(10.62, "av"), -1.06, 0)[0, 2])
    bas = K.flanc(np.array([(a0, 10.62), (AF_AV - .02, 10.62), (AF_AV - .02, y1)] + [(v, y1) for v in np.linspace(AF_AV - 3, ar[0, 0] + 2, 13)] + [(ar[0, 0], y1)]), 1); return coussin(np.concatenate([c, bas]), [F.dans(K, "F3", F.BORD_GARNI)], -F.GARNI, .24, petits=[rond2(np.array(p) + F.GARNI * np.array(n_), R_VI + .055) for p, n_ in VOY_INT[:4]])


# ------------------------------------------------------------------ 7. poignees, voyants, penes, ferrures du chant et du montant, verins, boutons
def coupelle(C_, prof, fin, k=K):
    """solide ferme dont le profil [(e, d)] va du fond vu, par le bord, jusqu'au fond cache ; e : ecart au contour C_ (e < 0 dedans)."""
    W_ = T._dehors(C_); n, m = len(C_), len(prof); Q = np.concatenate([C_ + e * W_ for e, _ in prof]); V = k.point(Q, np.repeat([d for _, d in prof], n)); s = T.longueur(C_); H = np.r_[0, np.cumsum([math.dist(prof[i], prof[i + 1]) for i in range(m - 1)])]; Fa, U = [], []
    for q in range(m - 1):
        for i in range(n):
            j = (i + 1) % n; Fa.append((q * n + i, (q + 1) * n + i, (q + 1) * n + j, q * n + j)); U.append([(s[i], H[q]), (s[i], H[q + 1]), (s[i + 1], H[q + 1]), (s[i + 1], H[q])])
    Fa += [tuple(range(n)), tuple(range(m * n - 1, (m - 1) * n - 1, -1))]; U += [[(500 + x, y) for x, y in Q[:n]], [(600 + x, y) for x, y in Q[::-1][:n]]]; return Piece().ajoute(V, Fa, U, fin)


def rond(y, a, r, n=18):
    """petit cercle dans la carte de la porte, centre (y, a) sur la peau."""
    c = K.flanc(np.array([[a, y]]), 1)[0]; t = np.linspace(0, 2 * pi, n, endpoint=False); return np.stack([c[0] + r * np.cos(t), c[1] + r * np.sin(t)], 1)


def rond2(p, r, n=20):
    """cercle dans la carte autour de la projection du point H p."""
    c = K.de_points(np.array([p], float))[0]; t = np.linspace(0, 2 * pi, n, endpoint=False); return np.stack([c[0] + r * np.cos(t), c[1] + r * np.sin(t)], 1)


def sur_peau(y, a, d=0.0, vers=(0, 0, 1.0)):
    q = K.flanc(np.array([[a, y]]), 1); return repere(K.point(q, d)[0], K.normale(q)[0], vers)


def rep_levier(D, dedans=False):
    p, x, n = (np.array(D[k], float) for k in "pxn"); return repere(p, -n if dedans else n, x)


CUVETTE = T.serre(T.propre(T.direct(K.flanc(np.array(T.arrondi([(-207.3, 5.02), (-221.0, 4.79), (-221.0, 2.33), (-207.3, 2.56)], [.62] * 4, .17)), 1))), 1.2, 2.6)      # bord exterieur du cadre poli, releve sur N330KT [M]
VOY_EXT = [(10.20, -199.51), (6.75, -235.32), (-6.29, -203.97), (-6.75, -223.34), (-7.00, -234.80)]; R_VE = .355      # (y, a) [M]
VOY_INT = [((23.2835, 10.65, -199.8), (.99734, .07233, -.00891)), ((23.2623, 10.36, -203.2), (.99747, .06927, -.016)), ((22.4817, 10.45, -224.0), (.99539, .07616, -.05827)), ((21.6375, 10.2, -236.3), (.99412, .07141, -.08144)), ((21.3407, 7.5, -236.6), (.94787, -.06884, .31114))]; R_VI = .435      # point de la garniture, normale vers la peau ; le cinquieme est sur la bosse [M]


def cuvette():
    """cuvette polie de la poignee exterieure, avec le moyeu du levier au fond."""
    p = coupelle(CUVETTE, [(-.42, -.60), (-.33, -.575), (-.265, -.50), (-.205, -.05), (-.17, .026), (-.13, .042), (-.04, .036), (0, .008), (0, -.022), (-.15, -.022), (-.235, -.10), (-.29, -.54), (-.36, -.63), (-.42, -.65)], "alu_poli_ext"); M_ = rep_levier(MV.LEV_EXT); q = tige(-.64, -.545, .52, 20, "inox", .03)
    for t in (30, 150, 270): q = q + tete(.075, "visserie", 8).T(tra(.33 * math.cos(math.radians(t)), .33 * math.sin(math.radians(t)), -.548))
    return p + q.T(M_)


def serrure():
    q = revolution([(-.62, 0), (-.62, .36), (-.15, .36), (-.10, .31), (-.10, .25), (-.125, .235), (-.125, 0)], 20, "chrome") + bloc(rect(.075, .30, .03), -.15, -.112, .006, "noir_satin"); return q.T(sur_peau(3.88, -208.30))


def levier_ext():
    """levier plat a face polie : disque du pivot a l'avant, bout carre arrondi vers l'arriere."""
    R, h, lb = .97, .76, 10.30; t = math.degrees(math.asin(h / R)); q = [(lb, -h), (lb, h)]; C_ = adouci([(1.2, -h)] + q + [(1.2, h)], [0, .20, .20, 0])[1:-1] + [(R * math.cos(math.radians(v)), R * math.sin(math.radians(v))) for v in np.linspace(t, 360 - t, 21)]; return bloc(C_, -.36, -.005, .085, "alu_poli_ext", bas=.05).T(rep_levier(MV.LEV_EXT))


PAS_B, L_B = .25, .125                                          # hachures des voyants : pas et largeur des bandes


def voyant(M_, r, zt, zr, ri=None):
    """un voyant : tube noir et grille de trois bandes blanches (fixes), glace, plaque a bandes vertes et rouges qui glisse d'un demi-pas. M_ : Z vers l'observateur, Y vers le haut ; zt : dessus du tube, zr : plaque."""
    ri = ri or r + .03; tu = anneau(zr + .075, zt, ri, ri + .08); g = extrusion(cercle(0, 0, ri - .012, 16), zt - .10, zt - .06, fin="verre_feu"); M45 = rot("Z", 45); f = Piece()
    for c in (-PAS_B, 0, PAS_B): l = math.sqrt(max((ri + .03) ** 2 - (abs(c) + L_B / 2) ** 2, .01)); f = f + extrusion(rect(2 * l, L_B, 0, 0, c), zr + .05, zr + .10, fin="peinture_blanche")
    # plaque mobile : fermee, les bandes vertes sont dans les jours ; elle monte de .177 po, soit un demi-pas en travers des bandes
    y = np.arange(-5, 5) * L_B + L_B / 2; y = y - L_B * 0; b = r + .06; lo = [math.sqrt(max(b * b - max(min(abs(v), abs(v)) - .14, 0) ** 2, .02)) for v in y]; V, Fa, U, Mt = [], [], [], []
    for v, l in zip(y, lo): V += [(-l, v, zr), (l, v, zr), (l, v, zr + .03), (-l, v, zr + .03)]
    for i in range(len(y) - 1):
        vert = i % 2 == 1
        for q in range(4): k = (q + 1) % 4; Fa.append((4 * i + q, 4 * i + 4 + q, 4 * i + 4 + k, 4 * i + k)); U.append([(q, y[i]), (q, y[i + 1]), (q + .5, y[i + 1]), (q + .5, y[i])]); Mt.append("vert_vif" if vert else "rouge_vif")
    n = 4 * len(y); Fa += [(0, 1, 2, 3), (n - 1, n - 2, n - 3, n - 4)]; U += [[(0, 0), (1, 0), (1, .1), (0, .1)]] * 2; Mt += ["vert_vif"] * 2; m = Piece().ajoute(V, Fa, U, Mt); return (tu + f.T(M45)).T(M_), g.T(M_), m.T(M_ @ M45)


def voyants():
    """les cinq voyants du dehors et les cinq du dedans : (fixes dehors, fixes dedans, glaces, plaques mobiles)."""
    A_, B_, V_, M__ = Piece(), Piece(), Piece(), Piece()
    for y, a in VOY_EXT: f, g, m = voyant(sur_peau(y, a, 0, (0, 0, -1.0)), R_VE, -.062, -.36); A_, V_, M__ = A_ + f, V_ + g, M__ + m
    for i, (p, n) in enumerate(VOY_INT):
        M_ = repere(p, -np.array(n), (0, 0, 1.0)); f, g, m = voyant(M_, R_VI, -.08, -.30, R_VI - .005); B_ = B_ + f + revolution([(-.10, R_VI), (-.10, R_VI + .085), (.012, R_VI + .085), (.028, R_VI + .065), (.028, R_VI + .015), (.014, R_VI)], 20, "garniture_grise", ferme=True).T(M_); V_, M__ = V_ + g, M__ + m
    return A_, B_, V_, M__


def poignee_int():
    """poignee interieure : (embase fixe, levier). Tete ronde, longue barre vers l'avant, cadre poli et garniture sombre [M] photo de la cabine du 960."""
    M_ = rep_levier(MV.LEV_INT, True); R, bb, bh, lb, r = 1.45, .12, 1.45, 11.9, .8; em = revolution([(-.03, 0), (-.03, 1.20), (.04, 1.20), (.07, 1.15), (.07, .84), (.27, .80), (.30, .77), (.30, 0)], 28, "inox_poli")

    def contour(e, bout):
        """contour rentre de e : tete, conge sous la barre, barre, bout."""
        R_, r_ = R - e, r + e; xc = math.sqrt((R + r) ** 2 - (bb - r) ** 2); g = math.degrees(math.asin((r - bb) / (R + r))); t = [(R_ * math.cos(math.radians(v)), R_ * math.sin(math.radians(v))) for v in np.linspace(90, 360 - g, 19)]; q = [(xc + r_ * math.cos(math.radians(v)), bb - r + r_ * math.sin(math.radians(v))) for v in np.linspace(180 - g, 90, 6)[1:]]; return t + q + bout

    k = contour(0, adouci([(8.0, bb), (lb, bb), (lb, bh), (8.0, bh)], [0, .62, .62, 0])[1:-1]); g = contour(.15, adouci([(8.0, bb + .15), (10.55, bb + .15), (11.02, bb + .55), (11.02, bh - .55), (10.55, bh - .15), (8.0, bh - .15)], [0, .15, .12, .12, .15, 0])[1:-1])
    return em.T(M_), (bloc(k, .34, .86, .11, "inox_poli", bas=.06) + bloc(g, .82, .895, .03, "cuir_noir")).T(M_)


def deverrouillage():
    M_ = repere(MV.DEVERROU["p"], -np.array(MV.DEVERROU["n"]), (0, 0, 1.0)); return revolution([(-.10, 0), (-.10, 1.02), (.05, 1.02), (.09, .97), (.09, .83), (.03, .80), (.03, 0)], 28, "inox_poli").T(M_), revolution([(.045, 0), (.045, .745), (.12, .76), (.17, .71), (.19, .45), (.19, 0)], 24, "garniture_noire").T(M_)


def pene(n):
    """pene a tete bombee, sorti (porte verrouillee)."""
    p, d, _ = MV.PENES[n]; return revolution([(-.42, 0), (-.42, .28), (-.39, .31), (.68, .31), (.80, .27), (.89, .18), (.94, .07), (.95, 0)], 16, "inox_poli").T(repere(p, d, (0, 1.0, 0)))


def chant_perce():
    """chant noir avec les deux trous des penes."""
    o = objet(chant(), "PC_CHANT"); ou = [objet(tige(-1.6, .6, .345, 20, "peinture_noire", .02).T(repere(p, d, (0, 1.0, 0))), "outil") for p, d, _ in MV.PENES.values()]; o = booleen(o, ou); jette(*ou); return o


def _vers(s, e, d, q):
    """repere au bord (s, e, d) et coordonnees locales du point H q."""
    M_ = bord(s, e, d)[0]; return M_, (np.linalg.inv(M_) @ np.append(q, 1))[:3]


S_GA, S_GR, S_BAR = 9.09, lieu(6.4, "ar"), lieu(3.4, "ar")       # goujons des cables (avant, arriere) et barillet, le long du bord


def ferrures_porte():
    """ce que porte le chant de la porte : bagues des penes, goujons des cables, barillet, plaquettes et axes des verins, butee ronde du flanc."""
    R = Piece()
    for p, d, _ in MV.PENES.values(): R = R + tube(-.03, .11, .335, .53, 20, "cadmium_jaune", .035).T(repere(p, d, (0, 1.0, 0)))
    # goujon du cable arriere : gros boulon a tete ronde, rondelle brun-rouge, chape argentee ; petite vis a rondelle rouge au-dessous
    M_, q = _vers(S_GR, -1.0, -2.02, MV.CABLES["CABLE_CAB_AR"][1]); R = R + (tige(-.04, .11, .42, 20, "rouge_brique", .03) + tige(-.04, .40, .13, 12, "visserie", .02) + bloc(G.enveloppe([(0, 0, .22), (.62, -.03, .15)], 10), .19, .25, .015, "nickel") + tete(.27, "visserie", 16).T(tra(0, 0, .325))).T(M_)
    R = R + (tige(-.04, .05, .20, 14, "rouge_brique", .02) + tete(.12, "visserie", 10).T(tra(0, 0, .045))).T(bord(S_GR - .95, -1.0, -1.45)[0]) + (bloc(G.enveloppe([(-.75, 0, .17), (.75, 0, .17)], 8), -.03, .05, .02, "noir_satin")).T(bord(S_GR - 1.95, -1.0, -1.30)[0])
    # barillet argente a bout conique, incline de 45 degres, sur sa semelle
    M_ = bord(S_BAR, -1.0, -1.62)[0] @ rot("Z", 135); R = R + (bloc(rect(.95, .44, .10, -.05), -.03, .12, .03, "peinture_noire") + revolution([(-.52, 0), (-.52, .19), (-.48, .235), (-.32, .235), (-.30, .215), (-.24, .215), (-.22, .235), (.16, .235), (.20, .225), (.42, .11), (.44, .075), (.60, .06), (.62, 0)], 16, "nickel").T(tra(0, 0, .30) @ rot("Y", 90))).T(M_)
    # goujon du cable avant
    M_, q = _vers(S_GA, -1.0, -1.76, MV.CABLES["CABLE_CAB_AV"][1]); R = R + (tige(-.04, .07, .30, 16, "visserie", .02) + tige(-.04, .50, .10, 10, "visserie", .02) + tete(.19, "visserie", 12).T(tra(0, 0, .44))).T(M_)
    # axes et plaquettes dorees des verins
    M_, q = _vers(6.7, -1.0, -1.95, MV.VERINS["VERIN_CAB_AV"][1]); z = q[2]; R = R + (bloc(adouci([(q[0] - .55, .42), (q[0] + .55, .42), (q[0] + .40, q[1] - .24), (q[0] - .40, q[1] - .24)], .12), -.03, .09, .03, "cadmium_jaune") + tige(.05, z, .10, 10, "acier_nu", .02).T(tra(q[0], q[1], 0)) + tete(.10, "visserie", 10).T(tra(q[0] - .33, .22, .085)) + tete(.10, "visserie", 10).T(tra(q[0] + .33, .22, .085))).T(M_)
    M_, q = _vers(125.2, -1.0, -1.90, MV.VERINS["VERIN_CAB_AR"][1]); z = q[2]; R = R + (bloc(adouci([(q[0] - .55, .42), (q[0] + .55, .42), (q[0] + .30, q[1] - .24), (q[0] - .30, q[1] - .24)], .12), -.03, .09, .03, "cadmium_jaune") + tige(.05, z, .10, 10, "acier_nu", .02).T(tra(q[0], q[1], 0)) + tete(.10, "visserie", 10).T(tra(q[0] - .33, .20, .085)) + tete(.10, "visserie", 10).T(tra(q[0] + .33, .20, .085))).T(M_)
    # flanc avant, sur la plaque noire : gros rond blanc et ses vis
    M_ = _flanc(.2, 2.30); R = R + (revolution([(-.02, 0), (-.02, .46), (.07, .46), (.12, .41), (.12, .20), (.08, .16), (.08, 0)], 20, "teflon")).T(M_)
    for y, d in ((1.35, 2.55), (-1.0, 2.05), (7.9, 1.95), (7.6, 3.05), (4.4, 1.85), (-2.9, 2.95)): R = R + tete(.095, "visserie", 10).T(_flanc(y, d))
    return R


def _flanc(y, d):
    """repere sur la plaque noire du flanc avant : Z vers le nez."""
    return repere((float(x_peau(y, AF_AV)) - d / float(n_x(y, AF_AV)), y, AF_AV + .048), (0, 0, 1.0), (0, 1.0, 0))


def vis_chant():
    """rangee de petites vis le long du chant, juste sous le rebord clair."""
    s = np.r_[np.arange(1.2, lieu(-9.5, "av"), 3.4), np.arange(lieu(-14.0, "ar"), LT - 1.0, 3.4)]; M_ = bord(s, _sur(E_MUR, s), -1.02); P = np.array([p for p, _, _ in MV.PENES.values()] + [bord(S_GR - .95, -1.0, -1.45)[0][:3, 3], bord(S_GR - 1.95, -1.0, -1.3)[0][:3, 3]]); g = np.linalg.norm(M_[:, None, :3, 3] - P, axis=2).min(1) > .85; return T.seme(revolution([(0, .09), (.03, .085), (.052, .055), (.03, .036), (.03, 0)], 8, "visserie", seuil=60), M_[g])


def rivets_bande():
    """rangee de rivets de la bande noire de l'encadrement."""
    s0, s1 = S_BAS_AR + 1.0, S_BAS_AV + LT - 1.0; s = np.arange(s0, s1, 1.9) % LT; M_ = bord(s, _sur(.15 * f_ha, s) - .03, -1.17); return T.seme(revolution([(-.02, .10), (.03, .085), (.055, 0)], 6, "peinture_noire", seuil=70), M_)


def montant():
    """ferrures fixees sur les montants : supports des verins, gaches des penes, renvois des cables, gache noire."""
    R = Piece()
    # avant : support triangulaire du verin, anneau de la gache du pene, passe-cable
    M_, q = _vers(183.74, -.04, -1.48, MV.VERINS["VERIN_CAB_AV"][0]); R = R + (bloc(adouci([(-1.05, .42), (1.15, .42), (.38, -.66), (-.38, -.66)], [.14, .14, .16, .16]), -.17, .03, .035, "peinture_noire", bas=.035) + tige(q[2], -.12, .11, 10, "acier_nu", .02).T(tra(q[0], q[1], 0))).T(M_)
    for x, y in ((-.72, .20), (.80, .20), (0, -.42)): R = R + tete(.105, "visserie", 10).T(M_ @ tra(x, y, -.165) @ rot("X", 180))
    M_, q = _vers(10.53, -.02, -1.60, MV.CABLES["CABLE_CAB_AV"][0]); R = R + revolution([(.04, 0), (.04, .38), (-.04, .38), (-.07, .34), (-.09, .20), (-.34, .16), (-.36, .13), (-.36, 0)][::-1], 16, "noir_satin").T(M_ @ tra(q[0], q[1], 0))
    for n, fin in (("PC_PENE_AV", "cadmium_jaune"), ("PC_PENE_AR", "acier_phosphate")): p, d, _ = MV.PENES[n]; R = R + tube(.83, 1.03, .35, .52, 20, fin, .035).T(repere(p, d, (0, 1.0, 0)))
    # arriere : platine du verin et ses quatre vis a cuvette, deux poulies dans leur chape, gache noire
    M_, q = _vers(107.5, -.05, -2.10, MV.VERINS["VERIN_CAB_AR"][0]); R = R + (bloc(rect(2.3, 1.25, .18), -.12, .03, .03, "peinture_noire") + tige(q[2], -.10, .12, 10, "acier_nu", .02).T(tra(q[0], q[1], 0))).T(M_)
    for x in (-.85, .85):
        for y in (-.35, .35): R = R + (tige(-.15, -.10, .21, 14, "alu_brut", .02) + tete(.12, "visserie", 10).T(tra(0, 0, -.145) @ rot("X", 180))).T(M_ @ tra(x, y, 0))
    M_ = bord(105.0, -.30, -1.62)[0]; q2 = (np.linalg.inv(M_) @ bord(103.75, -.30, -1.72)[0])[:3, 3]
    for (x, y), r in (((0, 0), .47), ((q2[0], q2[1]), .41)): R = R + (revolution([(-.11, .13), (-.11, r - .02), (-.09, r), (0, r - .07), (.09, r), (.11, r - .02), (.11, .13)], 22, "rouge_brique", ferme=True) + tige(-.19, .30, .125, 12, "visserie", .02) + tete(.17, "nickel", 12).T(tra(0, 0, -.18) @ rot("X", 180))).T(M_ @ tra(x, y, 0))
    R = R + (bloc(G.enveloppe([(.15, 0, .42), (q2[0] - .1, q2[1], .38)], 10), .15, .285, .03, "alu_brut", bas=.02) + bloc(G.enveloppe([(0, -.05, .13), (q2[0], q2[1] - .05, .13)], 8), -.165, -.125, .01, "alu_brut", bas=.01)).T(M_)
    for x, y in ((.30, .62), (q2[0] - .15, .62)): R = R + (bloc(rect(.46, .46, .10), .13, .285, .03, "alu_brut", bas=.02) + tete(.12, "cadmium_jaune", 10).T(tra(0, 0, .135) @ rot("X", 180))).T(M_ @ tra(x, y, 0))
    M_ = bord(lieu(3.6, "ar"), -.05, -1.75)[0]; R = R + (bloc(rect(1.5, .72, .14), -.20, .03, .04, "peinture_noire", bas=.04) + tige(-.33, -.15, .17, 14, "acier_phosphate", .04).T(tra(.42, 0, 0)) + tete(.10, "visserie", 10).T(tra(-.45, 0, -.195) @ rot("X", 180))).T(M_); return R


L_CORPS = {"VERIN_CAB_AV": 11.02, "VERIN_CAB_AR": 12.99}       # longueur du cylindre noir : 0,28 et 0,33 m [R]


def verin(n):
    """verin a gaz ferme : corps (cylindre creux, embout a rotule) et tige ; le corps est du cote cadre a l'avant, du cote porte a l'arriere."""
    A_, B_ = (np.array(v) for v in MV.VERINS[n]); A_, B_ = (A_, B_) if n.endswith("AV") else (B_, A_); D = np.linalg.norm(B_ - A_); l = L_CORPS[n]; emb = [(-.29, 0), (-.29, .16), (-.21, .26), (0, .30), (.21, .26), (.31, .17)]
    corps = revolution(emb + [(.58, .17), (.62, .21), (.66, .30), (.71, .355), (.70 + l - .06, .355), (.70 + l, .30), (.70 + l, .185), (.95, .185), (.95, 0)], 20, "peinture_noire").T(repere(A_, (B_ - A_) / D))
    e2 = emb if n.endswith("AV") else [(-.33, 0), (-.33, .30), (-.25, .39), (.34, .39), (.42, .33), (.44, .19)]; t = revolution(e2 + [(.46, .155), (D - 1.15, .155), (D - 1.10, .12), (D - 1.10, 0)], 16, "acier_phosphate", fins=["noir_satin"] * len(e2) + ["acier_phosphate"] * 3).T(repere(B_, (A_ - B_) / D)); return corps, t


def cable(n): A_, B_ = (np.array(v) for v in MV.CABLES[n]); return balaye([A_ + (B_ - A_) * v for v in (0, .5, 1)], .045, 8, "acier_nu")


def bouton_ext():
    """bouton de fermeture sur la peau, derriere la porte : bague sombre et poussoir argente."""
    return (revolution([(-.025, 0), (-.025, .53), (.035, .53), (.06, .50), (.06, .435), (.02, .415), (.02, 0)], 26, "anodise_noir") + revolution([(.03, 0), (.03, .39), (.09, .395), (.135, .35), (.155, .20), (.16, 0)], 24, "alu_poli_ext")).T(repere((22.9574, 1.97, -251.74), (.99442, -.02127, -.10336), (0, 0, -1.0)))


def bouton_int():
    """bouton noir de fermeture sur la garniture de cabine, devant la porte."""
    return (tube(-.03, .05, .455, .53, 24, "plastique_noir", .02) + revolution([(-.03, 0), (-.03, .44), (.09, .44), (.13, .40), (.15, .22), (.155, 0)], 24, "garniture_noire")).T(repere((22.7554, 15.80, -192.10), (-.98812, -.15358, .00634), (0, 0, 1.0)))


def pieces():
    L_ = []

    def ajoute(p, nom, os_, libelle, ref, eclate=(0, 0, 0), atlas="D", densite=1.0, niv=0, **k):
        L_.append(dict(p=p, nom=nom, os_=os_, libelle=libelle, ref=ref, eclate=eclate, atlas=atlas, densite=densite, niv=niv, **k))

    ajoute(tole(), "PC_TOLE", "PORTE_CABINE", "Tôle extérieure de la grande porte de cabine, qui épouse le flanc du fuselage", "[M]", (14, 2, 0), densite=1.0)
    ajoute(lisere(), "PC_REBORD", "PORTE_CABINE", "Rebord clair de la porte, contre lequel appuie le joint d'étanchéité", "[P] [M]", (12, 2, 0))
    ajoute(chant_perce(), "PC_CHANT", "PORTE_CABINE", "Chant noir de la porte, en feuillure : les vérins s'y logent porte fermée", "[P] [M]", (10, 2, 0))
    ajoute(joint(), "PC_JOINT", "FUSELAGE", "Joint d'étanchéité à quatre lèvres de l'encadrement", "[P]", (3, 0, 0))
    ajoute(bande_noire(), "PC_BANDE", "FUSELAGE", "Bande noire rivetée de l'encadrement, entre le joint et l'habillage", "[P]", (0, 0, 0))
    ajoute(habillage(True), "PC_HABILLAGE_HAUT", "FUSELAGE", "Habillage moulé clair de l'encadrement, avec les caissons qui cachent les deux vérins", "[P] [M]", (-6, 0, 0), "C", .8)
    ajoute(habillage(False), "PC_HABILLAGE_BAS", "FUSELAGE", "Habillage foncé du bas des montants de la porte", "[P] [M]", (-6, 0, 0), "C", .8)
    ajoute(baguette(), "PC_BAGUETTE", "FUSELAGE", "Baguette rapportée qui couvre le bord du toit le long de la charnière, à queues pointues", "[M]", (0, 6, 0))
    ajoute(rivets_baguette(), "PC_BAGUETTE_VIS", "FUSELAGE", "Rangée de vis de la baguette de charnière", "[P]", (0, 9, 0), niv=1, ouvert=1)
    ajoute(noeuds(False) + embouts(), "PC_CHARNIERE_FIXE", "FUSELAGE", "Charnière à piano : nœuds fixes, sur le toit, et blocs d'arrêt des deux bouts", "[P] [M]", (0, 4, 0))
    ajoute(noeuds(True), "PC_CHARNIERE_MOBILE", "PORTE_CABINE", "Charnière à piano : nœuds mobiles, sur la porte", "[P] [M]", (4, 6, 0))
    ajoute(feuille(), "PC_FEUILLE", "PORTE_CABINE", "Feuille mobile de la charnière, fixée sur la tôle de la porte", "[P] [E]", (6, 7, 0))
    ajoute(gouttiere(), "PC_GOUTTIERE", "FUSELAGE", "Gouttière noire sous la charnière, avec ses deux pattes", "[P] [M]", (0, -5, 0))
    q = seuil(); ajoute(q[0] + q[1], "PC_SEUIL", "FUSELAGE", "Tôle de seuil en aluminium, où se posent les pieds de l'escalier, et son profil extérieur rainuré", "[P] [R]", (0, -8, 0)); ajoute(q[2] + q[3], "PC_CONTREMARCHE", "FUSELAGE", "Contremarche entre le seuil et le plancher, avec sa bande bronze", "[P] [E]", (-6, -8, 0), densite=.6)
    ajoute(gaches(), "PC_GACHES", "FUSELAGE", "Trois gâches du seuil : un axe d'acier entre deux joues noires, saisi par les crochets de la porte", "[P] [M]", (0, 6, 0), densite=1.2)
    ajoute(poutre(), "PC_POUTRE", "PORTE_CABINE", "Paroi noire du bas de la porte, qui porte les crochets", "[P] [M]", (8, -8, 0))
    ajoute(crochets() + vis_crochets(), "PC_CROCHET", "PC_CROCHETS", "Trois crochets de verrouillage du bas de la porte, sur un axe commun", "[P] [M]", (4, -11, 0), densite=1.3)
    ajoute(supports_crochets(), "PC_CROCHET_SUPPORT", "PORTE_CABINE", "Axe et joues des trois crochets", "[P] [E]", (6, -12, 0), densite=1.2)
    ajoute(retour(), "PC_RETOUR", "PORTE_CABINE", "Retour noir du bord avant de la porte, au fond de la place de la main courante, et sa plaque vissée", "[P] [M]", (-4, 0, 6))
    ajoute(fond_niche(), "PC_NICHE", "PORTE_CABINE", "Fond de la niche où se range l'escalier relevé", "[P] [R]", (-6, 0, 0), "C", .7)
    q = garniture_basse(); ajoute(q[0], "PC_GARNI_BAS", "PORTE_CABINE", "Garniture basse de la porte, creusée d'une niche pour l'escalier relevé", "[P] [R]", (-14, 0, 0), "C", .7); ajoute(q[1], "PC_BOSSE", "PORTE_CABINE", "Partie arrière moulée en bosse de la garniture basse", "[P] [R]", (-14, 0, 0), "C", .7)
    ajoute(garniture_haute(), "PC_GARNI_HAUT", "PORTE_CABINE", "Garniture intérieure claire de la porte, d'une seule pièce autour du hublot", "[P] [M]", (-10, 0, 0), "C", .8)
    ajoute(tablette(), "PC_TABLETTE", "PORTE_CABINE", "Tablette plaquée de la porte, dans le prolongement de celle de la cabine", "[P] [M]", (-16, 3, 0), "C")
    # mecanisme
    ajoute(cuvette() + serrure(), "PC_CUVETTE", "PORTE_CABINE", "Cuvette polie de la poignée extérieure et sa serrure ronde", "[M] [P]", (18, 0, 0), densite=1.4)
    ajoute(levier_ext(), "PC_POIGNEE_EXT", "PC_LEVIER_EXT", "Levier extérieur : on pousse l'avant, il sort de sa cuvette et tourne vers le haut", "[M] [P]", (22, 0, 0), densite=1.4)
    q = poignee_int(); ajoute(q[0], "PC_POIGNEE_INT_EMBASE", "PORTE_CABINE", "Embase de la poignée intérieure", "[O] [E]", (-13, 0, 0), "C", 1.2); ajoute(q[1], "PC_POIGNEE_INT", "PC_LEVIER_INT", "Levier intérieur à cadre poli et garniture sombre : on le tire puis on le tourne vers le haut", "[M] [O]", (-17, 0, 0), "C", 1.4)
    q = deverrouillage(); ajoute(q[0], "PC_DEVERROU_BAGUE", "PORTE_CABINE", "Bague du bouton de déverrouillage intérieur", "[O]", (-17, 0, 0), "C", 1.2); ajoute(q[1], "PC_DEVERROU_BOUTON", "PC_BOUTON_INT", "Bouton de déverrouillage, à tenir enfoncé pour tourner la poignée", "[O]", (-19, 0, 0), "C", 1.2)
    q = voyants(); ajoute(q[0], "PC_VOYANTS_EXT", "PORTE_CABINE", "Corps des cinq voyants extérieurs du verrouillage", "[M]", (16, 0, 0)); ajoute(q[1], "PC_VOYANTS_INT", "PORTE_CABINE", "Corps et bagues des cinq voyants intérieurs du verrouillage", "[O] [M]", (-13, 0, 0), "C"); ajoute(q[2], "PC_VOYANTS_VERRE", "PORTE_CABINE", "Glaces des voyants", "[P]", (0, 0, 0), "V"); ajoute(q[3], "PC_REPERE_BANDES", "PC_REPERES", "Repères hachurés des dix voyants : verts verrouillé, rouges déverrouillé", "[O] [P]", (0, 0, 0), densite=1.3)
    ajoute(pene("PC_PENE_AV"), "PC_DOIGT_AV", "PC_PENE_AV", "Pêne avant à tête bombée, qui entre dans le montant", "[P] [M]", (4, 0, 8)); ajoute(pene("PC_PENE_AR"), "PC_DOIGT_AR", "PC_PENE_AR", "Pêne arrière à tête bombée, qui entre dans le montant", "[P] [M]", (4, 0, -8))
    ajoute(ferrures_porte(), "PC_FERRURES_CHANT", "PORTE_CABINE", "Ferrures du chant : bagues dorées des pênes, goujons des câbles, barillet, plaquettes des vérins", "[P] [M]", (8, 0, 0), densite=1.2)
    ajoute(vis_chant(), "PC_CHANT_VIS", "PORTE_CABINE", "Petites vis du chant de la porte", "[P]", (8, 0, 0), niv=1, ouvert=1); ajoute(rivets_bande(), "PC_BANDE_RIVETS", "FUSELAGE", "Rivets de la bande noire de l'encadrement", "[P]", (0, 0, 0), niv=1, ouvert=1)
    ajoute(montant(), "PC_FERRURES_MONTANT", "FUSELAGE", "Ferrures des montants : supports des vérins, gâches des pênes, poulies et passe-câble", "[P] [M]", (-3, 0, 0), densite=1.2)
    for n, m, cote in (("VERIN_CAB_AV", "AV", "avant"), ("VERIN_CAB_AR", "AR", "arrière")): q = verin(n); ajoute(q[0], "PC_VERIN_%s_CORPS" % m, n + "_CORPS", "Corps du vérin à gaz %s de la porte" % cote, "[M] [R]", (8, 6, 0)); ajoute(q[1], "PC_VERIN_%s_TIGE" % m, n + "_TIGE", "Tige du vérin à gaz %s de la porte" % cote, "[M] [R]", (8, 0, 0))
    for m, cote in (("AV", "avant"), ("AR", "arrière")): ajoute(cable("CABLE_CAB_" + m), "PC_CABLE_" + m, "CABLE_CAB_" + m, "Câble %s du moteur de fermeture" % cote, "[P] [R]", (6, 0, 0), densite=.6)
    ajoute(bouton_ext(), "PC_BOUTON_EXTERIEUR", "FUSELAGE", "Bouton extérieur de fermeture motorisée, derrière la porte", "[M] [P]", (6, 0, 0), densite=1.3); ajoute(bouton_int(), "PC_BOUTON_CABINE", "FUSELAGE", "Bouton de fermeture motorisée dans la cabine, devant la porte", "[M] [P]", (-6, 0, 0), "C", 1.2)
    return L_
