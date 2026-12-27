# -*- coding: utf-8 -*-
"""Porte de cabine du TBM 960 : porte d'une piece a charniere au toit, son encadrement fixe, le seuil et tout le mecanisme.

Tout est decrit porte FERMEE, le plus souvent dans le plan developpe de la porte : (s, e, d)
  s : abscisse le long du contour F.contour("cabine"), e : ecart hors du contour (e < 0 = cote porte), d : hauteur hors de la peau (d < 0 = dedans).
Repere au bord (bord(s, e, d)) : X le long du contour, Y = normale de la peau, Z = e, vers le cadre.
Provenance des cotes : fiche porte_cabine, photos calees (F-HAHF et N960DH ouvertes, N330KT fermee), figure 7.3.x du manuel."""
import math, os
import numpy as np
import cotes_fuselage as F, surface_fuselage as S, tolerie as T, formes as G, fonte as B, rubans as RB, mouv_fus_porte_cabine as MV
from geo import Piece, somme, revolution, extrusion, cercle, boite, tige, tube, tore, rot, tra, six_pans, lisse, objet, booleen, jette
from formes import repere, bloc, rect, adouci, enveloppe, balaye

pi = math.pi
# ---- deux choix du joueur, les memes qu'en cabine (pieces_fus_cabine_meubles.py) : une seule teinte pour tout le bas des parois, une seule matiere pour toutes les tablettes
PAROI_BASSE = os.environ.get("TBM_PAROI_BASSE", "claire")          # "claire" : cuir beige gris ; "sombre" : noir ebene, comme F-HAHF
TABLETTES_EN = os.environ.get("TBM_TABLETTES", "carbone")          # "carbone" (verni), "bois_sombre" ou "bois_clair"
# les deux existent sur de vrais 960 : bas de porte beige sur N960DH, noir sur F-HAHF (contre_examen_1/levre_porte.png)
FIN_BAS = dict(claire="z_cuir_paroi", sombre="z_cuir_ebene")[PAROI_BASSE]
FIN_TAB, MAT_TAB = dict(carbone=("composite_noir", "carbone verni"), bois_sombre=("z_bois_sombre", "bois sombre mat"), bois_clair=("z_bois_clair", "bois clair mat"))[TABLETTES_EN]
JEU = F.JEU; A0, B0, ANG = F.AXES["PORTE_CABINE"]; A0, B0 = np.array(A0), np.array(B0)
K, CB = F.contour("cabine")
Y_TAB = 9.20                                                    # dessus de la tablette de la porte [M] : 8,3 a 9,1 selon le calage (figure 7.2.4, photo de la cabine) ; mise au plus haut, celles de la cabine vont de 10,1 (avant) a 9,2 (arriere) ; l'escalier releve occupe jusqu'a 8,2
EP_TAB = .56                                                    # epaisseur du chant de la tablette [M] photo de la cabine
doux = lambda t: (lambda x: x * x * (3 - 2 * x))(np.clip(t, 0, 1))
rampe = lambda x, a, b: doux((np.asarray(x, float) - a) / (b - a))             # 0 en a, 1 en b
AXE = lambda a: A0 + (B0 - A0) * ((np.asarray(a, float) - A0[2]) / (B0[2] - A0[2]))[..., None]


def y_arc(x, a, g=.08):
    """hauteur a ne pas depasser, a l'abscisse x (x < 18,6) : arc autour de la charniere que suit le pli bas des garnitures [M] deux photos porte ouverte ; le bord du plancher, plus bas et plus en dedans, en reste loin."""
    O = AXE(a); r = np.hypot(18.585 - O[..., 0], -14.43 - O[..., 1]) + g; return O[..., 1] - np.sqrt(r ** 2 - (np.minimum(x, 18.6) - O[..., 0]) ** 2)



# ------------------------------------------------------------------ contour et reperes
def _allege(C, pas):
    g = [0]
    for i in range(1, len(C)):
        if np.linalg.norm(C[i] - C[g[-1]]) > pas: g.append(i)
    if np.linalg.norm(C[g[-1]] - C[0]) < pas * .6: g.pop()
    return C[g]


def _fin_contour(CB_, tol=.0075, mini=.40, maxi=2.6):
    """contour de la porte, arrondi (les coins du contour commun sont des lignes brisees) et dont le pas suit la courbure vue dans l'espace : fleche d'environ .2 mm dans les coins comme le long du flanc."""
    Q = np.vstack([CB_, CB_[:1]]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; n = 4000; s = np.linspace(0, l[-1], n, endpoint=False); c = np.stack([np.interp(s, l, Q[:, i]) for i in (0, 1)], 1); h = l[-1] / n
    moy = lambda x, m: sum(np.roll(x, i, 0) for i in range(-m, m + 1)) / (2 * m + 1)
    for _ in range(2): c = moy(c, int(.21 / h))
    m = int(.55 / h); X = K.point(c); t = np.roll(X, -m, 0) - np.roll(X, m, 0); t /= np.linalg.norm(t, axis=1, keepdims=True); k = np.linalg.norm(np.roll(t, -m, 0) - np.roll(t, m, 0), axis=1) / (2 * m * h)
    p = np.clip(np.sqrt(8 * tol / np.maximum(moy(k, m), 1e-5)), mini, maxi); p = np.minimum.reduce([np.roll(p, i) for i in range(-2 * m, 2 * m + 1, max(1, m // 2))]); u = np.r_[0, np.cumsum(h / moy(p, m))]; g = np.linspace(0, u[-1], int(math.ceil(u[-1])) + 1)[:-1]; v = np.interp(g, u, np.r_[s, l[-1]]) / h
    i = np.floor(v).astype(int); f = (v - i)[:, None]; return c[i % n] * (1 - f) + c[(i + 1) % n] * f


C = _fin_contour(CB); W = T._dehors(C); L = T.longueur(C); LT = L[-1]
SG = (lambda h: (lambda u: np.interp(np.linspace(0, u[-1], int(math.ceil(u[-1])) + 1)[:-1], u, L))(np.r_[0, np.cumsum(h / np.minimum(1.5 * h, 3.4))]))(np.diff(L))      # abscisses d'un contour plus lache, pour ce qui se voit de plus loin : joint du cadre, chant, habillages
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


# bord arriere du contour commun quand les cotes ont ete lues sur les photos ; s'il est corrige (il est trop en avant en bas), RECUL(y) donne son deplacement :
# ce qui a ete lu sur photo garde sa place, ce qui tient au chant suit le contour
_YREF, _AREF = np.linspace(-15, 27, 15), np.array([-236.903, -237.122, -237.33, -237.567, -237.806, -238.032, -238.357, -238.716, -239.076, -239.385, -239.667, -239.95, -240.226, -240.471, -240.75])
_REC = np.round([pts(lieu(v, "ar"), 0, 0)[0, 2] for v in _YREF] - _AREF, 2); RECUL = lambda y: np.interp(y, _YREF, _REC); A_BAS = _AREF[0] + _REC[0]      # A_BAS : bord arriere au ras de l'angle bas
def e_levre(y): return np.interp(y, [-16.2, -14.2, -2.75, -2.05, -1.35], [-.10, -.35, -.35, -.93, -1.12]) + RECUL(y) * rampe(y, -12.2, -9.0) + .10 * rampe(y, -8.0, -3.0)      # bord de la large levre noire du montant arriere fixe, sous la limite clair / fonce [M] N330KT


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


def tete(d=.12, fin="visserie", n=8):
    """tete de vis bombee, fermee dessous (enfoncee de .02), avec son empreinte."""
    return revolution([(-.02, 0), (-.02, d), (.24 * d, d), (.55 * d, .46 * d), (.36 * d, .28 * d), (.36 * d, 0)], n, fin, seuil=50)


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
NICHE = (-199.9, -219.75)                                       # la vraie niche s'arrete vers -218,6 (manuel, N960DH) ; le contrat reserve jusqu'a -219,6


def _place():
    """profondeur disponible derriere la tole au droit de l'escalier releve, le long du bord bas ; l'escalier ne descend pas sous y = -17,75."""
    D = np.linspace(.3, 1.6, 27); E3 = bord(L[:-1], 0, 0)[:, :3, 2]; out = np.full(len(C), 1.6)
    for i in np.nonzero((A < NICHE[0] + .5) & (A > NICHE[1] - .5) & (Y < 0))[0]:
        q = P0[i] - .45 * E3[i] - D[:, None] * N0[i]; ok = (q[:, 1] < -17.75) | (q[:, 0] > X_ESC(q[:, 1], np.clip(A[i], *NICHE[::-1])) + .03); out[i] = D[ok].max() if ok.any() else .3
    return out


PLACE = _place()
_fd = np.clip(PLACE / 1.20, .3, 1.0) * (.70 - .08 * f_ba)        # hauteur du rebord clair : 0,73 po devant, derriere et en haut, 0,65 po en bas [M]
E_MUR = -1.0 * (1 - f_ba) - .42 * f_ba                          # fond de la feuillure ou passent les verins
def _sed(P):
    """abscisse du bord, ecart e et profondeur d de points H (pied sur la peau cherche par iteration)."""
    P = np.asarray(P, float); q = K.de_points(P)
    for _ in range(3): x = K.point(q); n = K.normale(q); d = ((P - x) * n).sum(1); q = K.de_points(P - d[:, None] * n)
    v = q[:, None] - _cf[None]; j = np.argmin(np.linalg.norm(v, axis=2), axis=1); w = v[np.arange(len(P)), j]; return _sf[j], np.sign((w * _wf[j]).sum(1)) * np.linalg.norm(w, axis=1), d


_VA, _VB = (np.array(v) for v in MV.VERINS["VERIN_CAB_AR"]); _VS, _VE, _VD = _sed(_VA + np.linspace(0, 1, 15)[:, None] * (_VB - _VA))      # axe du verin arriere ferme, dans le repere du bord
EAX, DAX = (lambda s, v=v: np.interp(s, _VS, v) for v in (_VE, _VD)); _VY = K.point(np.stack([np.interp(_VS, _sf, _cf[:, i]) for i in (0, 1)], 1))[:, 1]
_dav = np.clip(-(x_peau(np.clip(Y, -19, 13), A) - 24.12) / 1.02, -1.9, -1.14)                 # place de la main courante repliee : rien a x < 24 devant a = -198,6
D_MUR = np.where(A > -205, _dav, -2.42); D_MUR = D_MUR * (1 - f_ba) - .70 * f_ba
E_AV = lambda y: np.interp(y, [8.0, 10.0, 12.4, 15.0, 18.0, 21.4, 24.0, 26.7, 27.7, 29.0], [-1.55, -1.57, -1.74, -1.85, -1.85, -1.72, -1.60, -1.58, -1.50, -1.36])      # retrait du bord avant de la garniture claire, moyenne des deux photos porte ouverte, rapportee a la silhouette de la porte [M]
E_AR = lambda y: np.interp(y, _VY, np.minimum(-.94, _VE - .435)) - .05 * rampe(y, 23.0, 27.0)      # bord arriere : la garniture longe le verin ferme, couche entre elle et le montant [M] deux photos porte ouverte, TBM 910
def coin(cote, e_lat, e_ha, r):
    """angle haut (cote "av" ou "ar") arrondi au rayon r, entre le retrait e_lat (fonction de y) du cote et e_ha du haut : points de l'arc, du haut vers le cote, et ligne brisee haut + arc + cote."""
    av = cote == "av"; f, zo = (f_av, A > -206) if av else (f_ar, A < -230)
    ha, la = np.nonzero((f_ha > .99) & zo)[0], np.nonzero((f > .99) & (Y > 26) & (Y < 32))[0]; q = C[ha] + e_ha * W[ha]; p = C[la] + np.broadcast_to(np.asarray(e_lat(Y[la]), float), len(la))[:, None] * W[la]; sg = 1 if av else -1
    p0, u0, p1, u1 = q.mean(0), sg * (q[np.argmax(q[:, 1])] - q[np.argmin(q[:, 1])]), p.mean(0), p[np.argmin(p[:, 0])] - p[np.argmax(p[:, 0])]; u0, u1 = u0 / np.linalg.norm(u0), u1 / np.linalg.norm(u1); som = p0 + np.linalg.solve(np.stack([u0, -u1], 1), p1 - p0)[0] * u0      # sommet du coin vif
    b = u1 - u0; b /= np.linalg.norm(b); d = math.acos(np.clip(-u0 @ u1, -1, 1)) / 2; ce = som + r / math.sin(d) * b; v0, v1 = som - r / math.tan(d) * u0 - ce, som + r / math.tan(d) * u1 - ce; w = math.acos(np.clip(v0 @ v1 / r ** 2, -1, 1)); t = np.linspace(0, 1, 8)[:, None]
    arc = ce + (np.sin((1 - t) * w) * v0 + np.sin(t * w) * v1) / math.sin(w); return arc, np.concatenate([[arc[0] - 9 * u0], arc, [arc[-1] + 9 * u1]])


def ecart(L_, c, w, ok):
    """retrait, le long des normales w du bord aux points c, de la ligne brisee L_ (nan hors de la zone ok)."""
    e = np.full(len(c), np.nan)
    for i in np.nonzero(ok)[0]:
        for a_, b_ in zip(L_[:-1], L_[1:]):
            z = np.linalg.solve(np.stack([w[i], a_ - b_], 1), a_ - c[i])
            if -1e-9 <= z[1] <= 1 + 1e-9: e[i] = z[0] if np.isnan(e[i]) else max(e[i], z[0])
    return e


_ZAV, _ZAR = (lambda a, y: (a > -203) & (y > 26)), (lambda a, y: (a < -232) & (y > 26)); ARC_AV, _ca = coin("av", E_AV, -.42, 2.0); ARC_AR, _cr = coin("ar", E_AR, -.42, 2.2); _ca, _cr = ecart(_ca, C, W, _ZAV(A, Y)), ecart(_cr, C, W, _ZAR(A, Y)); E_GARNI = np.where(np.isnan(_ca), np.where(np.isnan(_cr), -.42 * f_ha + E_AV(Y) * f_av + E_AR(Y) * f_ar - .5 * f_ba, _cr), _ca)      # angles hauts arrondis, vus sur les deux photos porte ouverte [M]
E_MUR = np.where((A < -230) & (Y > 8.0), np.minimum(E_MUR, E_GARNI - .05), E_MUR)      # a l'arriere le mur du chant suit la garniture, dont le retour clair le couvre
LEVRE_AV = coin("av", lambda y: E_AV(y) + .07, -.60, 2.0)[1]; _eb = _VE[-1] - .455      # levre et arete du canal dans l'angle haut arriere : grand arrondi d'un seul trait [M]
LEVRE_AR, ARETE_AR = coin("ar", lambda y: _eb - .42, -.60, 4.0)[1], coin("ar", lambda y: _eb, -.50, 3.0)[1]
E_DOS = -1.34 * (1 - f_ba) - .80 * f_ba; E_MUR_AV = -1.0; _pl = (A > -205) & (Y > 8.9); E_DOS = np.where(_pl, np.minimum(E_DOS, E_GARNI - .22), E_DOS); D_MUR = np.where(_pl, D_MUR + (-2.30 - D_MUR) * rampe(Y, 9.2, 11.6), D_MUR)      # plage noire entre le mur du chant et la garniture claire
D_MUR = np.where((A > -205) & (Y > -.6) & (Y < 2.9), np.minimum(D_MUR, -2.22), D_MUR); E_DOS = np.where((A < -230) & (Y > 8.0), np.minimum(np.minimum(E_DOS, E_GARNI - .22), E_MUR - .30), E_DOS)      # le mur descend sous la bague du pene avant


EC = lambda a: np.interp(a, [-215.0, -204.0], [.28, .345])      # recul du bord de la tole, compte depuis l'axe : a 102,5 deg ce bord repose juste au-dessus du toit


def _t_axe(C1):
    """distance a l'axe de la charniere, le long de la peau, de points de la carte (positive cote porte)."""
    X = K.point(np.asarray(C1, float)); O, t_, n, h = _coupe_axe(X[:, 2]); return ((X - O) * t_).sum(1), X


def _encoche(C1):
    """le bord haut de la tole recule devant les noeuds de la charniere, qui sont visibles du dehors ; a l'avant il rejoint l'arrondi du coin."""
    t, X = _t_axe(C1); i = np.nonzero((X[:, 1] > 27) & (t < EC(X[:, 2])) & (X[:, 2] > EN1))[0]; assert np.all(np.diff(i) == 1), i
    i0, i1 = i[0], i[-1]; av = i1 if X[i1, 2] > X[i0, 2] else i0; l = av + (1 if av == i1 else -1); bout = C1[av] + (EC(X[av, 2]) - t[av]) / (t[l] - t[av]) * (C1[l] - C1[av])                # la ou l'arrondi du coin croise la ligne de recul
    a = np.linspace(EN1, bout[1], 15); O, t_, n, h = _coupe_axe(a); q = K.de_points(O + EC(a)[:, None] * t_); q[-1] = bout; z = C1[max(i0 - 1, 0):i1 + 2]; z = z[np.argsort(z[:, 1])]; neuf = np.concatenate([[[np.interp(EN1, z[:, 1], z[:, 0]), EN1]], q])
    return np.concatenate([C1[:i0], neuf if av == i1 else neuf[::-1], C1[i1 + 1:]])


for _i in np.nonzero((A < -230) & (Y < -8))[0]:                  # angle bas arriere : le fond du chant doit passer sous le nez du plancher
    _d = np.linspace(.6, 2.5, 39); _p = K.point(np.repeat((C[_i] + E_DOS[_i] * W[_i])[None], len(_d), 0), -_d); _ko = np.nonzero((_p[:, 0] < 18.68) & (_p[:, 1] > y_arc(_p[:, 0], _p[:, 2])))[0]
    if len(_ko): D_MUR[_i] = max(D_MUR[_i], -float(_d[max(_ko[0] - 1, 0)]))


_bar = (A < -230) & (Y < -13); D_MUR = np.where(_bar, np.maximum(D_MUR, np.interp(Y, [-17.4, -16.9, -16.0, -15.5], [-.70, -.80, -1.85, -2.42])), D_MUR); _dm = np.maximum(np.maximum(np.roll(D_MUR, 1), np.roll(D_MUR, -1)), D_MUR); D_MUR = np.where(_bar, (np.roll(_dm, 1) + _dm + np.roll(_dm, -1)) / 3, D_MUR)      # et reste sous l'arc du nez du plancher


def tole():
    k, C1 = F.panneau("cabine"); C1 = _encoche(C1); tr = [F.dans(k, "F3", JEU), T.decale(CUVETTE, -.14)] + [rond(y, a, R_VE) for y, a in VOY_EXT]; s = np.arange(lieu(-6, "av"), lieu(-6, "ar") + LT * (lieu(-6, "ar") < lieu(-6, "av")), 1.25); c, w = ligne(s)
    return T.tole("PC_TOLE", k, C1, trous=tr, maille=(2.2, 4.6), bord=(1.25, 3.0), aretes=[c - 1.0 * w], fin_dos="interieur_noir")      # dos noir : aucun vert d'appret ne se voit au bord des garnitures [P] N2PD, D-FFUN


def _recul():
    """retrait du rebord clair et de son retour derriere les noeuds de la charniere, au droit de la tole reculee."""
    t, X = _t_axe(C); return np.where((X[:, 1] > 27) & (X[:, 2] > -239.0) & (X[:, 2] < -196.6), np.minimum(0, t - .295), 0.0)


def lisere():
    """filet clair de 2 mm au ras de la peau, tout le tour du chant [M] F-HAHF, N960DH, F-HTBM."""
    r = _recul(); return lisse(moul(section((-.34, -.046), (-.066 + r, -.046), (-.047 + r, -.062), (-.050 + r, -.134), (-.34, -.136)), "cadre_porte_gris"), 55)
L_JOINT, H_JOINT, R_JOINT = .335, .195, .16                    # bande tubulaire de la porte : 17 mm de large sous le filet clair, 4,5 mm de relief, bords ronds, dessus a peine bombe [M] F-HAHF et N960DH porte ouverte, l'ecart des crochets pour regle


def _coupe_joint():
    """section de la bande (en travers, relief), du dedans vers la peau, et place de chaque segment sur la bande commune, en mm depuis son milieu : fines nervures en long, et au milieu deux rangs de trous fins, discrets."""
    b, r = L_JOINT - R_JOINT, R_JOINT; p = lambda t: (r * math.cos(math.radians(t)), .02 + r * math.sin(math.radians(t))); x = .0886
    return [(u - b, h) for u, h in map(p, (155, 122, 90))] + [(-x, H_JOINT), (x, H_JOINT)] + [(b + u, h) for u, h in map(p, (90, 45, 0))], [(19.6, 18.2), (18.2, 16.8), (16.8, 18.2), (-.95, 3.55), (18.2, 16.8), (16.8, 18.9), (18.9, 20.9)]


def _pose_joint(s):
    """repere de la bande le long du bord : ecart et hauteur de son milieu, penchee de 8 degres vers le dedans d'ou on la regarde, de 25 en bas pour ne pas cacher les crochets ; rend aussi la fonction (en travers, relief) -> (e, d)."""
    t = np.radians(8 + 17 * _sur(f_ba, s)); c, n = np.cos(t), np.sin(t); E = -.064 - np.max([x * n + h * c for x, h in _coupe_joint()[0]], 0) + _sur(_recul(), s); D = -.136 - L_JOINT * c + .02 * n; return t, E, D, lambda x, h: (E + x * n + h * c, D + x * c - h * n)


def joint_porte():
    """bande gris moyen tout le tour de la porte, striee en long, contre laquelle appuient les levres du cadre."""
    s = L[:-1]; t, E, D, _ = _pose_joint(s); M_ = bord(s, E, D); S_, v = _coupe_joint()
    if (M_[1, :3, 3] - M_[0, :3, 3]) @ M_[0, :3, 0] < 0: S_, v = [(-x, h) for x, h in S_[::-1]], [(b, a) for a, b in v[::-1]]      # le contour tourne dans l'autre sens : le dedans reste du bon cote
    p = RB.ruban(M_[:, :3, 3], np.cos(t)[:, None] * M_[:, :3, 2] - np.sin(t)[:, None] * M_[:, :3, 1], "joint_perfore", section=S_, ferme=True); b = RB.B["joint_perfore"]; g = lambda y: b["v0"] + (b["v1"] - b["v0"]) * (.5 + y / b["haut_mm"]); m = len(v)
    for i, u in enumerate(p.uv): c, d = (g(y) for y in v[i % m]); p.uv[i] = [(u[0][0], c), (u[1][0], c), (u[2][0], d), (u[3][0], d)]
    return p


def chant():
    """chant noir : fond de la bande grise, petite levre arrondie qui la retient, plage etroite, puis mur ou se logent les verins ; en bas la levre redescend sur la plage des crochets. Memes abscisses que la bande : leur ligne commune est reguliere."""
    s = L[:-1]; f = lambda v: _sur(v, s); t, E, D, q = _pose_joint(s); l = [q(x, h) for x, h in ((-.321, .104), (-.340, .129), (-.392, .136), (-.437, .102))]; dp = l[-1][1]; m = f(E_MUR); w = np.minimum(m, l[-1][0] - .05); d = np.minimum(f(D_MUR), -.70); o = np.minimum(f(E_DOS), w - .12); r = f(_recul())
    return lisse(moul(section((o, d), (o, -.50), (-.36 + r, -.46), *l, (w, dp), (w, d + .05 * np.tanh((dp - d) / .1)), (w - .05, d), n=len(s)), "interieur_noir"), 50)


# ------------------------------------------------------------------ 2. l'encadrement fixe
def _creux(n):
    """ce que l'habillage doit reculer pour cacher un verin ferme : profondeur au-dela de -2,75, en fonction de la hauteur du bord."""
    a, b = (np.array(v) for v in MV.VERINS[n]); p = a + np.linspace(0, 1, 15)[:, None] * (b - a); q = K.de_points(p); x = K.point(q); y, d = x[:, 1], ((p - x) * K.normale(q)).sum(1); o = np.argsort(y); y, d = y[o], np.minimum(0, d[o] - .76 + 2.75); return np.r_[y[0] - 2.2, y, y[-1] + 2.2], np.r_[0, d, 0]
_CAV = _creux("VERIN_CAB_AV")
Y_ENT = (.42, 11.35)                                            # echancrure du montant arriere : le montant noir y porte la rotule du verin et les poulies [M] F-HAHF, N960DH, N330KT
Y_CAN = 9.42                                                    # bout du canal ou se couche le verin ; dessous, un pave clair plein jusqu'a la limite clair / fonce [M]


def joint():
    """joint a quatre levres de l'encadrement."""
    c, w = ligne(SG); e = .15 * _sur(f_ha, SG); return lisse(moul(section((.36, -.065), (.03 + e, -.065), (-.055 + e, -.13), (.02 + e, -.22), (-.055 + e, -.33), (.02 + e, -.42), (-.055 + e, -.53), (.02 + e, -.62), (-.055 + e, -.73), (.02 + e, -.95), (.36, -.95), n=len(SG)), "joint_noir", c, w), 125)


def _trajet(s0, s1, plus=()):
    """troncon ouvert du contour entre deux abscisses (s croissant, au besoin en passant par l'origine), avec des abscisses ajoutees : points, directions, s."""
    s1 = s1 + LT if s1 < s0 else s1; q = np.r_[SG, SG + LT]; v = np.array(plus, float); v = v[(v > s0 + .06) & (v < s1 - .06)]; q = q[(q > s0 + .15) & (q < s1 - .15)]
    if len(v): q = np.sort(np.r_[q[np.abs(q[:, None] - v).min(1) > .22], v])
    s = np.r_[s0, q, s1]; c, w = ligne(s); return c, w, s % LT


def _sur(v, s): return np.interp(s, L, np.r_[v, v[:1]])          # valeur v du contour aux abscisses s


S_BAS_AV, S_BAS_AR = 42.5, lieu(-236.5, "ba")                                 # l'habillage tourne dans les coins et finit pose sur le seuil [M] TBM 910
S_TAB_AV, S_TAB_AR = lieu(Y_TAB, "av"), lieu(8.1, "ar")        # limite clair / fonce [M]
S_JAR, S_JAV = lieu(-235.6, "ha"), lieu(-201.4, "ha")        # joints du linteau clair [M] F-HAHF, et N960DH pour l'avant


def bande_noire():
    c, w, s = _trajet(S_BAS_AR, S_BAS_AV); e = _sur(.15 * f_ha, s); return lisse(moul(section((.34, -.90), (.0 + e, -.90), (-.03 + e, -.94), (-.03 + e, -1.40), (.34, -1.40), n=len(s)), "interieur_noir", c, w, False), 58)


def coin_seuil():
    """paroi arrondie du coin avant bas : elle prolonge l'habillage du montant vers l'interieur, jusque sous le bord du plancher [M] TBM 910."""
    s = np.linspace(39.05, S_BAS_AV + .1, 8); a, b = pts(s, .06, -2.70), pts(s, .12, -2.70); x = np.full(len(s), 18.47); return loft(np.stack([a, np.stack([x, a[:, 1], a[:, 2]], 1), np.stack([x, b[:, 1], b[:, 2]], 1), np.stack([a[:, 0], b[:, 1], b[:, 2]], 1)], 1), FIN_BAS)


_YC, _XC = [-15.80, -14.9, -13.6, -12.0, -10.0, -6.0, -2.0, 9.42], [21.25, 21.45, 21.80, 22.15, 22.62, 23.12, 23.38, 23.42]      # caisson du montant avant : hauteurs, et x ou il s'accroche a l'habillage
def caisson_montant():
    """caisson d'habillage du montant avant, derriere la main courante : creux ou elle se couche, arete roulee cote cabine, pied evase pose sur la tole de seuil, dessus plaque comme la tablette [P] N330KT, N2PD ; place a .5 pres."""
    S_ = []; e = lambda y: rampe(-y, 13.2, 15.8)                                                        # evasement du pied
    for y, xh in zip(_YC, _XC):
        k = float(e(y)); x0, x1, ab = 20.10 + .15 * k, 19.36 - .25 * k, -197.60 - .35 * k; r = .37 + .20 * k; P = [(xh, -195.60), (20.80, -195.62), (x0 + .22, -195.72), (x0 + .05, -195.95), (x0, -196.30), (x0, ab + r)] + [((x0 + x1) / 2 + (x0 - x1) / 2 * math.cos(t), ab + r - r * math.sin(t)) for t in np.radians([30, 60, 90, 120, 150])] + [(x1, ab + r), (x1, -194.90), (x1 + .10, -194.45), (x1 + .45, -194.25), (min(xh, 21.9), -194.25), (min(xh, 21.9), -195.0), (xh, -195.0)]
        S_.append(np.array([(x, y, a) for x, a in P]))
    E, t, n, l = MV.seuil(AS0); i = E[0] + l[0] * t[0]; pied = S_[0].copy(); pied[:, 1] = np.interp(pied[:, 0], [i[0], E[0][0]], [Y_PL + .02, E[0][1] + .02]); S_ = [pied] + S_      # le pied suit la tole de seuil inclinee
    h = S_[-1].copy(); c = np.array([21.0, 0, -195.6]); u = h - c; u[:, 1] = 0; u /= np.linalg.norm(u, axis=1)[:, None]; m = h[:, 0] < 20.9; d = [h + (0, .005, 0), h + (0, .035, 0) + .05 * u * m[:, None], h + (0, .15, 0) + .06 * u * m[:, None], h + (0, .20, 0) + .02 * u * m[:, None]]
    return lisse(loft(S_, FIN_BAS), 50) + lisse(loft(d, FIN_TAB), 40)


def habillage(haut):
    """encadrement moule : face inclinee vers la porte, caissons des verins, levre et collerette contre la garniture de cabine. Montant arriere : un canal ouvert vers la porte recoit le verin, borde d'une levre plate ; il s'efface peu a peu dans le pave clair, jusqu'a la limite clair / fonce [M] N330KT."""
    X_ = [lieu(v, "ar") for v in (-2.75, -2.05, -1.35, .25, .60, 7.1, 9.30, 9.62, 9.95, 10.28, 10.62, 10.95, 11.2, 11.52)] + [lieu(v, "ha") for v in (-237.55, -236.85, -236.2, -234.7)]; L_ = [_trajet(p, q, X_) for p, q in ((S_TAB_AR, S_JAR - .035), (S_JAR + .035, S_JAV - .035), (S_JAV + .035, S_TAB_AV))] if haut else [_trajet(S_BAS_AR, S_TAB_AR, X_), _trajet(S_TAB_AV, S_BAS_AV)]; R = Piece()
    for c, w, s in L_:
        fh, fv, fr, fb = (_sur(v, s) for v in (f_ha, f_av, f_ar, f_ba)); y = _sur(Y, s); a = _sur(A, s); ar = a < -230; cx = np.where(a > -205, np.interp(y, *_CAV) * fv, 0) * (y > 5); avb = np.where(a > -205, 1.0, 0.0) * (1 - rampe(y, 10.6, 11.3)); en = np.where(ar, rampe(y, Y_ENT[0] - .16, Y_ENT[0] + .16) * (1 - rampe(y, Y_ENT[1] - .14, Y_ENT[1] + .14)), 0.0)
        eL = -.60 * fh + (E_AV(y) + .07) * fv; ca = ecart(LEVRE_AV, c, w, _ZAV(a, y)); eL = np.where(np.isnan(ca), eL, ca); eL = eL * (1 - avb) + .13 * avb; eL = eL * (1 - fb) + .13 * fb; dL = -2.75 + cx - .10 * fh; h0 = .15 * fh; cq = rampe(s, 37.4, 39.0) * (s < 47)
        e6 = np.minimum(-.05, -.30 * fh - .08 * (1 - fh)) * (1 - avb) + .05 * avb; e7 = np.where(eL > 0, .26, np.minimum(e6 - .02, eL + .14)); e7, eL, bo = e7 * (1 - cq) + .055 * cq, eL * (1 - cq) + .052 * cq, .10 * (1 - cq) + .006 * cq
        k = .24 * en; dF = np.maximum(dL + .16, -2.68) + (-.01) * (dL > -2.80); eC, d5, d6, d7, d8, dR = eL + bo, np.full(len(s), -1.43), np.full(len(s), -2.42), dL + .16, dL + .16, dL + .08
        if haut:                                                # montant arriere : pave plein sous la rotule, puis canal du verin
            can = rampe(y, 9.30, 10.95); mi = lambda u, v: u * can + v * (1 - can); ecr = mi(EAX(s) - .455, -.66); elv = mi(EAX(s) - .875, -.84); s0 = np.minimum(-2.86, DAX(s) - .47) - np.maximum(.55 - abs(DAX(s) + 2.39), 0) ** 2 / 2.2; sol = mi(s0, -2.31); z = lambda n, v: np.where(ar, n * fr + v * (1 - fr), v)
            cl, cc = (ecart(q, c, w, _ZAR(a, y)) for q in (LEVRE_AR, ARETE_AR)); eL, eC, d8, dL = np.where(np.isnan(cl), z(elv, eL), cl), np.where(np.isnan(cc), z(ecr, eC), cc), z(sol, d8), z(np.minimum(sol - .16, -2.92), dL); d7 = np.where(ar, z(mi(s0, -2.29), d7), d7); dF = np.where(ar, np.minimum(-2.70, dF) * fr + dF * (1 - fr), dF); dF = np.where(ar, np.maximum(dF, d8 - .39 * (1 - can) - .01), dF); dR = np.where(ar, np.maximum(dL + .06, -2.86 - .10 * fh), dR)
            d5 = np.where(ar, -1.43 - .50 * en, d5); e7 = np.where(ar, mi(e6 - .03, -.34), e7); e6 = np.where(ar, mi(e6, -.02), e6); d6 = np.where(ar, mi(d6, -1.99), d6)
        else:                                                   # sous la limite : derriere le montant noir, avec une large levre jusqu'a la garniture basse [M] N330KT
            e6 = np.where(ar, .32 * en - .08, e6); eL = np.where(ar, e_levre(y), eL); eC = np.where(ar, eL + .10, eC); e7 = np.where(ar, e6 - .02, e7)          # dans le coin bas la levre reste au ras de la face : elle entre d'un trait net dans le bord roule de la moquette
        P = section((1.15, -2.61), (np.maximum(.40, .32 + k), -2.61), (.20 + k, -2.48), (.20 + k, -1.36), (.02 + h0 + k, -1.36), (-.03 + h0 * .6 + k, d5), (e6, d6), (e7, d7), (eC, d8), (eC, dF), (eL, dF), (eL, dR), (eC, dL), (np.maximum(.25, eL + .2), dL), (1.09, -2.75), (1.15, -2.69), n=len(s)); R = R + moul(P, "garniture_claire" if haut else FIN_BAS, c, w, False)
    return lisse(R if haut else R + coin_seuil(), 48) if haut else lisse(R + coin_seuil(), 48) + caisson_montant()


# ------------------------------------------------------------------ 3. charniere a piano, baguette, gouttiere
EN0, EN1 = -199.40, -237.70                                     # echancrure de la tole, bouts de la bande ronde [M] F-HAHF, N330KT
CH0, CH1, N_NOEUDS, R_NOEUD = -200.70, -236.50, 72, .30         # noeuds de la charniere : bande demi-ronde continue, large de .57 au ras de la peau (l'axe est .05 a .10 dessous) ; pas .497 [M] N330KT


def _coupe_axe(a):
    """section au droit de l'axe : point de l'axe, t (vers l'exterieur, le long de la peau), n (normale), hauteur de l'axe au-dessus de la peau."""
    a = np.atleast_1d(np.asarray(a, float)); O = AXE(a); th = S.theta_x(O[:, 0], a); Q = S.point(th, a); N = S.normale(th, a); h = ((O - Q) * N).sum(1); u = B0 - A0; u = u / np.linalg.norm(u); t = np.cross(N, u); t /= np.linalg.norm(t, axis=1)[:, None]; t *= np.sign(t[:, :1]); n = np.cross(u, t); n *= np.sign((n * N).sum(1, keepdims=True)); return O, t, n, h


def _carte_axe(a, dt):
    """points (u, a) de la peau a la distance dt de l'axe (dt > 0 : cote porte)."""
    O, t, n, h = _coupe_axe(a); return K.de_points(O + np.broadcast_to(np.asarray(dt, float), len(O))[:, None] * t - h[:, None] * n)


def noeuds(mobile):
    """un noeud sur deux : demi-rond complet, dont la feuille part sous la tole ; les noeuds se touchent presque (jeu .012), la bande parait continue."""
    p = (CH0 - CH1) / N_NOEUDS; R = Piece(); r = R_NOEUD; sg = 1 if mobile else -1; g = np.radians(np.linspace(-90, 150, 7)); k = [i for i in range(N_NOEUDS) if (i % 2 == 1) == mobile]; ac = np.array([CH0 - p * (i + .5) for i in k]); O, t, n, h = _coupe_axe(ac); u = (A0 - B0) / np.linalg.norm(A0 - B0)
    for j in range(len(k)):
        q = np.stack([-sg * r * np.cos(g), r * np.sin(g)], 1); hf = -h[j] - .05; l = p / 2 - .006                  # hf : dessus de la feuille, sous la peau (-h : hauteur de la peau sur l'axe)
        c = np.concatenate([q, [(sg * .37, hf - .03), (sg * .22, min(hf - .11, -r * .62))]]); R = R + loft([O[j] + z * u + c[:, :1] * t[j] + c[:, 1:] * n[j] for z in (-l, l)], "fuselage_ext")
    return lisse(R, 45)          # le demi-rond est lisse, ses bouts restent nets


def auget():
    """fond noir mat sous les noeuds, d'un bout a l'autre : on ne voit pas le jour a travers la charniere."""
    a = np.linspace(EN0 - .55, -235.4, 8); O, t, n, h = _coupe_axe(a); g = np.radians(np.linspace(-35, -180, 7)); c = [(.315 * math.cos(v), .315 * math.sin(v)) for v in g] + [(-.40, -.02), (-.40, -.36), (.10, -.42), (.30, -.30)]; return loft(np.stack([O + x * t + y * n for x, y in c], 1), "peinture_noire")


_AB, _BLO, _BHI, _BRI = [-242.87, -238.8, -215.0, -207.0, -198.7, -192.94], [-.72, -1.08, -1.12, -1.26, -1.32, -.66], [-.64, -.32, -.31, -.32, -.33, -.58], [-.69, -.74, -.77, -.92, -.97, -.63]
def baguette():
    """baguette fixe : bande rapportee sur le toit, queues pointues aux deux bouts."""
    a = np.concatenate([[-192.94, -194.6, -196.6], np.linspace(-198.7, -238.8, 13), [-240.2, -241.6, -242.87]]); C1 = np.concatenate([_carte_axe(a, np.interp(a, _AB, _BLO)), _carte_axe(a, np.interp(a, _AB, _BHI))[::-1]]); return T.tole("PC_BAGUETTE", K, C1, d0=-.03, d1=.075, maille=(1.2, 3.4), bord=(1.0, 3.2), biseau=.03, fin_dos="fuselage_ext")


def feuille():
    """feuille mobile de la charniere, sur la tole de la porte."""
    a = np.linspace(-198.97, EN1 + .12, 13); C1 = np.concatenate([_carte_axe(a, np.maximum(EC(a) - .02, .312)), _carte_axe(a, .98)[::-1]]); return T.tole("PC_FEUILLE", K, C1, d0=-.09, d1=.055, maille=(1.2, 3.4), bord=(1.0, 3.2), biseau=.025, fin_dos="fuselage_ext")


def embouts():
    """la bande ronde continue au-dela des noeuds, devant et derriere la porte, et s'efface en bout [M] F-HAHF, N330KT."""
    R = Piece()
    for a0, a1 in ((EN0, CH0 + .006), (EN1, CH1 - .006)):
        v = np.array([a0, a0 + .10 * (a1 - a0), a0 + .28 * (a1 - a0), a1]); O, t, n, h = _coupe_axe(v); g = np.radians(np.linspace(-20, 200, 11)); S_ = []
        for j, k in enumerate((.55, .86, 1.0, 1.0)): c = [(R_NOEUD * k * math.cos(q), R_NOEUD * k * math.sin(q) + (1 - k) * -.04) for q in g] + [(-.25, -.11), (.25, -.11)]; S_.append(O[j] + np.array([x for x, _ in c])[:, None] * t[j] + np.array([y for _, y in c])[:, None] * n[j])
        R = R + loft(S_, "fuselage_ext")
    return lisse(R, 40)


def gousset():
    """petit coin de tole du toit, entre l'arrondi avant de l'ouverture et la bande ronde : sans lui on verrait un trou devant la charniere."""
    t, X = _t_axe(C); h = X[:, 1] > 27; k = t - EC(X[:, 2]) + .06; i = [j for j in np.nonzero(h[:-1] & h[1:] & (k[:-1] * k[1:] < 0))[0] if X[j, 2] > EN0][0]; b = C[i] + k[i] / (k[i] - k[i + 1]) * (C[i + 1] - C[i])      # b : ou l'arrondi du coin croise le bord haut de la porte
    m = h & (X[:, 2] > EN0 - 1.5) & (k < -.02); q = (C + .025 * W)[m]; q = q[np.argsort(-q[:, 1])]; f = EN0 - .5; q = np.concatenate([q[q[:, 1] > f], [(np.interp(-f, -q[:, 1], q[:, 0]), f)]]); a = np.linspace(b[1], f, 9)[1:]; return T.tole("PC_GOUSSET", K, np.concatenate([[b], q, _carte_axe(a, EC(a) - .06)[::-1]]), d0=-.08, d1=-.004, maille=(.6, 1.2), bord=(.15, .9), biseau=.004, fin_dos="peinture_noire")


def rivets_baguette():
    """rang de points bombes clairs, un tous les 20 mm, sur la baguette [M] : decalcomanie."""
    a = np.linspace(-194.4, -241.8, 15); q = _carte_axe(a, np.interp(a, _AB, _BRI)); return RB.ruban(K.point(q, .075), K.normale(q), "rivets", leve=.004)


def rivets_feuille():
    """sur la porte, un rivet tous les 40 mm [M] : decalcomanie."""
    a = np.arange(-201.4, -236.6, -1.574); q = _carte_axe(a, .66); return RB.pastille(list(zip(K.point(q, .055), K.normale(q))), "rivets", leve=.004)


def gouttiere():
    c, w, s = _trajet(lieu(-236.8, "ha"), lieu(-199.3, "ha")); p = moul(section((.2, -1.235), (-.17, -1.235), (-.17, -1.185), (-.235, -1.185), (-.25, -1.20), (-.25, -1.31), (.2, -1.31), n=len(s)), "peinture_noire", c, w, False)
    # deux pattes au tiers et aux deux tiers : l'avant en crochet, l'arriere arrondie avec sa vis
    for a, q in ((-212.2, [(.30, .02), (.18, -.40), (.10, -.80), (-.02, -1.02), (-.22, -.92), (-.34, -.55), (-.34, .02)]), (-226.2, [(-.26, .02), (-.26, -.62), (-.16, -.86), (0, -.93), (.16, -.86), (.26, -.62), (.26, .02)])):
        th = math.radians(20); M_ = bord(lieu(a, "ha"), -.15, -1.27)[0] @ repere((0, 0, 0), (0, math.sin(th), -math.cos(th)), (-1, 0, 0)); p = p + bloc(adouci(q, .07), -.05, .05, .02, "peinture_noire").T(M_)
        if a < -220: p = p + tete(.12, "visserie", 8).T(M_ @ tra(0, -.62, .05))
    return p


# ------------------------------------------------------------------ 4. seuil, gaches
Y_PL = F.PLANCHER
AS0, AS1 = -197.30, -236.40                                     # bouts de la tole de seuil [P] N2PD ; sa coupe est dans mouv_fus_porte_cabine.seuil, dont l'escalier se sert aussi
A_CR = (-207.7, -221.7, -232.8)                                 # stations des trois crochets [M] F-HAHF, N960DH, figure 7.2.4
Y_GACHE = lambda a: np.interp(a, [-232.8, -221.7, -207.7], [-17.40, -17.00, -16.47])      # hauteur de l'axe des galets [M] N2PD et N330KT, a .4 pres : ils descendent vers l'arriere avec la tole
X_G, Y_G, R_GALET = 1.95, .34, .38                              # place de l'axe du galet dans le repere d'un crochet ; galet de bronze de .76 de diametre, long de 1,2 [P] N2PD
PV0, PV1 = (np.array(v) for v in MV.PIV_CR); _v = (PV0 - PV1) / np.linalg.norm(PV0 - PV1)      # axe commun de rotation des crochets
T_B = np.array([math.cos(math.radians(121)), math.sin(math.radians(121))]); N_B = np.array([-T_B[1], T_B[0]]); L_BANDE = 2.95      # bande noire du bas : t monte vers l'interieur, n sort vers le seuil ; largeur [M]


def _dans_axe(v):
    v = np.array([v[0], v[1], 0.0]); v = v - (v @ _v) * _v; return v / np.linalg.norm(v)


def piv_crochet(a): return PV0 + (a - PV0[2]) / (PV1[2] - PV0[2]) * (PV1 - PV0)


def rep_crochet(a):
    """repere d'un crochet verrouille : origine sur son axe de rotation, X vers la gache, Y vers le seuil, Z vers le nez ; rend aussi le centre du galet de la gache."""
    p = piv_crochet(a); x = _dans_axe((-1, 0)); y = np.cross(_v, x); r = math.hypot(X_G, Y_G); t = math.asin((float(Y_GACHE(a)) - p[1]) / (r * y[1])); q = p + r * (math.cos(t) * x + math.sin(t) * y); b = t - math.atan2(Y_G, X_G); return repere(p, _v, math.cos(b) * x + math.sin(b) * y), q


def rep_gache(a):
    """axe d'un galet, pose sur la tole inclinee : Z vers le nez le long du bord, Y normale a la tole, X vers l'exterieur ; rend aussi la hauteur de l'axe au-dessus de la tole."""
    q = rep_crochet(a)[1]; E, t, n, l = MV.seuil(a); return repere(q, _v, np.cross((*n[0], 0.0), _v)), float((q[:2] - E[0]) @ n[0])


_lb = [ligne(lieu(v, "ba")) for v in (-233.0, -203.0)]; _qb0, _ub, _wb = _lb[0][0][0], (_lb[1][0][0] - _lb[0][0][0]) / (_lb[1][0][0] - _lb[0][0][0])[1], (_lb[0][1][0] + _lb[1][1][0]) / 2
def pied_ouverture(a, e, d):
    """points au droit du bord bas de l'ouverture, prolonge tout droit sous les coins : e hors du contour, d hors de la peau."""
    a = np.atleast_1d(np.asarray(a, float)); q = K.point(_qb0 + (a - _qb0[1])[:, None] * _ub + e * _wb, np.full(len(a), float(d))); q[:, 2] = a; return q


def seuil():
    """tole de seuil polie, d'une piece et sans contremarche ; profil noir a levres entre elle et le joint ; bord roule de la moquette, avec un filet de bronze entre les jambes de l'escalier."""
    a = np.array([AS0, -199.0, -201.0, -205.0, -207.7, -211.0, -215.0, -218.6, -221.7, -227.0, -232.8, AS1]); E, t, n, l = MV.seuil(a); g = lambda *P: [np.array([(p[i][0], p[i][1], a[i]) for p in P]) for i in range(len(a))]
    tole_ = loft(g(E - .02 * t, E + l[:, None] * t, E + l[:, None] * t - .08 * n, E - .02 * t - .08 * n), "alu_poli_ext")
    ap = np.r_[-197.75, np.linspace(-200, -235, 8), -237.4]; profil = lisse(loft(np.stack([pied_ouverture(ap, e, -d) for e, d in ((-.77, 1.66), (-.77, 1.50), (-.71, 1.44), (-.47, 1.38), (-.43, 1.45), (-.37, 1.44), (-.33, 1.36), (-.12, 1.30), (-.08, 1.37), (-.02, 1.36), (.02, 1.28), (.05, 1.00), (.34, 1.00), (.34, 1.74), (-.60, 1.74))], 1), "noir_satin"), 25)      # levres de caoutchouc noir satine [P] N2PD
    nez = Piece()
    for a_, r in (((-196.05, -200.0, -204.0, -208.0, -212.0, -215.5, -218.70), .34), ((-218.72, -221.7, -227.0, -232.8, -236.4, -240.15), .52)):      # la moquette couvre le haut de la tole ; elle avance derriere le limon arriere [P] N2PD
        a = np.array(a_); E, t, n, l = MV.seuil(a); xb = XPL(a); q = lambda x, h: E + ((E[:, 0] - x) / -t[:, 0])[:, None] * t + h * n; c = lambda x, y: np.stack([np.broadcast_to(x, len(a)), np.broadcast_to(y, len(a))], 1)
        nez = nez + lisse(loft(g(c(xb - .60, Y_PL + .012), c(xb - .60, Y_PL + .045), c(xb - .04, Y_PL + .045), c(xb + .04, Y_PL + .012), .5 * (c(xb + .04, Y_PL + .012) + q(xb + r - .05, .09)) + (.03, .03), q(xb + r - .05, .09), q(xb + r, .05), q(xb + r, .004), q(xb - .02, .004), c(xb - .02, Y_PL + .012)), "garniture_noire"), 50)
        if a[0] > -200: a = np.array([-203.30, -206.0, -210.5, -215.0, -218.60]); xb = XPL(a); nez = nez + loft(g(c(xb - .10, Y_PL + .04), c(xb - .10, Y_PL + .062), c(xb - .02, Y_PL + .062), c(xb + .07, Y_PL + .015), c(xb + .05, Y_PL - .01)), "bronze")      # filet de bronze entre les deux jambes de l'escalier [M] TBM 910
    return tole_, profil, nez


def gaches():
    """trois gaches : un galet de bronze sur son axe entre deux joues noires epaisses, sur une embase noire d'une piece boulonnee sur la tole par quatre ecrous dores [M] faits 25, [P] N2PD, N330KT."""
    R = Piece(); z = Z_JOUE; rot_ = lambda sg: rot("X", 0 if sg > 0 else 180)
    galet = revolution([(-z + .02, 0), (-z + .02, .30), (-z + .13, .33), (-z + .15, R_GALET), (z - .15, R_GALET), (z - .13, .33), (z - .02, .30), (z - .02, 0)], 16, "bronze", fins=["caoutchouc_noir"] * 3 + ["bronze"] + ["caoutchouc_noir"] * 3, seuil=60)
    for a in A_CR:
        M_, h = rep_gache(a); q = bloc(rect(.92, 3.62, .18, 0, 0, 45), 0, .12, .035, "peinture_noire").T(tra(0, -h, 0) @ rot("X", -90)) + galet
        for sg in (1, -1):
            q = q + bloc(adouci([(-.44, 0), (.44, 0), (.40, h - .06), (.30, h + .22), (-.30, h + .22), (-.40, h - .06)], [0, 0, .20, .20, .20, .20], 40), -.095, .095, .032, "peinture_noire", bas=.032).T(tra(0, -h + .02, sg * (z + .095))) + _ecrou(.185, "visserie", .20).T(tra(0, 0, sg * (z + .185)) @ rot_(sg))
            for x in (-.235, .235): q = q + _ecrou(.17, "cadmium_jaune", .21).T(tra(x, -h + .115, sg * 1.44) @ rot("X", -90) @ rot("Z", 12 + 40 * x))
        R = R + q.T(M_)
    return lisse(R, 55)


# ------------------------------------------------------------------ 5. bas de la porte : bande noire, crochets
XPL = (lambda a: np.asarray(F.X_PLANCHER(np.asarray(a, float)), float)) if callable(F.X_PLANCHER) else (lambda a: np.full(np.shape(a), float(F.X_PLANCHER)))      # bord du plancher de cabine
AF_AV, AF_SEP, AF_NICHE, AF_TAB = -197.80, -220.05, 8.6, float(pts(lieu(Y_TAB - .2, "av"), float(E_AV(Y_TAB - .2)), 0)[0, 2]) + .03      # flanc avant du caisson, separation caisson / bosse, haut de la niche, bout avant de la tablette, au ras de la garniture claire [M]
_qn = pts(np.linspace(lieu(-198.0, "ba"), lieu(A_BAS, "ba"), 170), -.20, -.72); _qn = _qn[np.argsort(_qn[:, 2])]      # pied du pan qui prolonge la bande noire jusqu'au rebord clair
# bord exterieur de la bande noire (x, y selon a), a la place relevee sur les deux photos porte ouverte, comme les garnitures qui en partent [M]
_qb = np.stack([[22.70, 22.65, 22.58, 22.42, 22.17, 21.91, 21.53, 21.20, 20.74, 20.42, 19.96, 19.45, 18.95, 18.53, 18.30, 18.32][::-1], [-16.58, -16.61, -16.65, -16.72, -16.81, -16.88, -16.96, -17.02, -17.08, -17.11, -17.14, -17.16, -17.16, -17.14, -17.05, -16.88][::-1], [-198.5, -199.5, -201.0, -204.0, -207.7, -211.0, -215.0, -218.0, -221.7, -224.0, -227.0, -230.0, -232.8, -235.0, -236.5, -238.2][::-1]], 1)


def b0(a):
    """bord exterieur (x, y) de la bande noire du bas, contre le rebord clair ; droit entre les deux crochets extremes, qui ont le meme axe."""
    a = np.atleast_1d(np.asarray(a, float)); r = np.stack([np.interp(a, _qb[:, 2], _qb[:, i]) for i in (0, 1)], 1); u = (a - A_CR[0]) / (A_CR[2] - A_CR[0]); m = (u > 0) & (u < 1); h, k = (np.array([np.interp(q, _qb[:, 2], _qb[:, i]) for i in (0, 1)]) for q in (A_CR[0], A_CR[2])); r[m] = h + u[m][:, None] * (k - h); return r


def le_bas(a, uw):
    """section a la station a donnee en (u, w) : u le long de la bande depuis son bord exterieur, w hors de la bande, vers le seuil."""
    q = b0(a)[0]; return np.array([(*(q + u * T_B + w * N_B), a) for u, w in uw])


_AJ = [-239.0, -236.6, -235.0, -232.8, -231.0, -229.0, -227.0, -225.0, -223.0, -221.7, -220.4]      # jupe du bas, pendue devant la bande noire : x du pli et du bord bas [M] deux photos porte ouverte
_XJ = [15.80, 16.18, 16.45, 16.80, 17.10, 17.45, 17.77, 18.07, 18.33, 18.47, 18.52]
_XB = [18.23, 17.93, 17.71, 17.60, 17.85, 18.17, 18.50, 18.80, 19.20, 19.40, 19.60]
Y_PLI, Y_BAS = -14.45, -16.95                                    # le bord bas rejoint la limite clair / noir de N960DH, porte ouverte [M]


_y_pli = lambda a: min(Y_PLI, float(y_arc(np.interp(a, _AJ, _XJ), a)))


def crochets():
    """les trois crochets, verrouilles : oeil sur l'axe, corps nickele epais qui s'affine, griffe en C autour du galet, pied poli plus large, attache doree a deux vis et ecrous dores en bout d'axe [M] F-HAHF, N960DH, figure 7.2.4."""
    ri, re = .425, .69; an = lambda t, r: (X_G + r * math.cos(math.radians(t)), Y_G + r * math.sin(math.radians(t))); oeil = [(.265 * math.cos(t), .265 * math.sin(t)) for t in np.radians(np.linspace(62, 268, 10))]
    dos = oeil + [(.30, -.25), (.62, -.225), (1.05, -.24), (1.40, -.285)] + [an(t, re) for t in (252, 262, 273, 284, 296)]; dedans_ = [an(t, ri) for t in (296, 283, 270, 257, 244, 231, 218, 205)] + [(1.545, .27), (1.515, .315), (1.40, .315), (1.365, .27), (1.32, .12), (1.20, .035), (1.02, .01), (.62, .01), (.42, .045), (.26, .16)]
    corps = bloc(dos + dedans_, -.54, .54, .045, "nickel", bas=.045); corps.v[:, 2] *= np.interp(corps.v[:, 0], [0, .5, 1.35, 1.6], [1.05, 1.05, .90, .94])      # plus large a l'oeil qu'a la griffe
    c = [an(t, re) for t in np.linspace(292, 345, 6)] + [an(351, re - .05), an(353, (ri + re) / 2), an(351, ri + .05)] + [an(t, ri) for t in np.linspace(345, 292, 6)]; pied = bloc(c, -.68, .68, .05, "inox_poli", bas=.05)
    lev = bloc(adouci([(1.345, .10), (1.55, .12), (1.55, .345), (1.375, .345)], [0, 0, .06, .07], 45), -.60, .60, .035, "inox_poli", bas=.035)
    att = bloc(adouci([(.30, .0), (1.02, -.02), (1.02, .085), (.40, .115)], [0, 0, .04, .05], 45), -.36, .36, .025, "cadmium_jaune", bas=.025); q = corps + pied + lev + att
    for z in (-.18, .18): q = q + _vis(.10, "cadmium_jaune", 10).T(tra(.72, .084, z) @ rot("X", -90))
    for sg in (1, -1): q = q + _ecrou(.185, "cadmium_jaune", .225, 1.30, 14).T(tra(0, 0, .775 * sg) @ rot("X", 0 if sg > 0 else 180))
    return lisse(somme([q.T(rep_crochet(a)[0]) for a in A_CR]), 55)


def supports_crochets():
    """deux oreilles noires epaisses par crochet, moulees sur la bande, et leur axe."""
    R = Piece()
    for a in A_CR:
        p = piv_crochet(a); w = float((p[:2] - b0(a)[0]) @ N_B); M_ = repere(p, _v, _dans_axe(T_B)); R = R + tige(-.78, .78, .10, 14, "acier_nu", .02).T(M_)
        for sg in (1, -1): R = R + bloc(adouci([(-.27, -w - .12), (.62, -w - .12), (.50, -w + .10), (.26, .10), (.10, .235), (-.12, .235), (-.25, .10)], [0, 0, .06, .14, .14, .14, .10], 30), -.062, .062, .022, "peinture_noire", bas=.022).T(M_ @ tra(0, 0, sg * .665))
    return lisse(R, 55)


# ------------------------------------------------------------------ 6. garnitures de la porte
_TA = [-238.0, -236.0, -234.0, -230.0, -226.0, -224.5, -223.4, -223.0, -221.0, -219.3, -218.6, -216.0, -212.0, -208.0, -204.5, -203.2, -201.8, -200.5, -199.3, -197.7]
_TX_ = [20.12, 20.20, 20.27, 20.43, 20.53, 20.53, 20.47, 20.25, 19.45, 18.80, 18.75, 18.81, 18.95, 19.07, 19.11, 19.15, 19.22, 19.30, 19.38, 19.48]
def x_tab(a):
    """bord vu de la tablette : presque droit au droit de l'escalier, puis un S, etroite au droit de la bosse [M] deux photos porte ouverte, photo de la cabine."""
    return np.interp(a, _TA, _TX_)


def x_crete(y):
    """arete entre la niche et la bosse, a la station AF_SEP [M]."""
    return np.interp(y, *_CRETE)


def x_face(y, a):
    """face vue du caisson : bandeau sous la tablette, montant avant en arete, joue arriere au niveau de la bosse [M] N960DH et F-HAHF."""
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); t = x_tab(a) + .08; h = rampe(y, Y_TAB - 1.4, Y_TAB - .5); av, ar = rampe(a, -206, -203), rampe(-a, 215.5, 218.0)
    m = np.interp(y, *_MONTANT) - .19 * np.clip(AF_AV - a, 0, 2.1); h = h * (1 - av); return t * h + (1 - h) * (t * (1 - av - ar) + m * av + x_crete(y) * ar)


def _pchip(x, X, Y_):
    """interpolation cubique monotone (Fritsch et Carlson) des colonnes de Y_ aux abscisses x."""
    X, Y_ = np.asarray(X, float), np.asarray(Y_, float); h = np.diff(X)[:, None]; d = np.diff(Y_, axis=0) / h; w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]; m = np.zeros_like(Y_); ok = d[:-1] * d[1:] > 0; m[1:-1] = np.where(ok, (w1 + w2) / np.where(ok, w1 / np.where(ok, d[:-1], 1) + w2 / np.where(ok, d[1:], 1), 1), 0); m[0], m[-1] = d[0], d[-1]
    x = np.asarray(x, float); i = np.clip(np.searchsorted(X, x) - 1, 0, len(X) - 2); t = ((x - X[i]) / h[i, 0])[:, None]; H = h[i]; return Y_[i] * (2 * t ** 3 - 3 * t ** 2 + 1) + m[i] * H * (t ** 3 - 2 * t ** 2 + t) + Y_[i + 1] * (3 * t ** 2 - 2 * t ** 3) + m[i + 1] * H * (t ** 3 - t ** 2)


def _courbe(X, V):
    """courbe douce par des points (x, valeur), en table serree : pas de pli dans les reflets."""
    x = np.linspace(X[0], X[-1], 240); return x, _pchip(x, X, np.array(V, float)[:, None])[:, 0]


_MONTANT = _courbe([-14.4, -13.0, -12.0, -10.6, -8.6, -5.0, -0.8, 3.4, 8.24], [19.22, 19.22, 19.22, 19.58, 19.90, 19.95, 19.95, 19.83, 19.68])                                                 # arete du montant avant du caisson, x selon y [M]
_PIED = _courbe([18.8, 19.2, 19.6, 20.1, 20.55, 20.95, 21.65, 22.7, 23.7, 24.6], [-13.4, -13.8, -14.05, -14.2, -14.2, -13.8, -13.0, -12.1, -11.64, -11.4])      # pied de ce montant, y selon x
_CRETE = _courbe([-14.5, -13.3, -11.9, -9.6, -8.6, -6.5, -3.0, 1.3, 6.0, 8.3], [18.64, 18.80, 19.20, 19.90, 20.10, 20.20, 20.05, 19.85, 19.50, 19.35])


# face vue de la partie arriere, x en fonction de (a, y) : ourlet en arete le long de la niche, flanc bas qui sort jusqu'au rebord (y 2), mur en retrait sous la tablette, nervure en saillie le long du bord arriere [M] pli, crete et silhouettes des deux photos porte ouverte, rebord et pied de la photo de la cabine
_BY = [-14.5, -13.0, -11.0, -9.5, -8.0, -6.0, -4.0, -2.0, .3, 2.0, 2.9, 3.9, 5.0, 6.0, 8.4]
_BT = {-220.05: [18.64, 18.87, 19.46, 19.91, 20.13, 20.18, 20.10, 20.01, 19.90, 19.81, 19.75, 19.68, 19.60, 19.50, 19.35],
       -220.9: [18.60, 18.78, 19.25, 19.72, 20.02, 20.25, 20.35, 20.42, 20.47, 20.45, 20.46, 20.44, 20.34, 20.20, 19.85],
       -222.0: [18.47, 18.65, 19.00, 19.45, 19.90, 20.40, 20.75, 21.00, 21.20, 21.25, 21.30, 21.30, 21.20, 21.05, 20.45],
       -223.5: [18.25, 18.50, 18.95, 19.40, 19.90, 20.50, 20.93, 21.23, 21.48, 21.55, 21.75, 21.92, 21.90, 21.78, 21.00],
       -226.0: [17.90, 18.20, 18.72, 19.25, 19.78, 20.40, 20.90, 21.25, 21.50, 21.57, 21.83, 22.02, 22.03, 21.92, 21.20],
       -229.0: [17.45, 17.85, 18.50, 19.00, 19.50, 20.10, 20.65, 21.05, 21.35, 21.45, 21.71, 21.92, 21.94, 21.82, 21.15],
       -232.0: [16.95, 17.40, 18.10, 18.55, 18.95, 19.45, 19.95, 20.45, 20.90, 21.12, 21.36, 21.58, 21.62, 21.57, 21.00],
       -234.6: [16.52, 17.05, 17.80, 18.22, 18.58, 19.02, 19.45, 19.80, 20.20, 20.50, 20.70, 20.88, 21.00, 21.08, 20.75],
       -236.3: [16.25, 16.85, 17.68, 18.10, 18.45, 18.90, 19.38, 19.52, 19.66, 19.76, 19.86, 19.93, 20.02, 20.10, 20.20],
       -238.8: [15.90, 16.70, 17.62, 18.06, 18.42, 18.88, 19.36, 19.50, 19.62, 19.70, 19.76, 19.83, 19.92, 20.00, 20.10]}
_gy, _ga = np.linspace(-15.4, 9.2, 247), np.linspace(-239.6, -219.4, 203); _BX = _pchip(_ga, sorted(_BT), _pchip(_gy, _BY, np.array([_BT[v] for v in sorted(_BT)]).T).T).T


_BXB = np.pad(_BX, 1, mode="edge")
def _cubique(t):
    """poids de Catmull-Rom : la surface lue dans la grille a des normales continues, sinon les reflets de la bosse sont haches."""
    return ((-.5 * t + 1) * t - .5) * t, (1.5 * t - 2.5) * t * t + 1, ((-1.5 * t + 2) * t + .5) * t, (.5 * t - .5) * t * t


def x_bosse(y, a):
    """face vue de la partie arriere ; elle laisse passer le bord du plancher, puis le surplombe."""
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); p = np.clip((y - _gy[0]) / (_gy[1] - _gy[0]), 0, len(_gy) - 1.001); q = np.clip((a - _ga[0]) / (_ga[1] - _ga[0]), 0, len(_ga) - 1.001); i, j = p.astype(int), q.astype(int); u, v = p - i, q - j
    x = sum(p_ * q_ * _BXB[i + k, j + l] for k, p_ in enumerate(_cubique(u)) for l, q_ in enumerate(_cubique(v))); m = XPL(a) + .14 - (y + 13.40 + np.sqrt((y + 13.40) ** 2 + .015)) * .5; return np.where(y > Y_PLI - .02, .5 * (x + m + np.sqrt((x - m) ** 2 + .06)), x)


def _smax(*v, r=.2):
    """intersection de champs avec arrondi r des aretes."""
    d = v[0]
    for g in v[1:]: d = np.minimum(-r, np.maximum(d, g)) + np.hypot(np.maximum(r + d, 0), np.maximum(r + g, 0)) if r > 0 else np.maximum(d, g)
    return d


_CYL = []                                                       # cavites des garnitures basses, voir _logements
_b0a = np.linspace(-238, -197, 206); _b0t = b0(_b0a)
def w_bande(x, y, a):
    """hauteur au-dessus du plan de la bande noire du bas (w > 0 vers le seuil)."""
    return (x - np.interp(a, _b0a, _b0t[:, 0])) * N_B[0] + (y - np.interp(a, _b0a, _b0t[:, 1])) * N_B[1]


def _smaxv(d, g, r):
    """intersection arrondie de deux champs, rayon r donne point par point."""
    return np.minimum(-r, np.maximum(d, g)) + np.hypot(np.maximum(r + d, 0), np.maximum(r + g, 0))


def u_bande(x, y, a):
    """abscisse le long de la bande noire du bas, depuis son bord contre le rebord."""
    return (x - np.interp(a, _b0a, _b0t[:, 0])) * T_B[0] + (y - np.interp(a, _b0a, _b0t[:, 1])) * T_B[1]
_ey, _ea = np.linspace(-20.0, -6.0, 113), np.linspace(-243.0, -191.0, 417)


def _table_bord():
    """au pied (y, a) sur la peau : ecart e au bord de la porte (negatif dedans) et abscisse du point le plus proche du bord."""
    g, h = np.meshgrid(_ey, _ea, indexing="ij"); q = K.flanc(np.stack([h.ravel(), g.ravel()], 1), 1); E_, S_ = [], []
    for z in np.array_split(q, 60): v = z[:, None] - _cf[None]; d = np.linalg.norm(v, axis=2); j = np.argmin(d, 1); i = np.arange(len(z)); E_.append(np.sign((v[i, j] * _wf[j]).sum(1)) * d[i, j]); S_.append(_sf[j])
    return np.concatenate(E_).reshape(g.shape), np.concatenate(S_).reshape(g.shape)
_ET, _ST = _table_bord(); _MT, _MU = (np.interp(_ST, L, np.r_[v, v[:1]]) for v in (D_MUR, E_MUR)); _DXA = np.gradient(_TX, _ta, axis=1); _NXA = 1 / np.sqrt(1 + _dx ** 2 + _DXA ** 2)


def _bil(y, a, T_):
    """lecture lineaire des tables du bord bas."""
    p = np.clip((y - _ey[0]) / (_ey[1] - _ey[0]), 0, len(_ey) - 1.001); q = np.clip((a - _ea[0]) / (_ea[1] - _ea[0]), 0, len(_ea) - 1.001); i, j = p.astype(int), q.astype(int); u, v = p - i, q - j; return (T_[i, j] * (1 - u) + T_[i + 1, j] * u) * (1 - v) + (T_[i, j + 1] * (1 - u) + T_[i + 1, j + 1] * u) * v


def _pied(x, y, a):
    """pied sur la peau (y, a) et hauteur d d'un point proche du flanc."""
    yf, af = y, a
    for _ in range(3): k = x_peau(yf, af, _NXA); d = (x - x_peau(yf, af)) / k; yf, af = y + d * k * x_peau(yf, af, _dx), a + d * k * x_peau(yf, af, _DXA)
    return yf, af, d
A_FOND = [-239.0, -232.8, -227.0, -221.7, -217.0, -212.0, -207.7, -198.0], [.72, .72, .97, 1.06, 1.04, .91, .72, .72]      # profondeur du pied de la bande des crochets, sous la peau [M]
A_FIN = -238.1                                                  # bout arriere de la bande, contre le mur du chant arriere


def _bout_bande(u):
    """station du bout arriere de la bande noire et du pan qui la couvre : au ras du mur du chant arriere, a peine de biais [M] F-HAHF, N960DH."""
    return .16 * rampe(u, .45, 3.2) - 238.04


def champ_poutre(P):
    """structure noire du bas de la porte, d'une piece et sans jour : plage qui part du rebord, bande des crochets, coin avant arrondi, fond arriere, trois logements de crochets [M] F-HAHF, N960DH."""
    x, y, a = P.T; yf, af, d = _pied(x, y, a); e, m = _bil(yf, af, _ET), _bil(yf, af, _MT); w, u = w_bande(x, y, a), u_bande(x, y, a); k = np.clip((-e - .5) / 1.9, 0, 1)
    plage = .02 - m + np.maximum(np.interp(a, *A_FOND) - .72, 0) * k; mu = _bil(yf, af, _MU); pan = np.maximum.reduce([-plage - d, d + .12, e - np.minimum(mu, -.42) + .04, y + 9.9, np.where(a > -200.2, -9.0, u - 1.4)])
    corps = _smaxv(w, a - AF_AV, np.interp(u, [0, 2.9], [1.55, .14])); corps = _smax(corps, np.where(a < -230, e + .985, -9.0), r=.22); corps = _smax(corps, np.where(a < -230, (_bout_bande(u) - a) * .93, -9.0), r=.10); t = rampe(a, -199.52, -199.32); ub = np.interp(a, [-200.7, -198.2], [2.93, 3.33]); corps = np.maximum(corps, (u - ub) * (1 - t) + (y - np.interp(x, *_PIED) - .15) * t); corps = np.maximum(corps, d + .30); corps = np.maximum(corps, np.where((a > -206.6) & (a < -199.7), u - ub + .03 + .34 * rampe(-w, .12, .42), -9.0))      # au droit du renfoncement, le haut passe sous le fond moule
    creux = np.min([np.abs(a - v) for v in A_CR], 0) - .625; creux = np.maximum(_smax(creux, np.abs(u - 1.22) - 1.08, r=.16), -w - .21); corps = _smax(corps, -creux, r=.05); corps = np.maximum(corps, np.minimum(-.16 - w, _bout_pan(y, u) + .43 - a)); q = B._u2(corps, pan, .20); oe = np.min([np.maximum(np.hypot(x - c[0], y - c[1]) - .335, np.abs(a - c[2]) - .64) for c in (piv_crochet(v) for v in A_CR)], 0); return _smax(q, -oe, r=.03)      # l'oeil de chaque crochet tourne libre ; au bout arriere, la garniture coiffe la structure


def _soude(o, seuil=24.0):
    """normales des pieces moulees : les coins voisins d'un meme sommet dont les normales different de moins de `seuil` degres partagent leur moyenne, ponderee par l'aire des faces : un grand plan garde sa normale jusqu'a son bord et c'est l'arrondi qui tourne, sans eventail de triangles clairs ; les aretes vives restent nettes et le jeu ne recoit plus deux sommets la ou un seul suffit."""
    me = o.data; n = len(me.loops); v = np.empty(n, np.int64); me.loops.foreach_get("vertex_index", v); N = np.empty(3 * n, np.float32); me.corner_normals.foreach_get("vector", N); N = N.reshape(-1, 3).astype(float); c = math.cos(math.radians(seuil)); ordre = np.argsort(v, kind="stable"); b = np.r_[0, np.nonzero(np.diff(v[ordre]))[0] + 1, n]
    X_ = np.empty(3 * len(me.vertices)); me.vertices.foreach_get("co", X_); X_ = X_.reshape(-1, 3)[v].reshape(-1, 3, 3); p = np.repeat(np.linalg.norm(np.cross(X_[:, 1] - X_[:, 0], X_[:, 2] - X_[:, 0]), axis=1), 3) + 1e-12
    for i, j in zip(b[:-1], b[1:]):
        k = ordre[i:j]; libre = np.ones(len(k), bool)
        while libre.any():
            q = np.nonzero(libre)[0]; G_ = N[k[q]]; s = G_ @ G_.T > c; g = q[s[np.argmax((s * p[k[q]]).sum(1))]]; m = (N[k[g]] * p[k[g]][:, None]).sum(0); N[k[g]] = m / max(np.linalg.norm(m), 1e-12); libre[g] = False
    me.normals_split_custom_set(N.tolist()); me.update(); return o


def poutre():
    return moule(champ_poutre, (17.0, -19.6, -238.6), (25.2, -9.6, -196.2), "PC_POUTRE", 2500, soude=37.0, fin="interieur_noir", pas=.07, vif=.12)
Z_JOUE = .74                                                     # demi-ecart des joues des gaches ; axe de 37 mm entre elles [M] faits 25, N330KT


def champ_caisson(P):
    """garniture avant d'une seule piece : montant, bandeau, parois et fond du renfoncement avec ses bossages, grand conge du bas."""
    x, y, a = P.T; xs, nx = x_peau(y, a), n_x(y, a); d = (x - xs) * nx; xf = x_fond(y, a); s1 = S1Y(a); w = w_bande(x, y, a) + .03
    pied = np.where(a > -205.0, np.minimum(np.interp(x, *_PIED) - y, np.maximum(w, a + 199.45)), w); corps = _smax(x_face(y, a) - x, pied, r=.5); corps = _smax(corps, np.minimum(d + 1.30, (x - xf - .14) * .95), AF_SEP - a, a - AF_AV, y - (Y_TAB - EP_TAB - .01), r=.09)
    q = _smax((x - xf) * .96, np.minimum(s1 + .05 - y, -w), r=1.9); q = _smax(q, a - NICHE[0] - .28 * rampe(-y, 12.0, 12.8), NICHE[1] - a, y - AF_NICHE, r=.32); return np.maximum(_smaxv(corps, -q, .06 + .10 * rampe(y, -14.0, -11.0) + .12 * rampe(a, -201.6, -200.8)), -_CYL[2](P))      # le vide du renfoncement descend sous la bande noire : la joue du montant file d'un seul plan jusqu'a son pied arrondi
CREUX_N, AF_NICHE = .38, 8.42                                    # le fond moule est en retrait du gabarit de l'escalier, que ses bossages rejoignent ; haut du renfoncement, au-dessus de l'escalier releve (8,2)


def _boite(y, a, y0, y1, a0, a1, r):
    """distance signee a un rectangle arrondi du plan (y, a)."""
    p, q = np.abs(y - (y0 + y1) / 2) - (y1 - y0) / 2 + r, np.abs(a - (a0 + a1) / 2) - (a1 - a0) / 2 + r; return np.minimum(np.maximum(p, q), 0) + np.hypot(np.maximum(p, 0), np.maximum(q, 0)) - r


def relief(y, a):
    """bossages moules du fond du renfoncement, hauteur vers la cabine : coin bas avant, capot du crochet 1 a bords en pente, deux marches du coin bas arriere, marche du coin haut arriere [M] figure 7.2.4, F-HAHF."""
    b = lambda s, h, l: h * rampe(-s, 0, l)
    return np.max([b(_boite(y, a, -30, -9.1, -202.45, -190, .95), .35, .36), b(_boite(y, a, -30, -7.6, -210.2, -205.3, 1.0), .35, .36), b(_boite(y, a, -12.9, -11.35, -230, -216.7, .62), .35, .36), b(_boite(y, a, -30, -12.0, -217.5, -213.5, .62), .35, .36), b(_boite(y, a, 3.6, 30, -230, -215.7, .62), .35, .36)], 0)


_yf = np.linspace(-22, 14, 361); _xf = np.convolve(np.pad(X_ESC(_yf, -210.0), 40, "edge"), (lambda g: g / g.sum())(np.exp(-.5 * (np.arange(-40, 41) * .1 / 1.5) ** 2)), "valid"); _XF = _courbe(_yf, _xf + max(0, float((X_ESC(_yf, -210.0) - _xf).max())))      # gabarit de l'escalier sans ses plis, jamais en deca de lui
def x_fond(y, a):
    """fond du renfoncement ou se range l'escalier : nappe douce, dont les bossages rejoignent le gabarit."""
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); return np.interp(y, *_XF) + X_ESC(0.0, np.clip(a, -219.6, -200.4)) - X_ESC(0.0, -210.0) + .02 + CREUX_N - relief(y, a)
S1Y = lambda a: np.interp(a, _b0a, _b0t[:, 1]) + L_BANDE * T_B[1]          # hauteur du bout de la bande noire, ou commence le renfoncement


def _ligne_rebord(a):
    """crete du rebord de l'accoudoir : le bourrelet que la main saisit [M] ligne claire de la photo de la cabine."""
    a = np.asarray(a, float); y = np.interp(a, [-236.2, -235.2, -233.0, -230.0], [2.75, 2.45, 2.12, 2.0]); return np.stack([x_bosse(y, a) + np.interp(a, [-236.2, -235.4, -234.4, -223.4, -222.4, -221.6], [.30, .20, .14, .14, .20, .30]), y + .06, a], 1)
_RB_ = _ligne_rebord(np.linspace(-236.2, -221.6, 60))


def _bourrelet():
    a = np.linspace(-236.2, -221.6, 25); return B.boudin(_ligne_rebord(a), .08 + .37 * np.sin(np.pi * np.clip((a + 236.2) / 14.6, 0, 1)) ** .55)


C_POCHE = (-228.95, 5.75, 1.75, 3.85)                            # poche d'accoudoir : milieu, demi-longueur, hauteur du plus large, fleche de l'arche


def _arche(y, a, b=0.0):
    """distance signee au contour en demi-lune de la poche ; b : retrait."""
    a0, l, y0, h = C_POCHE; l = l - 1.5 * rampe(-y, -1.95, -1.0); u, v = (a - a0) / (l - b), np.maximum(y - y0, 0) / (h - b); k = np.hypot(u, v); return (k - 1) * np.maximum(k, .2) / np.maximum(np.hypot(u / (l - b), v / (h - b)), .02)


def fond_poche(y, a):
    """fond de la poche, un peu avant la limite des garnitures."""
    return np.minimum(22.98, x_peau(y, a) - 1.42 / n_x(y, a))


def champ_poche(P):
    """vraie poche : demi-lune creusee dans le mur, qui descend derriere le bourrelet ; la main passe entre lui et le coussin [M] rebord de la photo de la cabine et creux de N960DH, profondeur [E]."""
    x, y, a = P.T; r0, y0 = (np.interp(a, _RB_[:, 2], _RB_[:, i]) for i in (0, 1)); return _smax(_arche(y, a), x - fond_poche(y, a), -.55 - y, np.minimum(r0 + .27 + .50 * rampe(np.abs(a - C_POCHE[0]), 3.4, 4.6) - x, y0 - y), r=.22)
_JX, _JYP, _JB = (lambda a: np.interp(a, _AJ, _XJ)), np.array([_y_pli(v) for v in _b0a]), (lambda a: np.interp(a, _AJ, _XB))      # jupe : pli et bord bas en fonction de a
G_ENCOCHE = (.92, 1.02)                                          # demi-largeur des encoches des crochets 2 et 3 [M] figure 7.2.4 (46 et 52 mm)
_BOUR = []


_ACO = C_POCHE[0] + (C_POCHE[1] - .16) * np.sin(np.radians(np.linspace(-90, 90, 17)))      # stations du coussin, serrees aux deux bouts


def _coupe_coussin(a):
    """section du coussin de l'accoudoir a la station a : treize points, du bas de l'assise au haut du dossier puis par derriere ; un filet d'ombre le separe du bord de la poche."""
    a0, l, y0, h = C_POCHE; t = min(abs(a - a0) / (l - .14), .999); c = math.sqrt(1 - t * t); y1 = y0 - .30 + (h - .14 + .30) * c; yb = -.20; g = .60 * c ** .55 + .02; f = lambda v: yb + (y1 - yb) * v; u = lambda v, k: (float(fond_poche(f(v), a)) + .03 - g * k, f(v), a)
    return [u(0, .10), u(.03, .62), u(.12, .92), u(.28, 1.0), u(.46, .98), u(.64, .90), u(.80, .74), u(.91, .52), u(.975, .28), u(1.0, .06), u(1.0, -.05), u(.5, -.05), u(0, -.05)]


def _uv_vrais(P, S_, milieu):
    """depliage d'un solide entre sections de tailles differentes : la longueur mesuree sur chaque section, comptee depuis le point `milieu` ; sans cela le grain s'etire du bout etroit vers le milieu."""
    S_ = np.asarray(S_, float); n, m = S_.shape[:2]; H = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(np.concatenate([S_, S_[:, :1]], 1), axis=1), axis=2), axis=1)], 1); H = H - H[:, milieu:milieu + 1]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S_[:, milieu], axis=0), axis=1))]
    for k, f in enumerate(P.f):
        i = [divmod(int(v), m) for v in f]
        if len({a for a, _ in i}) != 2: continue
        q = {b for _, b in i}; P.uv[k] = [(s[a], H[a, m if (b == 0 and m - 1 in q) else b]) for a, b in i]
    return P


def coussin_accoudoir():
    """coussin clair et bombe au fond de la poche d'accoudoir, en demi-lune, derriere le bourrelet que la main saisit, sous le bouton de deverrouillage [E] demande du joueur (richesse de 930_8), poche et bourrelet [M]."""
    S_ = np.array([_coupe_coussin(float(v)) for v in _ACO]); return lisse(_uv_vrais(loft(S_, "garniture_claire"), S_, 4), 60)


def couture_coussin():
    """couture sombre qui suit la demi-lune, dans la meme facette que le bord du dossier."""
    S_ = np.array([_coupe_coussin(float(v)) for v in _ACO[3:-3]]); P = .25 * S_[:, 5] + .75 * S_[:, 6]; t = np.gradient(P, axis=0); n = np.cross(t, S_[:, 6] - S_[:, 5]); n *= np.sign(-n[:, :1]); return RB.ruban(P, n / np.linalg.norm(n, axis=1, keepdims=True), "couture_sombre", leve=.010)


def lisere_niche():
    """filet clair au pied du renfoncement, contre la bande noire, et la petite patte claire de son bout avant [M] F-HAHF."""
    a = np.array([-198.20, -198.9, -199.6, -200.6, -203.0, -206.5, -210.0, -213.5, -217.0, -219.38]); uh = np.interp(a, [-200.6, -198.2], [2.95, 3.34]); sec = [(-.075, -.02), (-.075, .055), (-.045, .085), (.03, .085), (.065, .05), (.065, -.02)]
    p = loft([le_bas(v, [(h + u, .035 + w) for u, w in sec]) for v, h in zip(a, uh)], "alu_brut"); M_ = np.eye(4); q = b0(-198.35)[0] + 3.30 * T_B + .06 * N_B; M_ = repere((*q, -198.35), (*N_B, 0.0), (0, 0, 1.0)); return lisse(p + bloc(rect(.42, .34, .06, 0, 0, 45), -.02, .075, .02, "plaque_alu").T(M_), 40)


def details_niche():
    """bouchon du fond, sangle de tirage en S avec sa boucle, sa fente et sa plaquette a deux vis claires [M] F-HAHF, N960DH, figure 7.2.4."""
    p = revolution([(-.03, 0), (-.03, .92), (.045, .92), (.075, .885), (.08, .80), (.055, .70), (.012, .655), (.012, .50), (.050, .465), (.060, .43), (.045, .40), (.030, 0)], 32, "noir_satin", fins=["garniture_noire"] * 6 + ["noir_satin"] * 5).T(rep_niche(-7.0, -211.5))

    f, _ = _ligne_sangle()
    for i, sg in ((0, 1), (-1, -1)):      # attache vissee a chaque bout : platine anodisee a deux vis, barrette qui pince la sangle
        M_ = rep_niche(*f[i])
        p = p + bloc(rect(1.78, .92, .20, 0, 0, 30), -.03, .055, .022, "anodise_gris").T(M_ @ tra(0, .30 * sg, 0)) + bloc(rect(1.34, .24, .10, 0, 0, 30), .05, .20, .03, "anodise_gris", bas=.02).T(M_ @ tra(0, 0, 0))
        for v in (-.66, .66): p = p + _vis(.125, "visserie", 12).T(M_ @ tra(v, .46 * sg, .054))
    p = p + bloc(rect(1.62, .50, .14, 0, 0, 30), -.02, .055, .02, "noir_satin").T(rep_niche(-10.78, -217.95))
    for v in (-.53, .53): p = p + _vis(.135, "visserie", 12).T(rep_niche(-10.78, -217.95 + v, .054))
    return lisse(p, 40)


Q_SANGLE = [(2.9, -214.2), (1.4, -213.95), (-.6, -213.85), (-2.6, -214.0), (-4.6, -214.2), (-6.4, -214.25), (-7.9, -214.1)]


def _ligne_sangle(pas=.55):
    """axe de la sangle de tirage sur le fond du renfoncement, (y, a), et sa hauteur au-dessus du fond : elle est cousue a plat aux deux bouts et baille en boucle au milieu, la ou la main la prend."""
    f = np.array(G.souple([(y, a, 0) for y, a in Q_SANGLE], pas))[:, :2]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))]; s /= s[-1]; return f, .05 + 1.05 * rampe(s, .20, .42) * (1 - rampe(s, .62, .84))


def sangle_niche():
    """sangle de tirage plate, tissee, de 23 mm de large et 2 mm d'epaisseur, avec sa boucle [M] place et forme en S : F-HAHF, N960DH, figure 7.2.4 ; largeur et attaches [E]."""
    f, h = _ligne_sangle(); M_ = np.array([rep_niche(y, a) for y, a in f]); P = M_[:, :3, 3] + h[:, None] * M_[:, :3, 2]; l, e = 1.10, .040
    p = RB.ruban(P, M_[:, :3, 2], "sangle_sombre", section=[(-l / 2, -e), (-l / 2 - .012, 0), (-l / 2, e), (0, e + .012), (l / 2, e), (l / 2 + .012, 0), (l / 2, -e)]) + RB.ruban(P, -M_[:, :3, 2], "sangle_sombre", section=[(-l / 2, e), (l / 2, e)]); b = RB.B["sangle_sombre"]; k = b["haut_mm"] / 25.4 / (l + .20); m = (b["v0"] + b["v1"]) / 2; p.uv = [[(u * k, m + (v - m) * k) for u, v in q] for q in p.uv]; return p


def rep_niche(y, a, d=0.0):
    """repere sur le fond du renfoncement, Z vers la cabine, X vers le nez."""
    q = lambda y, a: float(x_fond(y, a)); x = q(y, a); n = np.array([-1, (q(y + .5, a) - q(y - .5, a)), (q(y, a + .5) - q(y, a - .5))]); n /= np.linalg.norm(n); return repere(np.array([x, y, a]) + d * n, n, (0, 0, 1.0))


def sur_bosse(y, a):
    """point de la face vue de la bosse et normale vers la peau."""
    f = lambda y, a: float(x_bosse(y, a)); n = np.array([1.0, -(f(y + .3, a) - f(y - .3, a)) / .6, -(f(y, a + .3) - f(y, a - .3)) / .6]); return np.array([f(y, a), y, a]), n / np.linalg.norm(n)


_ya = np.linspace(-15, 12, 28); _aar = np.array([pts(lieu(v, "ar"), -1.44, 0)[0, 2] for v in _ya]) - RECUL(_ya)
def _a_ar(y): return np.interp(y, _ya, _aar)                    # bord arriere de la garniture basse [M] a un pixel pres sur les deux photos, l'axe de la charniere etant ramene sur la peau


def _bout_arriere():
    """flanc arriere de la garniture basse, hauteur par hauteur : mur du chant (a), pied du flanc (a, x), bord de la face vue (a, x), profondeur de la marche. Porte fermee, la levre noire du montant fixe se couche sur la marche, a .15 d'elle et a .25 du flanc ; dans le coin bas la levre s'efface et le flanc part droit du mur."""
    y = np.r_[-17.4, np.linspace(-14.4, 8.8, 59)]; R = []
    for v in y:
        s = lieu(max(v, -16.0), "ar"); a0 = float(pts(s, float(_sur(E_DOS, s)), 0)[0, 2]) + .06; a1 = float(_a_ar(max(v, -13.5))); a1 = max(a1, a0 + .22); w = max(v, -14.4); m = float(rampe(-w, 9.4, 13.8))
        al = float(pts(s, float(e_levre(w)), -2.60)[0, 2]) + .25; ak = min(max(a0 + .02, al * (1 - m) + (a0 + .02) * m), a1 - .05); d = 2.46      # recouvre le haut du mur du chant (2,42)
        R.append((a0 - .14, ak, float(x_peau(w, ak)) - d / float(n_x(w, ak)), a1, float(x_bosse(w, a1)), d + .30 * m))
    return (y, *np.array(R).T)
_FA = _bout_arriere()


def flanc_arriere(x, y, a, d):
    """champ du flanc arriere : du mur du chant une marche plate, puis un flanc a peine bombe qui monte jusqu'au bord de la face [M] F-HAHF, TBM 910 (la garniture part du chant, sans vide) ; largeur de la marche : levre du montant fixe [M] N330KT."""
    am, ak, xk, af, xf, dm = (np.interp(y, _FA[0], v) for v in _FA[1:]); t = (xk - x) / (xk - xf); c = np.clip(t, 0, 1); h = np.where(t < 0, t / 1.32, (1.32 - np.sqrt(1.7424 - 1.28 * c)) / .64 + np.maximum(t - 1, 0) / 1.5); g = (af - ak) / (xk - xf); return _smax(B._u2((ak + (af - ak) * h - a) / np.sqrt(1 + g * g), -dm - d, .12), am - a, r=.10)


def _logements():
    """cavites des garnitures basses : passage du pene arriere rentre ; puits du cinquieme voyant interieur (ouverture couverte par sa bague, plus large au fond) ; passage du pene avant."""
    p, d, _ = (np.array(v, float) for v in MV.PENES["PC_PENE_AR"]); q, n = (np.array(v, float) for v in VOY_INT[4]); f = B.cylindre(q - .3 * n, q + .5 * n, .45, .02), B.cylindre(q + .30 * n, q + .62 * n, .74, .02); r, u, _ = (np.array(v, float) for v in MV.PENES["PC_PENE_AV"]); return B.cylindre(p + .5 * d, p - 1.6 * d, .67, .02), lambda P: np.minimum(f[0](P), f[1](P)), B.cylindre(r + .5 * u, r - 1.75 * u, .60, .02)


def _bout_pan(y, u):
    """bord arriere du pan plat : droit contre le mur du chant jusqu'au pli, puis une courbe douce qui rejoint le flanc de la bosse, sans pointe [M] F-HAHF, N960DH."""
    k = rampe(y, -14.4, -11.3); return (_bout_bande(u) - .05) * (1 - k) + (_a_ar(y) + .12) * k


def champ_bosse(P):
    """garniture arriere d'une seule piece : bosse, accoudoir et son bourrelet, jupe du bas pleine jusqu'a la bande noire, pli arrondi, deux encoches nettes, flanc arriere qui rejoint le chant."""
    x, y, a = P.T; xs, nx = x_peau(y, a), n_x(y, a); d = (x - xs) * nx; w, u = w_bande(x, y, a), u_bande(x, y, a); yy = np.maximum(y, -14.4); face = (x_bosse(yy, a) - x - .26 * (yy - y)) * .94
    px, py, bx = _JX(a), np.interp(a, _b0a, _JYP), _JB(a); tx, ty = bx - px, Y_BAS - py; l = np.hypot(tx, ty); jupe = ((x - px) * ty - (y - py) * tx) / l; ub = np.where(a > -232.8, u_bande(bx, np.full(len(a), Y_BAS), a), np.interp(a, [-236.6, -235.0, -232.8], [.66, .75, .875]))
    q = _smax(face, jupe, r=.42); q = _smax(q, ub - u, r=.13); q = _smaxv(q, flanc_arriere(x, y, a, d), .34 + .60 * rampe(-y, 8.5, 13.0)); pan = np.maximum(_smax(_smax(face, jupe, r=.30), u - 3.30, ub - u, (_bout_pan(y, u) - a) * .80, r=.20), a + 233.4); q = np.where(a < -232.6, B._u2(q, pan, .28), q)      # derriere le dernier crochet, un pan plat de 12 cm sur 7 file jusqu'au mur du chant [M] F-HAHF, N960DH
    q = _smax(q, -champ_poche(P), r=.17); q = B._u2(q, _BOUR[0](P), .12); q = _smax(q, d + 1.30, a - (AF_SEP - .04), y - (Y_TAB - EP_TAB - .01), r=.08); q = np.maximum(q, np.minimum(np.minimum(-.25 - w, 2.9 - u), a - _bout_pan(y, u) - .37))
    for v, g in zip(A_CR[1:], G_ENCOCHE): q = _smax(q, -np.maximum(_smax(np.abs(a - v) - g, u - 2.76, r=.24), -.4 - w), r=.045)
    return np.maximum(np.maximum(q, -_CYL[0](P)), -_CYL[1](P))


def plaque_flanc():
    """flanc avant : plaque vissee, echancree en haut contre le chant, a languette ronde ; dessous, conge noir arrondi entre le chant avant et la bande du bas [M] N960DH et F-HAHF, qui se recoupent a la station du flanc."""
    h = Y_TAB - EP_TAB - .10; cg = [(float(v), float(np.interp(v, *_PIED)) + .01) for v in np.linspace(23.80, 20.95, 11)]
    pan = adouci([(22.72, h), (23.0, 5.95), (23.15, 3.9), (23.25, 1.7), (23.28, -.8), (23.32, -1.62), (24.30, -2.02), (24.28, -4.3), (24.16, -7.2), (24.0, -9.1)] + cg + [(21.02, -13.45), (21.28, -10.84), (21.49, -7.72), (21.64, -4.55), (21.70, -1.02), (21.16, -.92), (20.98, -.26), (21.16, .40), (21.64, .50), (21.63, 1.95), (21.58, 4.16), (21.41, 6.41), (21.16, h)], [.03, 0, 0, 0, 0, .30, .22, 0, 0, 0, .12] + [0] * 9 + [.05, 0, 0, 0, 0, .10, .34, .3, .34, .10, 0, 0, 0, .03])
    R = bloc(pan, 0, .06, .02, "noir_satin")
    for x, y in ((22.42, 7.5), (23.12, -11.1)): R = R + tete(.11, "visserie", 8).T(tra(x, y, .055))
    return R.T(tra(0, 0, AF_AV - .005))


def moule(f, lo, hi, nom, triangles, soude=24.0, **k):
    """B.coule, repris avec une grille un peu decalee si la surface passe pile par un noeud (triangle nul retire, arete ouverte)."""
    for i in range(8):
        o = B.coule(f, tuple(v - .0137 * i for v in lo), hi, nom, triangles=triangles, bavard=False, **k); v = np.empty(len(o.data.loops), np.int64); o.data.loops.foreach_get("vertex_index", v); v = v.reshape(-1, 3); e = np.sort(np.concatenate([v[:, [0, 1]], v[:, [1, 2]], v[:, [2, 0]]]), 1)
        if (np.unique(e[:, 0] * len(o.data.vertices) + e[:, 1], return_counts=True)[1] == 2).all(): break
        if i < 7: jette(o)
    return _soude(o, soude) if soude else o


def garniture_basse():
    _CYL[:] = _logements(); _BOUR[:] = [_bourrelet()]
    q = moule(champ_caisson, (18.0, -15.2, -221.0), (25.4, Y_TAB - .3, -197.6), "PC_GARNI_BAS", 4250, soude=40.0, fin=FIN_BAS, pas=.06, vif=.25, zones=[(lambda P: np.maximum(u_bande(*P.T) - 2.86, np.abs(P[:, 2] - A_CR[0]) - 1.0), "interieur_noir")])      # derriere le crochet 1, sous le filet clair, le moulage est noir comme la bande
    r = moule(champ_bosse, (15.6, -17.6, -239.0), (24.8, Y_TAB - .3, -219.4), "PC_GARNI_BOSSE", 4900, soude=40.0, fin=FIN_BAS, pas=.06, vif=.25); return q, r


def retour():
    """retour noir entre le chant avant et le flanc du caisson."""
    y = np.concatenate([[-11.95], np.linspace(-10.5, 7.5, 9), [9.6, 11.2, 12.7]]); sc = np.linspace(lieu(-9, "av"), lieu(-199.2, "ba"), 40); q = pts(sc, _sur(E_DOS, sc) + .14, -1.12)[::-1]; n = len(y); R = []      # dans l'angle du bas, le retour suit le bord interieur du chant
    a0 = np.array([np.interp(v, q[:, 1], q[:, 2]) if v < -9 else pts(lieu(v, "av"), -1.2, 0)[0, 2] for v in y])
    for i in range(n):
        a1 = min(AF_AV - .25, a0[i] - .35); xs = lambda a: float(x_peau(min(y[i], 13), a)); nx = float(n_x(min(y[i], 13), a0[i])); dd = min(max((xs(a0[i]) - 24.08) * nx, 1.24), 1.95); R.append(np.array([(xs(a0[i]) - 1.10 / nx, y[i], a0[i]), (xs(a0[i]) - dd / nx, y[i], a0[i]), (xs(a1) - dd / nx, y[i], a1), (xs(a1) - 1.10 / nx, y[i], a1)]))
    o = objet(loft(R, "interieur_noir") + plaque_flanc(), "PC_RETOUR"); p, d, _ = MV.PENES["PC_PENE_AV"]; ou = objet(tige(-2.2, .6, .595, 24, "peinture_noire", .02).T(repere(p, d, (0, 1.0, 0))), "outil"); o = booleen(o, [ou]); jette(ou); return o


def tablette():
    """tablette plaquee, dans la matiere de celles de la cabine : large au droit de l'escalier, avec un S a chaque bout, etroite au droit de la bosse, bout arriere arrondi, qui meurt dans la garniture claire ; filet metallique clair sur son arete. Deux solides fermes : (tablette, filet) [M] F-HAHF, N960TL."""
    ar = float(pts(lieu(Y_TAB, "ar"), -1.22, 0)[0, 2]); rb = .55; fb = ar + rb * (1 - np.sin(np.radians([0, 25, 45, 62, 78, 90])))
    a = np.concatenate([[AF_TAB, -199.6, -201.6, -204.0], np.linspace(-207.5, -217.5, 4), [-218.6, -219.1, -219.6, -220.3, -221.0, -221.8, -222.6, -223.2, -223.8, -224.6], np.linspace(-227.5, -235.8, 3), fb]); x = x_tab(a); x = np.where((a < -199.5) & (a > -224.5), (x_tab(a - .3) + x + x_tab(a + .3)) / 3, x); x = x + rb * (1 - np.sqrt(np.clip(1 - (np.clip(ar + rb - a, 0, rb) / rb) ** 2, 0, 1))); w = x_peau(Y_TAB, a) - 2.5 / n_x(Y_TAB, a); y, e = Y_TAB, EP_TAB
    p = loft([np.array([(w[i], y, v), (x[i] + .20, y, v), (x[i] + .06, y - .03, v), (x[i] + .02, y - .13, v), (x[i], y - e + .10, v), (x[i] + .05, y - e + .02, v), (x[i] + .12, y - e, v), (w[i], y - e, v)]) for i, v in enumerate(a)], FIN_TAB)
    f = loft([np.array([(x[i] + .20, y - .03, v), (x[i] + .19, y + .022, v), (x[i] + .08, y + .018, v), (x[i] - .015, y - .055, v), (x[i] - .015, y - .125, v), (x[i] + .04, y - .145, v)]) for i, v in enumerate(a)], "inox_poli"); return lisse(p, 42), lisse(f, 42)


def coussin(contour, trous, d_in, r, maille=(1.9, 3.9), fin="garniture_claire", petits=(), galbe=None):
    """panneau de garniture a bords roules : face vue a d_in, bords releves vers la peau sur un arrondi r ; galbe(points, bords) : hauteur ajoutee vers la cabine."""
    Cc = T.serre(T.propre(T.direct(contour)), 1.5, 3.0); H = [T.serre(T.propre(T.direct(q)), 1.5, 3.0) for q in trous] + [T.propre(T.direct(q)) for q in petits]; rh = [r] * len(trous) + [.045] * len(petits); u = np.radians([0, 30, 60, 90]); tz = [(v * (1 - np.cos(u)), d_in + v * (1 - np.sin(u))) for v in [r] + rh]; an = [(Cc, -1)] + [(h, 1) for h in H]
    Ci, Hi = T.decale(Cc, -r), [T.decale(h, v) for h, v in zip(H, rh)]; Pm, Tr, bo, _ = T.triangule(Ci, Hi, maille); Pb, Tb, bb, _ = T.triangule(Cc, H, (4.4, 9.0)); V = [K.point(Pm, d_in - (galbe(Pm, [Ci] + Hi) if galbe else 0)), K.point(Pb, d_in + r + .03)]; n = len(Pm); m = n + len(Pb); Fa = [tuple(f[::-1]) for f in Tr] + [tuple(int(v) + n for v in f) for f in Tb]; U = [[tuple(Pm[i]) for i in f[::-1]] for f in Tr] + [[(Pb[i][0] + 700, Pb[i][1]) for i in f] for f in Tb]
    for q, (c, sg) in enumerate(an):
        t, z = tz[q]; c = c if q == 0 else c[::-1]; k = len(c); ring = []; dq = T._dehors(c)                                      # parcours direct du domaine, matiere a gauche
        for ti, zi in zip(t[:-1], z[:-1]): V.append(K.point(c - ti * dq, zi)); ring.append(np.arange(k) + m); m += k
        ring = [np.array(bb[q])] + [None] * 0 + ring + [np.array(bo[q])]; ring[0] = ring[0] + n; s = T.longueur(c); hz = [0, .03, .03 + r * .52, .03 + r * 1.05, .03 + r * 1.57]
        for h in range(len(ring) - 1):
            A_, B_ = ring[h], ring[h + 1]
            for i in range(k):
                j = (i + 1) % k; b = math.floor(s[i] / 90) * 300; Fa.append((A_[i], B_[i], B_[j], A_[j])); U.append([(1500 + 60 * q + b + s[i], hz[h]), (1500 + 60 * q + b + s[i], hz[h + 1]), (1500 + 60 * q + b + s[i + 1], hz[h + 1]), (1500 + 60 * q + b + s[i + 1], hz[h])])
    return lisse(Piece().ajoute(np.concatenate(V), [tuple(int(v) for v in f) for f in Fa], U, fin), 60)


def retour_clair():
    """retour de la garniture claire sur le chant arriere, de la tablette a l'angle haut ; le chant noir se voit entre lui et le rebord clair [M] TBM 910."""
    s1 = next(v for v in np.linspace(lieu(28.0, "ar"), lieu(28.0, "ar") + 12, 121) if _sur(E_GARNI, v) > -1.02); c, w, s = _trajet(lieu(Y_TAB - EP_TAB - .04, "ar"), s1); e = _sur(E_GARNI, s) - .02
    return moul(section((e, -1.42), (e, -2.37), (e - .09, -2.37), (e - .09, -1.42), n=len(s)), "garniture_claire", c, w, False)


def garniture_haute():
    """garniture claire d'une seule piece autour du hublot : bords roules, pli doux au-dessus du levier, renflement."""
    c = C + E_GARNI[:, None] * W; q = K.point(c); y1 = Y_TAB - EP_TAB - .04; m = q[:, 1] > y1 + .25
    # le contour garde est d'un seul tenant : de l'arriere (y croissant) par le haut jusqu'a l'avant (y decroissant), en passant par l'origine
    k0 = int(np.nonzero(m & ~np.roll(m, 1))[0][0]); n = int(m.sum()); c = c[[(k0 + v) % len(C) for v in range(n)]]; k = np.nonzero((c[:, 1] > ARC_AV[0, 1] - .25) & (c[:, 0] > ARC_AV[-1, 0] - .25))[0]; c = np.concatenate([c[:k[0]], ARC_AV, c[k[-1] + 1:]]); k = np.nonzero((c[:, 1] < ARC_AR[0, 1] + .25) & (c[:, 0] > ARC_AR[-1, 0] - .25))[0]; c = np.concatenate([c[:k[0]], ARC_AR[::-1], c[k[-1] + 1:]]); av, ar = (float(pts(lieu(y1, k), float(e(y1)), 0)[0, 2]) for k, e in (("av", E_AV), ("ar", E_AR)))
    bas = K.flanc(np.array([(v, y1) for v in np.linspace(av, ar, 15)]), 1); return retour_clair() + coussin(np.concatenate([c, bas]), [], -F.GARNI, .30, maille=(1.05, 2.1), petits=[T.decale(_tour_cadre(.70)[0], -.045)] + [rond2(np.array(p) + F.GARNI * np.array(n_), R_VI + .055, 16) for p, n_ in VOY_INT[:4]], galbe=galbe_haut)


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
_vi = lambda y, a: (lambda M_: (tuple(M_[:3, 3]), tuple(-M_[:3, 2])))(sur_peau(y, a, -F.GARNI) @ np.diag([1.0, 1, -1, 1]))
VOY_INT = [_vi(y, a) for y, a in ((10.10, -201.6), (10.08, -205.0), (10.02, -226.1), (9.98, -236.9))] + [sur_bosse(6.65, -236.5)]; R_VI = .435      # point de la garniture, normale vers la peau ; le cinquieme est sur la bosse [M]


def cuvette():
    """cuvette polie de la poignee exterieure, avec le moyeu du levier au fond."""
    p = coupelle(CUVETTE, [(-.42, -.60), (-.33, -.575), (-.265, -.50), (-.205, -.05), (-.17, .026), (-.13, .042), (-.04, .036), (0, .008), (0, -.05), (-.21, -.62), (-.42, -.72)], "alu_poli_ext"); M_ = rep_levier(MV.LEV_EXT); q = tige(-.64, -.56, .52, 20, "inox", .02) + tige(-.60, -.25, .165, 12, "acier_nu", .02)
    for t in (30, 150, 270): q = q + tete(.075, "visserie", 8).T(tra(.33 * math.cos(math.radians(t)), .33 * math.sin(math.radians(t)), -.563))
    return p + q.T(M_)


def serrure():
    q = revolution([(-.62, 0), (-.62, .36), (-.15, .36), (-.10, .31), (-.10, .25), (-.125, .235), (-.125, 0)], 20, "chrome") + bloc(rect(.075, .30, .03), -.15, -.112, .006, "noir_satin"); return q.T(sur_peau(3.88, -208.30))


def levier_ext():
    """levier plat a face polie, creux dessous comme une tole pliee : disque du pivot a l'avant, aminci pour basculer dans la cuvette, bout carre arrondi vers l'arriere ; chape et axe sous le pivot [M] photo du TBM 910 levier leve."""
    R, h, lb = .97, .76, 10.30; t = math.degrees(math.asin(h / R)); bout = adouci([(1.2, -h), (lb, -h), (lb, h), (1.2, h)], [0, .20, .20, 0])[1:-1]; C_ = bout + [(R * math.cos(math.radians(v)), R * math.sin(math.radians(v))) for v in np.linspace(t, 360 - t, 21)]
    p = bloc(C_, -.12, -.005, .07, "alu_poli_ext") + bloc([(.42, -h)] + bout + [(.42, h), (.42, h - .10), (lb - .21, h - .10), (lb - .12, h - .19), (lb - .12, -h + .19), (lb - .21, -h + .10), (.42, -h + .10)], -.36, -.105, .012, "alu_poli_ext", bas=.03)
    for y in (-.24, .24): p = p + bloc(adouci([(-.26, .02), (-.20, -.24), (.20, -.24), (.30, .02)], [0, .10, .10, 0]), -.05, .05, .012, "alu_poli_ext", bas=.012).T(tra(0, y, -.115) @ rot("X", 90))
    return (p + tige(-.36, .36, .075, 10, "visserie", .02).T(tra(0, 0, -.22) @ rot("X", 90))).T(rep_levier(MV.LEV_EXT))


PAS_B, L_B, L_FIXE, L_ROUGE = .25, .125, .165, .105             # hachures des voyants : pas ; demi-pas ; bandes blanches fixes, plus larges que les bandes rouges qu'elles cachent porte verrouillee


def voyant(M_, r, zt, zr, ri=None, rg=None, zg=None):
    """un voyant : tube noir et grille de trois bandes blanches (fixes), glace, plaque a bandes vertes et rouges qui glisse d'un demi-pas. M_ : Z vers l'observateur, Y vers le haut ; zt : dessus du tube, zr : plaque ; rg, zg : rayon et faces de la glace."""
    ri = ri or r + .03; tu = anneau(zr + .075, zt, ri, ri + .08); g = extrusion(cercle(0, 0, rg or ri - .012, 14), *(zg or (zt - .10, zt - .06)), fin="verre_feu"); M45 = rot("Z", 45); f = Piece(); rb = ri + .03
    for c in (-PAS_B, 0, PAS_B): q = [(rb * math.cos(t), rb * math.sin(t)) for t in np.linspace(math.asin(-.98 if c < 0 else (c - L_FIXE / 2) / rb), math.asin(.98 if c > 0 else (c + L_FIXE / 2) / rb), 4)]; f = f + extrusion(q + [(-u, v) for u, v in q[::-1]], zr + .048, zr + .090, fin="peinture_blanche")      # chaque bande va jusqu'au tube : disque plein jusqu'au bord du trou [M] N330KT, F-HAHF
    # plaque mobile : fermee, les bandes vertes sont dans les jours ; elle monte de .177 po, soit un demi-pas en travers des bandes
    y = np.sort(np.r_[[v + s * L_ROUGE / 2 for v in (-2 * PAS_B, -PAS_B, 0, PAS_B) for s in (-1, 1)], .44]); m0 = -L_B / 2; b = ri + .08; lo = [math.sqrt(max(b * b - max(abs(v - m0) - .07, 0) ** 2, .02)) for v in y]; V, Fa, U, Mt = [], [], [], []
    for v, l in zip(y, lo): V += [(m0, v, zr), (m0 + l, v, zr + .03), (m0 - l, v, zr + .03)]          # section en triangle : seul le dessus se voit
    for i in range(len(y) - 1):
        vert = i % 2 == 1
        for q in range(3): k = (q + 1) % 3; Fa.append((3 * i + q, 3 * i + 3 + q, 3 * i + 3 + k, 3 * i + k)); U.append([(q, y[i] + .1 * i), (q, y[i + 1] + .1 * i), (q + .5, y[i + 1] + .1 * i), (q + .5, y[i] + .1 * i)]); Mt.append("vert_vif" if vert else "rouge_vif")      # un ilot par bande : le rouge ne deborde pas sur le vert
    n = 3 * len(y); Fa += [(0, 1, 2), (n - 1, n - 2, n - 3)]; U += [[(0, 0), (1, 0), (1, .1)]] * 2; Mt += ["vert_vif"] * 2; m = Piece().ajoute(V, Fa, U, Mt); return (tu + f.T(M45)).T(M_), g.T(M_), m.T(M_ @ M45)


def voyants():
    """les cinq voyants du dehors et les cinq du dedans : (fixes dehors, fixes dedans, glaces, plaques mobiles)."""
    A_, B_, V_, M__ = Piece(), Piece(), Piece(), Piece()
    for y, a in VOY_EXT: f, g, m = voyant(sur_peau(y, a, 0, (0, 0, -1.0)), R_VE, -.062, -.155, rg=R_VE - .012, zg=(-.030, -.008)); A_, V_, M__ = A_ + f, V_ + g, M__ + m
    for i, (p, n) in enumerate(VOY_INT):
        M_ = repere(p, -np.array(n), (0, 0, 1.0)); f, g, m = voyant(M_, R_VI, -.08, -.385, R_VI - .005); B_ = B_ + f + revolution([(-.10, R_VI), (-.10, R_VI + .085), (.012, R_VI + .085), (.032, R_VI + .055), (.012, R_VI)], 18, "garniture_grise" if i < 4 else "noir_satin", ferme=True, seuil=60).T(M_); V_, M__ = V_ + g, M__ + m
    return lisse(A_, 45), lisse(B_, 45), V_, M__


def poignee_int():
    """poignee interieure : (embase fixe, levier). Racine ronde sur l'axe, d'ou la barre se releve en S puis file vers l'avant en s'amincissant ; cadre poli bombe, insert fonce en retrait ; derriere la racine un disque noir, sous la barre une butee ronde [M] N960TL, N964BL, [O] photo de la cabine."""
    M_ = rep_levier(MV.LEV_INT, True); lb, r1 = 11.2, .35; yc = lambda x: .80 * rampe(x, -.15, 3.9); hw = lambda x: np.interp(x, [0, 1.2, 2.6, 4.2, 7.0, lb], [.80, .775, .69, .595, .525, .455]); xs = np.array([.15, .7, 1.25, 1.8, 2.35, 2.9, 3.5, 4.3, 5.8, 8.2, lb - r1]); th = np.arctan2(yc(xs + .05) - yc(xs - .05), .10); nb = np.stack([np.sin(th), -np.cos(th)], 1); p0 = np.stack([xs, yc(xs)], 1)
    bas_, haut_ = p0 + hw(xs)[:, None] * nb, p0 - hw(xs)[:, None] * nb; u = lambda t: np.stack([np.cos(np.radians(t)), np.sin(np.radians(t))], 1); g = u(np.linspace(98, 262, 10)); y1 = float(hw(lb)) - r1; t0, t1 = u(np.array([-67.5, -45, -22.5, 0])), u(np.array([0, 22.5, 45, 67.5]))
    P = np.concatenate([.80 * g, bas_, np.array([lb - r1, .80 - y1]) + r1 * t0, np.array([lb - r1, .80 + y1]) + r1 * t1, haut_[::-1]]); N_ = np.concatenate([g, nb, t0, t1, -nb[::-1]]); n = len(P)
    prof = [(.13, .36), (.03, .40), (0, .47), (0, .655), (.030, .745), (.095, .805), (.165, .822), (.215, .812), (.236, .778)]; V = np.concatenate([np.c_[P - e * N_, np.full(n, z)] for e, z in prof]); s = np.r_[0, np.cumsum(np.linalg.norm(np.roll(P, -1, 0) - P, axis=1))]; h = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(prof), axis=0).T))]; Fa, U, Mt = [], [], []
    for q in range(len(prof) - 1):
        for i in range(n): j = (i + 1) % n; Fa.append((q * n + i, q * n + j, (q + 1) * n + j, (q + 1) * n + i)); U.append([(s[i], h[q]), (s[i + 1], h[q]), (s[i + 1], h[q + 1]), (s[i], h[q + 1])]); Mt.append("inox_poli")
    m = (len(prof) - 1) * n; Fa += [tuple(range(n - 1, -1, -1)), tuple(range(m, m + n))]; U += [[(6000 + x, y) for x, y in P[::-1]], [(7000 + x, y) for x, y in P]]; Mt += ["inox_poli", "noir_satin"]
    em = revolution([(-.03, 0), (-.03, 1.04), (.030, 1.04), (.052, 1.01), (.052, 0)], 28, "noir_satin", seuil=50) + revolution([(.04, 0), (.04, .60), (.30, .57), (.37, .55), (.37, 0)], 20, "inox_poli", seuil=50) + revolution([(-.03, 0), (-.03, .27), (.10, .27), (.16, .235), (.195, .13), (.205, 0)], 16, "garniture_grise", seuil=60).T(tra(4.9, -.34, 0))
    return lisse(em, 40).T(M_), lisse(Piece().ajoute(V, Fa, U, Mt), 38).T(M_)


def deverrouillage():
    M_ = repere(MV.DEVERROU["p"], -np.array(MV.DEVERROU["n"]), (0, 0, 1.0)); return revolution([(-.12, 0), (-.12, .98), (.34, .98), (.40, .92), (.40, .82), (.36, .775), (.10, .775), (.10, 0)], 26, "noir_satin").T(M_), revolution([(.30, 0), (.30, .735), (.46, .745), (.52, .69), (.545, .42), (.545, 0)], 22, "garniture_grise").T(M_)


def pene(n):
    """pene a tete bombee, sorti (porte verrouillee) ; a l'avant il s'arrete contre la platine de la main courante [E] 11 mm, d'apres la bague de 17 mm du TBM 910."""
    p, d, _ = MV.PENES[n]; l = .82 if n.endswith("AV") else .95; return revolution([(-.50, 0), (-.50, R_PENE), (l - .24, R_PENE), (l - .13, .87 * R_PENE), (l - .05, .56 * R_PENE), (l, 0)], 16, "inox_poli", seuil=60).T(repere(p, d, (0, 1.0, 0)))


def chant_perce():
    """chant noir avec les deux trous des penes."""
    o = objet(chant(), "PC_CHANT"); ou = [objet(tige(-1.6, .6, R_BAGUE + .02, 20, "peinture_noire", .02).T(repere(p, d, (0, 1.0, 0))), "outil") for p, d, _ in MV.PENES.values()]; o = booleen(o, ou); jette(*ou); return o


def _vers(s, e, d, q):
    """repere au bord (s, e, d) et coordonnees locales du point H q."""
    M_ = bord(s, e, d)[0]; return M_, (np.linalg.inv(M_) @ np.append(q, 1))[:3]


S_GA, S_GR, S_BAR, S_VR = lieu(10.5, "av"), lieu(7.55, "ar"), lieu(3.4, "ar"), lieu(26.7, "ar")       # goujons des cables (avant, arriere), barillet et attache du verin arriere, le long du bord


import finitions as _FI
FIN_POULIE = "poulie_brune" if any(isinstance(v, dict) and "poulie_brune" in v for v in vars(_FI).values()) else "bois_vernis"      # brun-rouge des poulies en toile bakelisee vernie, sRGB (120, 66, 56) a (140, 62, 45) sur N330KT ; bois_vernis est la finition existante la plus proche
FIN_PLAT = "gris_boitier"                                        # platines : satin plus clair que le chant, comme sous le soleil des photos


def goujon(q):
    """goujon d'un cable : disque brun-rouge de 22 mm, rondelle argentee de 17 mm et sa vis, patte argentee repliee du cote de la peau, cosse du cable, plaque noire a deux vis dorees ; q : bout du cable dans le repere du goujon [M] TBM 910, N960DH."""
    r = .475; a = np.array(q[:2], float); l = np.linalg.norm(a); a /= l; b = math.degrees(math.atan2(a[1], a[0])); br, ni, vi = FIN_POULIE, "nickel", "visserie"
    p = bloc(rect(1.66, .92, .17, 0, .06, 45), -.02, .055, .028, FIN_PLAT) + revolution([(.03, 0), (.03, r - .02), (.06, r), (.150, r), (.190, r - .025), (.190, r - .050), (.175, r - .060), (.175, .290), (.292, .290), (.318, .270), (.318, .205), (.345, .20), (.392, .135), (.365, .07), (.360, 0)], 20, br, fins=[br] * 3 + [ni] * 3 + [br] + [ni] * 3 + [vi] * 4, seuil=50)
    p = p + bloc(adouci([(-.215, -.05), (.215, -.05), (.215, r + .085), (-.215, r + .085)], [0, 0, .05, .05], 90), .175, .215, .010, ni) + bloc(rect(.43, .05, .0, 0, r + .062), -.02, .21, .008, ni)
    p = p + bloc(G.enveloppe([(0, 0, .17), (l, 0, .085)], 6), q[2] - .035, q[2] + .035, .012, ni).T(rot("Z", b))
    for x in (-.65, .65): p = p + _vis(.105, "cadmium_jaune").T(tra(x, -.20, .054))
    return p


def ferrures_porte():
    """ce que porte le chant de la porte : bagues des penes et leurs plaques noires en losange, goujons des cables, barillet et sa gaine, platines des verins, vis."""
    R = Piece()
    for n, (p, d, _) in MV.PENES.items():
        M_ = repere(p, d, (0, 1.0, 0)); g = .45 if n.endswith("AV") else .50; Mp = bord(lieu(p[1], n[-2:].lower()), -1.0, 0)[0]; o = (np.linalg.inv(Mp) @ np.append(p, 1))[:3]; Mp = Mp @ tra(o[0], o[1], 0)
        R = R + revolution([(-.40, R_BAGUE), (.105, R_BAGUE), (.135, R_BAGUE - .022), (.135, R_PENE + .052), (.10, R_PENE + .03), (-.40, R_PENE + .03)], 20, "cadmium_jaune", ferme=True, seuil=60).T(M_) + bloc(G.enveloppe([(0, 0, g), (.76, 0, .19), (-.76, 0, .19)], 9), -.02, .055, .026, FIN_PLAT, trous=[cercle(0, 0, R_BAGUE - .012, 20)]).T(Mp)
        for x in (-.74, .74): R = R + _vis(.105, "cadmium_jaune").T(Mp @ tra(x, 0, .054))
    for s, n, d in ((S_GA, "AV", -1.72), (S_GR, "AR", -1.70)): M_, q = _vers(s, -1.0, d, MV.CABLES["CABLE_CAB_" + n][1]); R = R + goujon(q).T(M_)
    # sous le goujon arriere : petite vis a rondelle rouge et son long doigt noir, vis argentee
    M_ = bord(S_GR - .98, -1.0, -1.16)[0]; R = R + (tige(-.02, .055, .165, 14, FIN_POULIE, .015) + _vis(.095).T(tra(0, 0, .054))).T(M_) + bloc(G.enveloppe([(0, 0, .13), (-2.05, -.06, .085)], 7), -.02, .035, .012, "noir_satin").T(M_) + _vis(.105, "nickel", 10).T(bord(S_GR - 1.72, -1.0, -1.98)[0])
    # barillet argente a bout conique, incline de 45 degres, sur sa semelle ; sa gaine noire plonge dans le mur du chant par un passe-fil : la levre du montant fixe passe juste au-dessus, porte fermee
    M_ = bord(S_BAR, -1.0, -1.62)[0] @ rot("Z", 135); R = R + (bloc(rect(.90, .40, .10, -.05, 0, 45), -.02, .10, .025, FIN_PLAT) + (revolution([(-.52, 0), (-.52, .17), (-.485, .205), (-.33, .205), (-.31, .185), (-.25, .185), (-.23, .205), (.17, .205), (.42, .10), (.44, .068), (.62, .050), (.64, 0)], 14, "nickel", seuil=50) + tige(.60, .86, .022, 5, "acier_nu", .004)).T(tra(0, 0, .27) @ rot("Y", 90))).T(M_)
    g = (M_ @ np.array([[-.46, 0, .27, 1], [-.68, 0, .26, 1], [-.88, .01, .14, 1], [-1.00, .02, -.06, 1], [-1.05, .03, -.32, 1]]).T).T[:, :3]; R = R + balaye(G.souple(g, .30), .082, 8, "gaine_noire") + revolution([(-.02, .06), (-.02, .165), (.025, .165), (.05, .135), (.05, .06)], 12, "gaine_noire", ferme=True, seuil=60).T(M_ @ tra(-.975, .02, 0))
    # platine noire du verin avant : trois vis, et la rotule au quatrieme coin, du cote de la peau et de la charniere [M]
    M_, q = _vers(6.7, -1.0, -1.70, MV.VERINS["VERIN_CAB_AV"][1]); z = q[2]; v = [(np.linalg.inv(M_) @ bord(a, -1.0, b)[0][:, 3])[:2] for a, b in ((8.85, -1.28), (8.95, -2.10), (6.75, -2.10))]; axe = lambda z: revolution([(.05, 0), (.05, .20), (.10, .20), (.13, .12), (z - .05, .11), (z, 0)], 10, "acier_nu", seuil=50)
    R = R + (bloc(G.enveloppe([(x, y, .20) for x, y in v] + [(q[0], q[1], .26)], 6), -.02, .08, .030, FIN_PLAT) + axe(z).T(tra(q[0], q[1], 0)) + somme([_vis(.125, "cadmium_jaune", 10).T(tra(x, y, .079)) for x, y in v])).T(M_)
    # platine du verin arriere, au fond du renfoncement du chant
    M_, q = _vers(S_VR, float(_sur(E_MUR, S_VR)), -1.75, MV.VERINS["VERIN_CAB_AR"][1]); R = R + (bloc(adouci([(q[0] - .78, q[1] - .44), (q[0] + .78, q[1] - .44), (q[0] + .50, q[1] + .44), (q[0] - .50, q[1] + .44)], .14, 45), -.02, .09, .030, FIN_PLAT) + axe(q[2]).T(tra(q[0], q[1], .01)) + somme([_vis(.10, "cadmium_jaune").T(tra(q[0] + x, q[1] - .24, .089)) for x in (-.54, .54)])).T(M_)
    # vis en relief du mur du chant avant, puis de la plaque noire du flanc [M]
    for y in (19.0, 22.95, 26.35): R = R + _vis(.12, "visserie", 10).T(bord(lieu(y + .75, "av"), -1.0, -1.70)[0])
    for y, d in ((-5.7, -1.35), (-12.0, -1.10), (-12.9, -1.10)): R = R + _vis(.10).T(bord(lieu(y, "av"), E_MUR_AV, d)[0])
    for y, d in ((1.55, 2.45), (-1.8, 2.50)): R = R + _vis(.095).T(_flanc(y, d))
    return lisse(R, 55)


def _flanc(y, d):
    """repere sur la plaque noire du flanc avant : Z vers le nez."""
    return repere((float(x_peau(y, AF_AV)) - d / float(n_x(y, AF_AV)), y, AF_AV + .048), (0, 0, 1.0), (0, 1.0, 0))


_OBJ = {}                                                        # pieces deja faites, pour poser les decalcomanies dessus


def vis_chant():
    """vis plates du chant, en decalcomanie, une tous les 10 cm : murs avant et arriere, haut, bande noire du bas ; deux de plus pres du joint au coin avant bas [M] F-HAHF, N960DH."""
    P = np.array([p for p, _, _ in MV.PENES.values()] + [bord(q, -1.0, -1.7)[0][:3, 3] for q in (S_GA, S_GR, S_GR - .9, S_BAR, S_GR - 2.0)]); q = []
    for s, d in ((np.arange(lieu(-13.0, "ar"), lieu(-203.0, "ha"), 3.9), -1.34), (np.array([lieu(v, "av") for v in (-11.6, -8.2, -4.6, 5.2, 8.0, 12.6, 16.3)]), -1.30)):
        for v in s:
            for h in (0, .5, -.5, 1.0, -1.0):      # jamais sur un pli du mur ni contre une ferrure
                m = bord(v + h, float(_sur(E_MUR, v + h)), d)[0]
                if np.linalg.norm(m[:3, 3] - P, axis=1).min() > .95 and np.ptp(_sur(E_MUR, v + h + np.linspace(-.45, .45, 7))) < .012: q.append((m[:3, 3], m[:3, 2])); break
    a = np.array([v for v in np.arange(-200.1, -237.0, -3.9) if min(abs(v - k) for k in A_CR) > 1.2]); L_ = [(*(b0(v)[0] + .27 * T_B + .03 * N_B), v) for v in a]
    if "poutre" in _OBJ:
        X_, N_ = RB.sur_maillage(_OBJ["poutre"], np.array(L_ + [tuple(v) for v in pts(np.array([40.0, 41.1]), -.62, -.80)]), dehors=(-.5, -.86, .1)); q += list(zip(X_, N_))
    return RB.pastille(q, "vis_inox", leve=.004)


def _vis(d=.11, fin="visserie", n=8):
    """petite tete de vis bombee, creusee au centre, fermee dessous."""
    return revolution([(-.012, 0), (-.012, d), (.028, .96 * d), (.055, .56 * d), (.043, 0)], n, fin, seuil=70)


def _ecrou(r, f, l, rd=1.24, n=10):
    """ecrou a six pans chanfreine sur sa rondelle, bout de vis bombe ; trois coques fermees."""
    h = .74 * r; return revolution([(-.012, 0), (-.012, r * rd), (.032, r * rd), (.032, 0)], n, f, seuil=60) + bloc(cercle(0, 0, r, 6), .028, .030 + h, .032, f) + revolution([(h, 0), (h, .50 * r), (l, .47 * r), (l + .024, 0)], 6, "acier_nu", seuil=60)


def _dist_ligne(P, Q):
    """distance de points (n, 2) a une ligne brisee fermee."""
    d = np.full(len(P), 1e9)
    for a, b in zip(Q, np.roll(Q, -1, 0)): u = b - a; t = np.clip(((P - a) @ u) / max(u @ u, 1e-9), 0, 1); d = np.minimum(d, np.linalg.norm(P - a - t[:, None] * u, axis=1))
    return d


def galbe_haut(P, bords):
    """doux renflement de la garniture claire : elle avance vers la cabine au-dessus d'un pli couche au ras du levier, et revient a plat au bord, au hublot et autour des voyants [M] N960TL, figure 7.2.4."""
    _BORDS[:] = [np.array(q) for q in bords]; y = K.point(P)[:, 1]; h = .17 * rampe(y, 11.55, 12.75) + .15 * rampe(y, 12.4, 17.5)
    for q in bords[1:]:
        if np.ptp(q[:, 1]) > 3: h = h + .34 * rampe(-_dist_ligne(P, q), -3.2, -.1) * rampe(y, 11.9, 14.6)      # la garniture avance autour du hublot : la baie a de la profondeur
        else: h = h * rampe(_dist_ligne(P, q), .10, .5)
    e = K.de_points(sur_peau(O_PT[0] + 1.20, O_PT[1] + 1.135)[None, :3, 3])[0]; return h * rampe(_dist_ligne(P, bords[0]), .10, 2.7) * rampe(np.linalg.norm(P - e, axis=1), 1.75, 3.0)      # a plat sous le placard PULL & TURN


_BORDS = []


def _regulier(C_, n):
    """contour ferme lisse (moyenne glissante d'un pouce) a n points, serres la ou il tourne : des anneaux emboites sans facettes ni ondulation."""
    D = T.serre(C_, .12, .12); L_ = T.longueur(D); m = 1600; s = np.linspace(0, L_[-1], m, endpoint=False); D = np.stack([np.interp(s, L_, np.r_[D[:, i], D[:1, i]]) for i in (0, 1)], 1); h = L_[-1] / m; q = int(.5 / h)
    for _ in range(2): D = sum(np.roll(D, i, 0) for i in range(-q, q + 1)) / (2 * q + 1)
    t = np.roll(D, -q, 0) - np.roll(D, q, 0); an = np.unwrap(np.arctan2(t[:, 1], t[:, 0])); g = np.abs(np.diff(np.r_[an, an[0] + 2 * pi * np.sign(an[-1] - an[0])])); u = np.r_[0, np.cumsum(np.hypot(g / math.radians(8.5), h / 6.0))]; i = np.interp(np.linspace(0, u[-1], n, endpoint=False), u, np.arange(m + 1)); j = i.astype(int) % m; f = (i - i.astype(int))[:, None]; return D[j] * (1 - f) + D[(j + 1) % m] * f


def _tour_cadre(e=0.0):
    """contour de l'encadrement interieur du hublot (module vitrage) a l'ecart e, son dehors, et l'etroitesse voulue en bas, au ras du levier."""
    VI = __import__("pieces_fus_vitrage"); k, C_ = VI.bord_interieur("F3"); w = T._dehors(C_); R_ = C_ + VI.largeur_conge("F3", w)[:, None] * w; R_ = _regulier(T.propre(T.direct(K.de_theta(np.stack([T.tour(k.theta(R_[:, 0], R_[:, 1])), R_[:, 1]], 1)))), 56); w = T._dehors(R_); f = .22 + .78 * rampe(K.point(R_)[:, 1], 11.8, 13.8); return R_ + (e * f)[:, None] * w, w, f


def cadre_hublot_int():
    """baie du hublot vue de la cabine : deux gradins clairs emboites entre la garniture et le conge du module vitrage, et le joint noir au bord de la vitre teintee [M] gradins et trait sombre des photos de cabine du 960 et de 930_8 ; largeurs [E]."""
    R_, w, f = _tour_cadre(); h = galbe_haut(R_ + (.68 * f)[:, None] * w, list(_BORDS)); g = -F.GARNI; sec = [(-.05, .03, 0), (0, -.045, 0), (.05, -.065, 0), (.25, -.065, 0), (.31, -.10, .45), (.53, -.10, .45), (.60, -.10, 1), (.76, -.10, 1), (.79, .06, 0)]
    p = moul(np.stack([np.stack([e * f, g + z - k * h], 1) for e, z, k in sec], 1), ["garniture_grise"] * 3 + ["garniture_claire"] * 5 + ["garniture_grise"], R_, w)
    VI = __import__("pieces_fus_vitrage"); k, C_ = VI.bord_interieur("F3"); C_ = _regulier(T.direct(C_), 48); w = T._dehors(C_); s = [(-.075, -2.18), (-.06, -2.275), (.045, -2.285), (.075, -2.18)]; n = len(C_); V = np.concatenate([k.point(C_ + e * w, d) for e, d in s]); L_ = T.longueur(C_); Fa, U = [], []
    for q in range(4):
        for i in range(n): j, t = (i + 1) % n, (q + 1) % 4; Fa.append((q * n + i, t * n + i, t * n + j, q * n + j)); U.append([(L_[i], .1 * q + 900), (L_[i], .1 * q + 900.1), (L_[i + 1], .1 * q + 900.1), (L_[i + 1], .1 * q + 900)])
    return lisse(p, 50) + lisse(Piece().ajoute(V, Fa, U, "joint_noir"), 60)


def couture_haute():
    """couture claire au raccord de la garniture claire et de la tablette."""
    a = np.linspace(AF_TAB - .75, float(pts(lieu(Y_TAB, "ar"), -1.20, 0)[0, 2]) + .8, 24); q = K.flanc(np.array([(v, Y_TAB + .30) for v in a]), 1); return RB.ruban(K.point(q, -F.GARNI), -K.normale(q), "couture_claire", leve=.004)
R_PENE, R_BAGUE = .215, .335                                     # pene de 11 mm dans une bague doree de 17 mm [M] TBM 910, pastille de 18 mm pour regle


def rivets_bande():
    """rangee de rivets noirs de la bande de l'encadrement : relief seul, la couleur reste celle de la bande."""
    s = np.arange(S_BAS_AR + 1.0, S_BAS_AV + LT - 1.0, 1.9) % LT; M_ = bord(s, _sur(.15 * f_ha, s) - .03, -1.17); return RB.pastille([(m[:3, 3], -m[:3, 2]) for m in M_], "rivets_peau_28", leve=.004)


def montant():
    """ferrures fixees sur les montants : supports des verins, gaches des penes, renvois des cables, montant noir de l'arriere et sa gache."""
    # avant : support triangulaire du verin, gache du pene, galet du cable, pastille ronde de l'habillage
    M_, q = _vers(LT - 7.67, -.04, -1.48, MV.VERINS["VERIN_CAB_AV"][0]); R = (bloc(adouci([(-1.05, .42), (1.15, .42), (.38, -.66), (-.38, -.66)], [.14, .14, .16, .16]), -.17, .03, .035, "peinture_noire", bas=.035) + tige(q[2], -.12, .11, 10, "acier_nu", .02).T(tra(q[0], q[1], 0))).T(M_); dos = rot("X", 180)
    for x, y in ((-.72, .20), (.80, .20), (0, -.42)): R = R + _vis(.105).T(M_ @ tra(x, y, -.169) @ dos)
    M_, q = _vers(lieu(10.2, "av"), -.02, -2.40, MV.CABLES["CABLE_CAB_AV"][0]); R = R + (revolution([(-.09, .06), (-.09, .27), (-.06, .29), (0, .235), (.06, .29), (.09, .27), (.09, .06)], 16, "noir_satin", ferme=True, seuil=70) + tige(-.14, .36, .07, 8, "visserie", .015) + _vis(.12).T(tra(0, 0, -.139) @ dos) + bloc(rect(.60, .52, .10, 0, 0, 45), .11, .17, .015, "peinture_noire", bas=.015) + bloc(rect(.60, .10, .02, 0, .16, 90), .15, .42, .01, "peinture_noire")).T(M_ @ tra(q[0], q[1] - .28, q[2]))
    for n, z0, z1, re, f in (("PC_PENE_AV", .62, .815, .40, "cadmium_jaune"), ("PC_PENE_AR", .86, 1.14, .44, "acier_phosphate")): p, d, _ = MV.PENES[n]; R = R + revolution([(z0, R_PENE + .035), (z0, re - .03), (z0 + .03, re), (z1, re), (z1, R_PENE + .035)], 20, f, ferme=True, seuil=60).T(repere(p, d, (0, 1.0, 0)))
    R = R + revolution([(.03, 0), (.03, .27), (-.02, .27), (-.045, .245), (-.045, 0)][::-1], 16, "garniture_claire", seuil=60).T(bord(lieu(11.75, "av"), -.075, -2.05)[0])
    # arriere : montant noir visible dans l'echancrure de l'habillage, equerre et axe de la rotule du verin, pastille
    c, w, s = _trajet(lieu(Y_ENT[0] - .10, "ar"), lieu(Y_ENT[1] + .08, "ar"), [S_TAB_AR - .13, S_TAB_AR + .13]); b = np.interp(s, [S_TAB_AR - .13, S_TAB_AR + .13], [-2.44, -1.96]); R = R + moul(section((.32, -1.39), (.09, -1.39), (.09, b), (.32, b), n=len(s)), "peinture_noire", c, w, False)
    M_, q = _vers(lieu(10.62, "ar"), .09, -1.74, MV.VERINS["VERIN_CAB_AR"][0]); R = R + (bloc(rect(1.50, .84, .14), -.09, .03, .03, "peinture_noire", bas=.03) + bloc(adouci([(q[0] - .42, q[1] - .36), (q[0] + .42, q[1] - .36), (q[0] + .42, q[1] + .36), (q[0] - .42, q[1] + .36)], .16), -.16, -.08, .035, "peinture_noire", bas=.01) + tige(q[2], -.14, .12, 12, "acier_nu", .02).T(tra(q[0], q[1], 0))).T(M_)
    for x in (-.60, .60): R = R + _vis(.115, "cadmium_jaune").T(M_ @ tra(x, .24, -.089) @ dos)
    R = R + revolution([(.03, 0), (.03, .235), (-.03, .235), (-.05, .21), (-.05, 0)][::-1], 16, "peinture_blanche", seuil=60).T(bord(lieu(8.55, "ar"), .09, -1.66)[0])
    # deux poulies brunes dans leur chape claire, axes argentes et entretoises dorees [M] N330KT
    M_ = bord(lieu(6.2, "ar"), -.12, -1.72)[0]; q2 = (np.linalg.inv(M_) @ bord(lieu(5.0, "ar"), -.12, -1.82)[0])[:3, 3]
    for (x, y), r in (((0, 0), .47), ((q2[0], q2[1]), .41)): R = R + (revolution([(-.11, .13), (-.11, r - .02), (-.09, r), (0, r - .07), (.09, r), (.11, r - .02), (.11, .13)], 18, FIN_POULIE, ferme=True, seuil=70) + tige(-.19, .30, .125, 12, "visserie", .02) + revolution([(-.13, 0), (-.13, .20), (-.155, .20), (-.165, .19), (-.165, 0)][::-1], 14, "nickel", seuil=60) + _vis(.13, "nickel", 10).T(tra(0, 0, -.186) @ dos)).T(M_ @ tra(x, y, 0))
    R = R + (bloc(G.enveloppe([(.15, 0, .42), (q2[0] - .1, q2[1], .38)], 10), .15, .235, .025, "alu_brut", bas=.02) + bloc(G.enveloppe([(0, -.05, .13), (q2[0], q2[1] - .05, .13)], 8), -.165, -.125, .01, "alu_brut", bas=.01)).T(M_)
    for x, y in ((.30, .62), (q2[0] - .15, .62)): R = R + (bloc(rect(.46, .46, .10, 0, 0, 45), .11, .235, .025, "alu_brut", bas=.02) + _ecrou(.125, "cadmium_jaune", .15, 1.2, 10).T(tra(0, 0, .112) @ dos)).T(M_ @ tra(x, y, 0))
    M_ = bord(lieu(3.2, "ar"), .09, -1.75)[0]; R = R + (bloc(rect(1.5, .72, .14), -.20, .03, .04, "peinture_noire", bas=.04) + tige(-.36, -.15, .17, 14, "acier_phosphate", .04).T(tra(.42, 0, 0)) + _vis(.10).T(tra(-.45, 0, -.199) @ dos)).T(M_); return lisse(R, 55)


L_CORPS = {"VERIN_CAB_AV": 11.02, "VERIN_CAB_AR": 13.80}       # longueur du cylindre noir [M] deux photos porte ouverte (0,28 et 0,33 m dans la fiche)


def verin(n):
    """verin a gaz ferme : corps (cylindre creux, embout a rotule) et tige ; le corps est du cote cadre a l'avant, du cote porte a l'arriere."""
    A_, B_ = (np.array(v) for v in MV.VERINS[n]); A_, B_ = (A_, B_) if n.endswith("AV") else (B_, A_); D = np.linalg.norm(B_ - A_); l = L_CORPS[n]; emb = [(-.29, 0), (-.29, .16), (-.21, .26), (0, .30), (.21, .26), (.31, .17)]
    corps = revolution(emb + [(.58, .17), (.62, .21), (.66, .30), (.71, .355), (.70 + l - .06, .355), (.70 + l, .30), (.70 + l, .185), (.95, .185), (.95, 0)], 20, "peinture_noire").T(repere(A_, (B_ - A_) / D))
    k = 1.95 if n.endswith("AV") else 1.10; e2 = emb if n.endswith("AV") else [(-.42, 0), (-.42, .27), (-.33, .37), (.50, .37), (.60, .30), (.62, .19)]; t = revolution(e2 + [(.64, .155), (D - k - .05, .155), (D - k, .12), (D - k, 0)], 16, "acier_phosphate", fins=["noir_satin"] * len(e2) + ["acier_phosphate"] * 3).T(repere(B_, (A_ - B_) / D)); return corps, t


def cable(n): A_, B_ = (np.array(v) for v in MV.CABLES[n]); return balaye([A_ + (B_ - A_) * v for v in (0, .5, 1)], .062, 8, "gaine_noire")


def bouton_ext():
    """bouton de fermeture sur la peau, derriere la porte : bague sombre et poussoir argente."""
    return (revolution([(-.025, 0), (-.025, .53), (.035, .53), (.06, .50), (.06, .435), (.02, .415), (.02, 0)], 26, "anodise_noir") + revolution([(.03, 0), (.03, .39), (.09, .395), (.135, .35), (.155, .20), (.16, 0)], 24, "alu_poli_ext")).T(repere((22.9574, 1.97, -251.74), (.99442, -.02127, -.10336), (0, 0, -1.0)))


def bouton_int():
    """bouton noir de fermeture sur la garniture de cabine, devant la porte."""
    return (tube(-.03, .05, .455, .53, 24, "plastique_noir", .02) + revolution([(-.03, 0), (-.03, .44), (.09, .44), (.13, .40), (.15, .22), (.155, 0)], 24, "garniture_noire")).T(repere((22.7554, 15.80, -192.10), (-.98812, -.15358, .00634), (0, 0, 1.0)))


def plaquette(P, r, d0, d1, fin):
    """disque mince qui epouse la peau ou la garniture, support d'une etiquette ronde : centre P, du fond cache d0 a la face vue d1."""
    P = np.array(P, float); c = K.de_points(P[None])[0]
    for _ in range(6):                                          # le point de la carte dont la normale passe par P
        q = K.point(np.array([c, c + [.1, 0], c + [0, .1]]), d1); J = (q[1:] - q[0]).T / .1; c = c + np.linalg.lstsq(J, P - q[0], rcond=None)[0]
    t = np.linspace(0, 2 * pi, 28, endpoint=False); C_ = T.direct(np.stack([c[0] + r * np.cos(t), c[1] + r * np.sin(t)], 1)); p = coupelle(C_, [(-r * .55, d1), (0, d1), (0, d0), (-r * .55, d0)], fin)
    return p if d1 > d0 else Piece().ajoute(p.v, [f[::-1] for f in p.f], [u[::-1] for u in p.uv], fin)


# ------------------------------------------------------------------ 8. etiquettes (dessins_fus_porte_cabine.py) et rangees de rivets peintes sur la peau
DECORS = []
O_TT, O_PT = (3.54, -221.04), (10.70, -208.45)                  # centres (y, a) des arcs TURN TO OPEN et PULL & TURN [M]


def etiquettes():
    """placards 19 a 22 du manuel."""
    DECORS.clear(); dehors, dedans = (0, 0, -1.0), (0, 0, 1.0); nor = lambda M_, z=1: tuple(float(v) for v in z * M_[:3, 2]); org = lambda M_: tuple(float(v) for v in M_[:3, 3]); d = lambda **k: DECORS.append(k)
    M_ = sur_peau(O_TT[0], O_TT[1] - .925); d(nom="pc_tourner_ouvrir", sur="PC_TOLE", o=org(M_), n=nor(M_), x=dehors, l=.86, h=1.94, libelle="Plaquette n° 19 : TURN TO OPEN, flèche vers le haut", ref="[O]")
    M_ = rep_levier(MV.LEV_EXT); q = M_ @ np.array([-.62, 0, 0, 1]); d(nom="pc_pousser", sur="PC_POIGNEE_EXT", o=tuple(float(v) for v in q[:3]), n=nor(M_), x=tuple(float(v) for v in M_[:3, 1]), l=.80, h=.36, libelle="PUSH, au bout du levier du côté du pivot", ref="[O]")
    M_ = sur_peau(O_PT[0] + 1.20, O_PT[1] + 1.135, -F.GARNI); d(nom="pc_tirer_tourner", sur="PC_GARNI_HAUT", o=org(M_), n=nor(M_, -1), x=dedans, l=2.68, h=2.66, libelle="Plaquette n° 22 : PULL & TURN, devant le bout du levier intérieur", ref="[O] [M]")
    p, n = sur_bosse(7.05, -225.55); d(nom="pc_tenir_deverrouiller", sur="PC_GARNI_BOSSE", o=tuple(float(v) for v in p), n=tuple(float(-v) for v in n), x=dedans, l=2.60, h=.37, libelle="Plaquette n° 22 : HOLD TO UNLOCK, flèche vers le bouton de déverrouillage", ref="[O], place [E]")
    d(nom="pc_fermer_dehors", sur="PC_COURONNES", o=(22.9574, 1.97, -251.74), n=(.99442, -.02127, -.10336), x=dehors, l=1.73, h=1.73, forme="disque", libelle="Plaquette n° 20 : PRESS TO CLOSE THE DOOR", ref="[O] [M]")
    d(nom="pc_fermer_dedans", sur="PC_COURONNE_CABINE", o=(22.7554, 15.80, -192.10), n=(-.98812, -.15358, .00634), x=dedans, l=1.90, h=1.90, forme="disque", libelle="Plaquette n° 21 : CLOSE DOOR", ref="[O] [M]")


def LIGNES():
    """quatre rangees verticales de rivets sur la peau, devant la porte [M]."""
    y = np.linspace(-9.5, 30.5, 28); return [dict(genre="rivets", pas=1.0, d=.16, P=[tuple(float(c) for c in p) for p in S.flanc(y, np.full(len(y), a), 1)]) for a in (-193.0, -193.6, -194.4, -195.5)]


def pieces():
    L_ = []

    def ajoute(p, nom, os_, libelle, ref, eclate=(0, 0, 0), atlas="D", densite=1.0, niv=0, **k):
        L_.append(dict(p=p, nom=nom, os_=os_, libelle=libelle, ref=ref, eclate=eclate, atlas=atlas, densite=densite, niv=niv, **k))

    ajoute(tole(), "PC_TOLE", "PORTE_CABINE", "Tôle extérieure de la grande porte de cabine, qui épouse le flanc du fuselage", "[M]", (14, 2, 0), densite=1.0)
    ajoute(lisere(), "PC_REBORD", "PORTE_CABINE", "Filet clair de 2 mm au bord de la porte", "[P] [M]", (12, 2, 0), "P")
    L_.append(RB.dict_ruban("PC_JOINT_PORTE", "PORTE_CABINE", joint_porte(), "joint_perfore", "Bande grise du bord de la porte, striée en long et finement percée, contre laquelle appuient les lèvres du cadre", "[P] [M]", ouvert=1, eclate=(12, 2, 0)))
    ajoute(chant_perce(), "PC_CHANT", "PORTE_CABINE", "Chant noir de la porte, en feuillure : les vérins s'y logent porte fermée", "[P] [M]", (10, 2, 0), "P")
    ajoute(joint(), "PC_JOINT", "FUSELAGE", "Joint d'étanchéité à quatre lèvres de l'encadrement", "[P]", (3, 0, 0), "P")
    ajoute(bande_noire(), "PC_BANDE", "FUSELAGE", "Bande noire rivetée de l'encadrement, entre le joint et l'habillage", "[P]", (0, 0, 0), "P")
    ajoute(habillage(True), "PC_HABILLAGE_HAUT", "FUSELAGE", "Habillage moulé clair de l'encadrement, avec les caissons qui cachent les deux vérins", "[P] [M]", (-6, 0, 0), "P", 1.0, detail="GARNITURE")
    ajoute(habillage(False), "PC_HABILLAGE_BAS", "FUSELAGE", "Habillage du bas des montants de la porte, dans la teinte des parois basses", "[P] [M]", (-6, 0, 0), "P", 1.0, detail="CUIR")
    ajoute(baguette(), "PC_BAGUETTE", "FUSELAGE", "Baguette rapportée qui couvre le bord du toit le long de la charnière, à queues pointues", "[M]", (0, 6, 0))
    ajoute(gousset(), "PC_GOUSSET", "FUSELAGE", "Coin de tôle du toit, entre l'arrondi avant de l'ouverture et la charnière", "[P] [D]", (0, 5, 0), niv=1)
    L_.append(RB.dict_ruban("PC_BAGUETTE_VIS", "FUSELAGE", rivets_baguette(), "rivets", "Rangée de rivets de la baguette de charnière", "[P]", eclate=(0, 6, 0), ouvert=1)); L_.append(RB.dict_ruban("PC_FEUILLE_VIS", "PORTE_CABINE", rivets_feuille(), "rivets", "Rivets de la feuille mobile de la charnière", "[M]", eclate=(6, 7, 0), ouvert=1))
    ajoute(lisse(noeuds(False) + embouts() + auget(), 45), "PC_CHARNIERE_FIXE", "FUSELAGE", "Charnière à piano : nœuds fixes, sur le toit, et la bande ronde qui les prolonge devant et derrière la porte", "[P] [M]", (0, 4, 0))
    ajoute(noeuds(True), "PC_CHARNIERE_MOBILE", "PORTE_CABINE", "Charnière à piano : nœuds mobiles, sur la porte", "[P] [M]", (4, 6, 0))
    ajoute(feuille(), "PC_FEUILLE", "PORTE_CABINE", "Feuille mobile de la charnière, fixée sur la tôle de la porte", "[P] [E]", (6, 7, 0))
    ajoute(gouttiere(), "PC_GOUTTIERE", "FUSELAGE", "Gouttière noire sous la charnière, avec ses deux pattes", "[P] [M]", (0, -5, 0), "P")
    q = seuil(); ajoute(q[0] + q[1], "PC_SEUIL", "FUSELAGE", "Tôle de seuil polie, d'une seule pièce, inclinée vers l'extérieur, où se fixent l'escalier et les gâches, et le profil noir à lèvres de son bord", "[P] [M]", (0, -8, 0), "P"); ajoute(q[2], "PC_CONTREMARCHE", "FUSELAGE", "Bord roulé de la moquette, qui couvre le haut de la tôle de seuil, et son filet de bronze", "[P] [E]", (-6, -8, 0), "P", .7)
    ajoute(gaches(), "PC_GACHES", "FUSELAGE", "Trois gâches du seuil : un galet de bronze entre deux joues noires, saisi par les crochets de la porte", "[P] [M]", (0, 6, 0), "P", 1.3)
    _OBJ["poutre"] = poutre(); ajoute(_OBJ["poutre"], "PC_POUTRE", "PORTE_CABINE", "Structure noire du bas de la porte, d'une seule pièce : bande des crochets et leurs logements, coins arrondis, plage contre le joint", "[P] [M]", (8, -8, 0), "P")
    ajoute(crochets(), "PC_CROCHET", "PC_CROCHETS", "Trois crochets de verrouillage du bas de la porte, sur un axe commun", "[P] [M]", (4, -11, 0), "P", 1.5)
    ajoute(supports_crochets(), "PC_CROCHET_SUPPORT", "PORTE_CABINE", "Oreilles et axes des trois crochets", "[P] [E]", (6, -12, 0), "P", 1.3)
    ajoute(retour(), "PC_RETOUR", "PORTE_CABINE", "Retour noir du bord avant de la porte, au fond de la place de la main courante, et sa plaque vissée", "[P] [M]", (-4, 0, 6), "P")
    ajoute(lisere_niche(), "PC_LISERE", "PORTE_CABINE", "Filet clair au pied du renfoncement de l'escalier et sa patte avant", "[P] [M]", (-6, -6, 0), "P")
    ajoute(details_niche(), "PC_NICHE", "PORTE_CABINE", "Fond du renfoncement : bouchon, sangle de tirage en S avec sa boucle, plaquette à deux vis", "[P] [M] [O]", (-8, 0, 0), "P", 1.3)
    L_.append(RB.dict_ruban("PC_SANGLE", "PORTE_CABINE", sangle_niche(), "sangle_sombre", "Sangle de tirage tissée du renfoncement, à plat aux deux bouts, en boucle au milieu", "[M] [E]", eclate=(-9, 0, 0), ouvert=1))
    q = garniture_basse(); ajoute(q[0], "PC_GARNI_BAS", "PORTE_CABINE", "Garniture basse avant de la porte, d'une seule pièce : montant, renfoncement moulé pour l'escalier relevé et ses bossages", "[P] [R] [O]", (-14, 0, 0), "P", 1.0, detail="CUIR"); ajoute(q[1], "PC_GARNI_BOSSE", "PORTE_CABINE", "Garniture basse arrière, d'une seule pièce : bosse, accoudoir à bourrelet, jupe du bas et encoches des deux crochets", "[P] [R] [O]", (-14, 0, 0), "P", 1.0, detail="CUIR")
    ajoute(coussin_accoudoir(), "PC_GARNI_COUSSIN", "PORTE_CABINE", "Coussin clair de la poche d'accoudoir de la porte", "[E], place [M]", (-18, 2, 0), "P", 1.0, detail="CUIR")
    L_.append(RB.dict_ruban("PC_GARNI_COUSSIN_COUTURE", "PORTE_CABINE", couture_coussin(), "couture_sombre", "Couture du coussin de l'accoudoir", "[E]", eclate=(-18, 2, 0), ouvert=1))
    ajoute(garniture_haute(), "PC_GARNI_HAUT", "PORTE_CABINE", "Garniture intérieure claire de la porte, d'une seule pièce autour du hublot, à doux renflement", "[P] [M]", (-10, 0, 0), "P", 1.0, detail="GARNITURE"); L_.append(RB.dict_ruban("PC_GARNI_COUTURE", "PORTE_CABINE", couture_haute(), "couture_claire", "Couture au raccord de la garniture claire et de la tablette", "[E]", eclate=(-10, 0, 0), ouvert=1))
    ajoute(cadre_hublot_int(), "PC_HUBLOT_CADRE", "PORTE_CABINE", "Baie du hublot de la porte, vue de la cabine : deux gradins clairs emboîtés et joint noir au bord de la vitre", "[P] [M] [E]", (-12, 0, 0), "P", 1.0, detail="GARNITURE")
    q = tablette()
    if TABLETTES_EN == "carbone": ajoute(q[0], "PC_TABLETTE", "PORTE_CABINE", "Tablette de la porte en %s, dans le prolongement de celle de la cabine" % MAT_TAB, "[P] [M]", (-16, 3, 0), "X"); ajoute(q[1], "PC_TABLETTE_FILET", "PORTE_CABINE", "Filet métallique clair sur l'arête de la tablette de la porte", "[P] [M]", (-16, 3, 0), "P")
    else: ajoute(q[0] + q[1], "PC_TABLETTE", "PORTE_CABINE", "Tablette de la porte en %s, dans le prolongement de celle de la cabine" % MAT_TAB, "[P] [M]", (-16, 3, 0), "P")
    # mecanisme
    ajoute(cuvette() + serrure(), "PC_CUVETTE", "PORTE_CABINE", "Cuvette polie de la poignée extérieure et sa serrure ronde", "[M] [P]", (18, 0, 0), "P", 1.4)
    ajoute(levier_ext(), "PC_POIGNEE_EXT", "PC_LEVIER_EXT", "Levier extérieur : on pousse l'avant, il sort de sa cuvette et tourne vers le haut", "[M] [P]", (22, 0, 0), "P", 1.4)
    q = poignee_int(); ajoute(q[0], "PC_POIGNEE_INT_EMBASE", "PORTE_CABINE", "Embase de la poignée intérieure", "[O] [E]", (-13, 0, 0), "P", 1.3); ajoute(q[1], "PC_POIGNEE_INT", "PC_LEVIER_INT", "Levier intérieur à cadre poli et garniture sombre : on le tire puis on le tourne vers le haut", "[M] [O]", (-17, 0, 0), "P", 2.0)
    q = deverrouillage(); ajoute(q[0], "PC_DEVERROU_BAGUE", "PORTE_CABINE", "Bague du bouton de déverrouillage intérieur", "[O]", (-17, 0, 0), "P", 1.3); ajoute(q[1], "PC_DEVERROU_BOUTON", "PC_BOUTON_INT", "Bouton de déverrouillage, à tenir enfoncé pour tourner la poignée", "[O]", (-19, 0, 0), "P", 1.3)
    q = voyants(); ajoute(q[0], "PC_VOYANTS_EXT", "PORTE_CABINE", "Corps des cinq voyants extérieurs du verrouillage", "[M]", (16, 0, 0), "P", 2.0); ajoute(q[1], "PC_VOYANTS_INT", "PORTE_CABINE", "Corps et bagues des cinq voyants intérieurs du verrouillage", "[O] [M]", (-13, 0, 0), "P", 1.5); ajoute(q[2], "PC_VOYANTS_VERRE", "PORTE_CABINE", "Glaces des voyants", "[P]", (0, 0, 0), "V"); ajoute(q[3], "PC_REPERE_BANDES", "PC_REPERES", "Repères hachurés des dix voyants : verts verrouillé, rouges déverrouillé", "[O] [P]", (0, 0, 0), "P", 2.5)
    ajoute(pene("PC_PENE_AV"), "PC_DOIGT_AV", "PC_PENE_AV", "Pêne avant à tête bombée, qui entre dans le montant", "[P] [M]", (4, 0, 8), "P"); ajoute(pene("PC_PENE_AR"), "PC_DOIGT_AR", "PC_PENE_AR", "Pêne arrière à tête bombée, qui entre dans le montant", "[P] [M]", (4, 0, -8), "P")
    ajoute(ferrures_porte(), "PC_FERRURES_CHANT", "PORTE_CABINE", "Ferrures du chant : bagues et fourreaux des pênes, plaques noires, goujons des câbles, barillet et sa gaine, plaques des vérins", "[P] [M]", (8, 0, 0), "P", 1.6)
    L_.append(RB.dict_ruban("PC_CHANT_VIS", "PORTE_CABINE", vis_chant(), "vis_inox", "Petites vis plates du chant et du bas de la porte", "[P] [M]", eclate=(8, 0, 0), ouvert=1)); L_.append(RB.dict_ruban("PC_BANDE_RIVETS", "FUSELAGE", rivets_bande(), "rivets_peau_28", "Rivets noirs de la bande de l'encadrement", "[P]", ouvert=1))
    ajoute(montant(), "PC_FERRURES_MONTANT", "FUSELAGE", "Ferrures des montants : supports des vérins, gâches des pênes, poulies et passe-câble", "[P] [M]", (-3, 0, 0), "P", 1.6)
    for n, m, cote in (("VERIN_CAB_AV", "AV", "avant"), ("VERIN_CAB_AR", "AR", "arrière")): q = verin(n); ajoute(q[0], "PC_VERIN_%s_CORPS" % m, n + "_CORPS", "Corps du vérin à gaz %s de la porte" % cote, "[M] [R]", (8, 6, 0), "P"); ajoute(q[1], "PC_VERIN_%s_TIGE" % m, n + "_TIGE", "Tige du vérin à gaz %s de la porte" % cote, "[M] [R]", (8, 0, 0), "P")
    for m, cote in (("AV", "avant"), ("AR", "arrière")): ajoute(cable("CABLE_CAB_" + m), "PC_CABLE_" + m, "CABLE_CAB_" + m, "Câble %s du moteur de fermeture" % cote, "[P] [R]", (6, 0, 0), "P", .6)
    ajoute(bouton_ext(), "PC_BOUTON_EXTERIEUR", "FUSELAGE", "Bouton extérieur de fermeture motorisée, derrière la porte", "[M] [P]", (6, 0, 0), "P", 1.3); ajoute(plaquette((22.9574, 1.97, -251.74), .875, -.04, .010, "fuselage_ext"), "PC_COURONNES", "FUSELAGE", "Fond mince du placard rond du bouton extérieur", "[O] [M]", (0, 0, 0), densite=1.2); ajoute(plaquette((22.7554, 15.80, -192.10), 1.05, -F.GARNI + .04, -F.GARNI - .010, "garniture_claire"), "PC_COURONNE_CABINE", "FUSELAGE", "Fond mince du placard rond du bouton de cabine", "[O] [M]", (0, 0, 0), "P", 1.0, detail="GARNITURE"); ajoute(bouton_int(), "PC_BOUTON_CABINE", "FUSELAGE", "Bouton de fermeture motorisée dans la cabine, devant la porte", "[M] [P]", (-6, 0, 0), "P", 1.3)
    etiquettes(); return L_
