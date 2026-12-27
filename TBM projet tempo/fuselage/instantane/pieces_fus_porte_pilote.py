# -*- coding: utf-8 -*-
"""Module `porte_pilote` : porte d'acces du pilote (groupe PORTE_PILOTE), son encadrement et ses charnieres (groupe FUSELAGE), leviers, bouton, penes, cordon.
Tout est dessine dans l'etat FERME, repere H = (x, y, a) en pouces.
  (u, a) : carte de tolerie K (theta0 = 85) ; e : ecart au contour de la porte (negatif = dans la baie) ; d : hauteur sur la peau (negatif = dans le fuselage) ; w : ecart au contour de la glace (positif = hors de la glace)
  s : abscisse le long du contour de la porte, sens direct vu de dehors : bas avant (0), bas (3 a 12), pan arriere bas (12 a 40), arriere (40 a 60), haut (62 a 74), pan oblique (76 a 95), avant (98 a 119)
Formes mesurees sur les photos calees ho_pilote, dh_pilote, hf_pilote et sur trois photos calees par moi (t980_pilote_z, n330kt_ml_pil, hls_vyb), et sur la figure du manuel (g980_pil).
Construction partielle pour les essais : variable d'environnement PP=tole,cadre,charnieres,leviers,phare,haut,bas,accoudoir,details."""
import os, math
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from geo import *
import formes as X
import fonte as C
import tolerie as T
import surface_fuselage as S
import cotes_fuselage as F
import mouv_fus_porte_pilote as MV
import trous_fus_porte_pilote as TR
import dessins_fus_porte_pilote as DE

PP, FU = "PORTE_PILOTE", "FUSELAGE"
DECORS, LIGNES, FEUX = [], [], []
K, C0 = F.contour("pilote"); V0 = F.dans(K, "vitre_pilote")
CF = T.serre(C0, .2, .2); LS = T.longueur(CF); TOUR = float(LS[-1]); WF = T._dehors(CF)


def _n(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
def lisse_(x, a, b): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def pch(x, table):
    """courbe lisse sans depassement (cubique monotone) par une table [(x, y), ...]"""
    t = np.asarray(sorted(table), float); X0, Y = t[:, 0], t[:, 1]; h = np.diff(X0); s = np.diff(Y) / h; m = np.zeros(len(X0)); m[0], m[-1] = s[0], s[-1]
    for i in range(1, len(X0) - 1):
        m[i] = 0 if s[i - 1] * s[i] <= 0 else 3 * (h[i - 1] + h[i]) / ((2 * h[i] + h[i - 1]) / s[i - 1] + (h[i] + 2 * h[i - 1]) / s[i])
    x = np.clip(np.asarray(x, float), X0[0], X0[-1]); i = np.clip(np.searchsorted(X0, x) - 1, 0, len(h) - 1); u = (x - X0[i]) / h[i]
    return (2 * u ** 3 - 3 * u ** 2 + 1) * Y[i] + (u ** 3 - 2 * u ** 2 + u) * h[i] * m[i] + (-2 * u ** 3 + 3 * u ** 2) * Y[i + 1] + (u ** 3 - u ** 2) * h[i] * m[i + 1]


# ================================================================== contours
def epure(Q, tol=.008, ferme=True):
    """retire les points superflus d'un contour (Douglas-Peucker)."""
    Q = np.asarray(Q, float); n = len(Q)

    def rec(i, j):
        if j <= i + 1: return []
        P = Q[np.arange(i, j + 1) % n]; d = P[-1] - P[0]; l = np.linalg.norm(d); r = np.abs((P[1:-1, 0] - P[0, 0]) * d[1] - (P[1:-1, 1] - P[0, 1]) * d[0]) / l if l > 1e-9 else np.linalg.norm(P[1:-1] - P[0], axis=1); k = int(r.argmax())
        return rec(i, i + 1 + k) + [i + 1 + k] + rec(i + 1 + k, j) if r[k] > tol else []
    if ferme:
        m = int(np.linalg.norm(Q - Q[0], axis=1).argmax()); I = [0] + rec(0, m) + [m] + rec(m, n)
    else:
        I = [0] + rec(0, n - 1) + [n - 1]
    return Q[np.array(I) % n]


CE = epure(C0)


def au(s, e=0.0):
    """points du contour de porte a l'abscisse s, decales de e : (q (n, 2), normale sortante, tangente)."""
    s = np.atleast_1d(np.asarray(s, float)) % TOUR; q = T.au_long(CF, s); h = .15; t = T.au_long(CF, s + h) - T.au_long(CF, s - h); t /= np.linalg.norm(t, axis=1, keepdims=True); w = np.stack([t[:, 1], -t[:, 0]], 1); return q + np.asarray(e, float).reshape(-1, 1) * w, w, t


def troncon(s0, s1, pas=(1.0, 3.0), tol=.008):
    """ligne ouverte du contour, de s0 a s1 dans le sens direct (s1 peut depasser le tour)."""
    n = max(2, int((s1 - s0) / .2)); return T.serre(epure(au(np.linspace(s0, s1, n))[0], tol, False), *pas, False)


def abscisse(P):
    """abscisse s du point du contour le plus proche d'un point H voisin de la peau."""
    q = K.de_points(np.atleast_2d(np.asarray(P, float))); return LS[((q[:, None] - CF) ** 2).sum(2).argmin(1)]


def rep_chant(s, d, e, tourne=0.0):
    """repere sur le chant de la porte : Z sort de la porte (vers l'encadrement), X suit le contour (sens direct), Y vers l'exterieur de l'avion."""
    q, w, t = au(s, e); P = K.point(np.r_[q, q + .05 * w, q + .05 * t], d); z = _n(P[1] - P[0]); x = P[2] - P[0]; x = _n(x - (x @ z) * z); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(z, x), z, P[0]; return M @ rot("Z", tourne)


def rep_peau(P, d=0.0, dedans=False, sens=(0.0, 1.0)):
    """reperes poses sur la peau aux points (u, a) : Z vers l'exterieur (ou vers la cabine), X suivant sens."""
    M = T.reperes(K, P, d, sens)
    if dedans: M = np.array([m @ rot("X", 180) for m in M])
    return M


def ay(P): return K.flanc(np.atleast_2d(np.asarray(P, float)))                      # (a, y) -> (u, a)


# ================================================================== moulure a section variable
def moulure_v(Q, PR, fin, ferme=False, fins=None, bouts=True, W=None):
    """Comme T.moulure, avec une section par point : PR (k, m, 2) = (e, d) de chaque point de section, ou fonction(k points) ; Q ligne (k, 2) deja subdivisee, sens direct."""
    Q = np.asarray(Q, float); W = T._dehors(Q, ferme) if W is None else W; k = len(Q); PR = np.broadcast_to(np.asarray(PR, float), (k,) + np.shape(PR)[-2:]); m = PR.shape[1]; V = np.stack([K.point(Q + PR[:, q, :1] * W, PR[:, q, 1]) for q in range(m)], 1)
    return coque(V, fin, ferme, fins, bouts)


def coque(V, fin, ferme=False, fins=None, bouts=True, boucle=True):
    """Solide tendu sur une grille V (k sections, m points de section ferme, 3)."""
    V = np.asarray(V, float); k, m, _ = V.shape; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[V, V[:1]], axis=0), axis=2).max(1))]; H = np.r_[0, np.cumsum(np.linalg.norm(np.roll(V, -1, 1) - V, axis=2).max(0))]
    F_, U, M_ = [], [], []; ns = m if boucle else m - 1
    for i in range(k if ferme else k - 1):
        j = (i + 1) % k; b = math.floor(L[i] / 90.0) * 500.0
        for q in range(ns):
            r = (q + 1) % m; F_.append((i * m + q, i * m + r, j * m + r, j * m + q)); U.append([(b + L[i], H[q]), (b + L[i], H[q + 1]), (b + L[i + 1], H[q + 1]), (b + L[i + 1], H[q])]); M_.append(fins[q] if fins else fin)
    if not ferme and boucle and bouts:
        for i, sg in ((0, -1), (k - 1, 1)):
            f = [i * m + q for q in range(m)]; c = V[i].mean(0); e1 = _n(V[i][m // 2] - V[i][0]); n_ = np.zeros(3)
            for q in range(m): n_ += np.cross(V[i][q] - c, V[i][(q + 1) % m] - c)
            e2 = np.cross(_n(n_), e1); u = [(9000 + sg * 40 + float((p - c) @ e1), float((p - c) @ e2)) for p in V[i]]; F_.append(tuple(f if sg > 0 else f[::-1])); U.append(u if sg > 0 else u[::-1]); M_.append(fins[0] if fins else fin)
    p = Piece(); return p.ajoute(V.reshape(-1, 3), F_, U, M_)                          # l'orientation est refaite par objet() (coques fermees)

# ================================================================== la ligne du joint : pres de la peau partout, 1,12 in plus profonde derriere les charnieres (bas du montant avant) [M] n330kt_ml_pil, n330kt_XF
PI_ = math.pi
S0 = 12.2                                                                            # origine des boucles : l'arriere du seuil
BAS = (3.4, 12.2)                                                                    # zone du seuil
TRANS = [(102.0, 104.9), (117.6, 120.4)]; PROF = 1.12


def tr_(s): return S0 + (np.asarray(s, float) - S0) % TOUR
def ch(s): s = tr_(s); return lisse_(s, *TRANS[0]) * (1 - lisse_(s, *TRANS[1]))


def pas_s(s0=S0, s1=None, pas=3.0, tol=.014, plus=(), fin=.45):
    """abscisses utiles du contour entre s0 et s1 (tout le tour par defaut) : coins fideles a tol, pas au plus de pas, transitions plus fines, valeurs ajoutees plus."""
    b = s1 is None; s1 = s0 + TOUR if b else s1; d = np.linspace(s0, s1, max(3, int((s1 - s0) / .2))); Q = au(d)[0]; Z = epure(Q, tol, False); s = [d[np.linalg.norm(Q - z, axis=1).argmin()] for z in Z]; s[0], s[-1] = s0, s1
    for a, c in TRANS:
        for k in (-1, 0, 1): s += [v for v in np.arange(a, c + .01, fin) + k * TOUR if s0 < v < s1]
    s = np.array(sorted(s)); g = [s[0]]                                              # retire les voisins trop proches (sauf valeurs imposees)
    for v in s[1:]:
        if v - g[-1] > .22: g.append(v)
    if s1 - g[-1] < .22 and len(g) > 1: g.pop()
    g = [v for v in g if not any(abs(v - p) < .2 for p in plus)]; s = np.array(sorted(set(g + list(plus)) | {s1})); r = []
    for a, c in zip(s[:-1], s[1:]): n = max(1, math.ceil((c - a) / pas - 1e-6)); r += [a + (c - a) * i / n for i in range(n)]
    r = np.array(r + ([] if b else [s1])); return r


def file_(s, PR, fin, ferme=False, **k):
    """moulure a section variable le long des abscisses s ; PR : tableau (len(s), m, 2) de points (e, d)"""
    q, w, _ = au(s); return moulure_v(q, PR, fin, ferme, W=w, **k)


# ================================================================== porte : tole exterieure, caisson, joint
PIVOT_AY, STADE = (-132.64, 5.90), (7.72, 1.86)                                      # pivot du levier exterieur (a, y) ; longueur et hauteur de la cuvette [M] (fiche : a -131,7 a -139,5 ; y 4,9 a 6,9)


def rep_poignee(d=0.0):
    """repere de la poignee exterieure : origine sur l'axe du levier, X vers l'arriere (le bout du levier), Y vers le bas, Z dehors."""
    q = ay([PIVOT_AY])[0]; M = T.reperes(K, q[None], d, (0.0, -1.0))[0]; x = np.array([0, 0, -1.0]); z = M[:3, 2]; x = _n(x - (x @ z) * z); M[:3, 0], M[:3, 1] = x, np.cross(z, x); return M


def plat(M, P):
    """points (x, y) du plan d'un repere pose sur la peau -> (u, a)."""
    P = np.atleast_2d(np.asarray(P, float)); return K.de_points(P[:, :1] * M[:3, 0] + P[:, 1:2] * M[:3, 1] + M[:3, 3])


def stade(l, h, cx=0.0, cy=0.0, n=14):
    r = h / 2; a = np.linspace(-90, 90, n) * RAD; D = np.stack([cx + l / 2 - r + r * np.cos(a), cy + r * np.sin(a)], 1); return np.r_[D, np.stack([cx - l / 2 + r - r * np.cos(a), cy - r * np.sin(a)], 1)]


M_POI = rep_poignee(); CX_POI = STADE[0] / 2 - .94                                   # la cuvette commence .94 in devant le pivot
PHARE_H = np.array([26.0, -5.40, -128.43])                                           # phare de givre [M]
M_PH = T.reperes(K, K.de_points(PHARE_H[None]), 0.0, (0.0, 1.0))[0]; PHARE_L = (1.32, 1.50)          # fenetre du phare : X vers le nez, Y vers le haut


def porte_tole():
    trous = [F.dans(K, "vitre_pilote", F.JEU), plat(M_POI, stade(*STADE, cx=CX_POI)), plat(M_PH, X.rect(*PHARE_L, .30, pas=15))]
    o = T.tole("PP_PEAU", K, F.panneau("pilote")[1], trous=trous, d0=-F.EP_PEAU, d1=0.0, maille=(1.7, 3.8), biseau=.02, fin="fuselage_ext", fin_dos="peinture_noire", fin_chant="peinture_noire", bord=(1.2, 3.2))
    return [dict(p=o, nom="PP_PEAU", os_=PP, atlas="D", densite=1.3, eclate=(16, 0, 0), ref="[M]", libelle="Tôle extérieure de la porte d'accès du pilote, percée pour la glace, la poignée et le phare de givre")]


# joint tubulaire : demi-axes .30 (vers la baie) et .28 (en profondeur) ; aile du caisson : au ras du joint a l'arriere, loin sous lui derriere les charnieres [M] bandes redressees de t980_pilote_z et n330kt_ml_pil
D_BRIDE = [(S0, -.62), (16.0, -.58), (54.0, -.58), (57.5, -.68), (72.0, -.68), (97.0, -.73), (128.0, -.75), (S0 + TOUR, -.62)]


def d_tube(s): return -.33 - PROF * ch(s)
def d_bride(s): h = ch(s); return (1 - h) * np.interp(tr_(s), *np.array(D_BRIDE).T) - 1.80 * h


VIS_DOREES = [(87.23, -.70), (93.48, -.70), (98.64, -1.06), (99.79, -1.04), (101.80, -1.06), (108.82, -.86), (113.43, -.88), (118.44, -1.02), (123.56, -.86)]           # fixations dorees de l'aile du caisson, pan oblique, avant et coin du bas : (s, e) [M] n330kt_ml_pil


def caisson():
    s = pas_s(pas=3.2); h = ch(s); dc = d_tube(s); db = d_bride(s); y = K.point(au(s)[0])[:, 1]; bas = lisse_(tr_(s), 104.5, 108.5) * (1 - lisse_(tr_(s), 121.5, 126.0)); n = len(s); PR = np.zeros((n, 8, 2)); ea = -.60 + .54 * h; da = dc + .25; fi = -2.15 - .55 * bas
    for i, (e, d) in enumerate(((ea, -.056), (ea, da), (-.64, da), (-.64, db), (fi, db), (fi, db + .06), (-.86, db + .06), (-.86, -.056))): PR[:, i, 0] = e; PR[:, i, 1] = d
    L = [dict(p=file_(s, PR, "peinture_noire", True), nom="PP_CAISSON", os_=PP, atlas="D", densite=.9, eclate=(11, 0, 0), ref="[M] [P]", libelle="Caisson noir de la porte : chant et aile intérieure qui portent le joint et la garniture")]
    a = np.linspace(0, 2 * PI_, 9, endpoint=False); PR = np.stack([np.broadcast_to(-.36 + .30 * np.cos(a), (n, 9)), dc[:, None] + .28 * np.sin(a)], 2)
    L.append(dict(p=X.lisse(file_(s, PR, "cadre_porte_gris", True), 60), nom="PP_JOINT_TUBE", os_=PP, atlas="D", densite=.9, eclate=(8, 0, 0), ref="[M] [P]", libelle="Joint tubulaire gris clair qui s'écrase contre l'encadrement quand la porte est fermée ; il plonge derrière les charnières"))
    return L


def fixations():
    """fixations dorees sur l'aile du caisson, visibles entre le joint et la garniture du chant avant [M] n330kt_ml_pil"""
    vis = revolution([(-.02, .185), (.014, .18), (.02, .135), (.075, .115), (.10, .05), (.085, 0)], 9, "cadmium_jaune", seuil=50); return T.seme(vis, [rep_peau(au([v], e)[0], float(d_bride(v)), dedans=True)[0] for v, e in VIS_DOREES])

# ================================================================== encadrement fixe (groupe FUSELAGE)
Y_SEUIL, X_SEUIL = -11.4, 19.5
S_RECEPT, DEMI_REC = (77.9, 91.25), 1.30                                              # receptacles des deux penes du pan oblique, demi-largeur de l'interruption de l'habillage [M] ho_pilote, dh_pilote
Y_CLAIR_AV, Y_CLAIR_AR = 2.6, 12.62                                                  # l'habillage est clair au-dessus, gris ardoise au-dessous [M]
# sections de l'habillage (e, d) : du bord de la bande rivetee (0) a l'arrondi (6) puis au retour sous la garniture de cabine (9) [M] largeurs relevees sur hahf_pilote, n330kt_XF, us_avant
HA = [(-.02, -.88), (-.05, -1.05), (-.08, -1.35), (-.06, -1.80), (.03, -2.15), (.18, -2.45), (.40, -2.66), (.70, -2.78), (1.10, -2.79), (1.15, -2.75)]                    # haut et pan oblique
HT = [(-.02, -.88), (-.05, -1.02), (-.06, -1.24), (0.0, -1.50), (.29, -1.82), (.57, -2.12), (.81, -2.38), (1.0, -2.58), (1.11, -2.715), (1.15, -2.75)]                  # haut : linteau horizontal a y 27,70, comme le chant de la porte qui sort a l'horizontale ; crete de la porte relevee sur t980_pilote_z
HB = [(-.02, -.88), (-.07, -1.10), (-.16, -1.60), (-.26, -2.20), (-.33, -2.75), (-.28, -3.12), (-.10, -3.34), (.22, -3.36), (.76, -3.06), (1.15, -2.75)]                  # montant avant, au-dessus des charnieres
HC = [(-.04, -2.10), (-.08, -2.20), (-.16, -2.45), (-.26, -2.75), (-.32, -3.05), (-.26, -3.30), (-.08, -3.46), (.24, -3.44), (.78, -3.10), (1.15, -2.75)]                  # montant avant, a la hauteur des charnieres
HR = [(-.12, -.60), (-.16, -.90), (-.24, -1.50), (-.34, -2.30), (-.45, -3.20), (-.56, -4.15), (-.60, -4.72), (-.44, -5.02), (.35, -4.40), (1.15, -2.75)]                  # montant arriere bas : large joue ou s'ouvre la grille du haut-parleur [M] hahf_pilote
HL = [(-.36, -1.10), (-.42, -1.25), (-.56, -1.60), (-.76, -2.10), (-.90, -2.60), (-.94, -2.95), (-.84, -3.20), (-.50, -3.34), (.40, -3.16), (1.15, -2.75)]                  # montant arriere, bas de la partie claire
HH = [(-.55, -1.86), (-.58, -1.98), (-.62, -2.20), (-.62, -2.55), (-.57, -2.90), (-.42, -3.16), (-.18, -3.30), (.16, -3.28), (.72, -3.02), (1.15, -2.75)]                  # montant arriere haut
HS = [(-.05, -.62), (-.10, -.80), (-.18, -1.20), (-.26, -1.80), (-.33, -2.45), (-.34, -2.90), (-.24, -3.18), (.02, -3.34), (.60, -3.12), (1.15, -2.75)]                    # aux deux bouts du seuil
CLES = [(12.0, HS), (15.5, HS), (21.0, HR), (41.0, HR), (44.6, HL), (46.4, HL), (49.0, HH), (56.6, HH), (59.6, HA), (60.6, HA), (62.4, HT), (71.0, HT), (74.5, HA), (95.0, HA), (99.0, HB), (102.0, HB), (104.9, HC), (117.6, HC), (120.4, HS), (134.0, HS)]


def habit(s):
    """section de l'habillage a l'abscisse s : (n, 10, 2)"""
    s = tr_(s); x = np.array([c[0] for c in CLES]); A = np.array([c[1] for c in CLES]); i = np.clip(np.searchsorted(x, s, side="right") - 1, 0, len(x) - 2); t = np.clip((s - x[i]) / (x[i + 1] - x[i]), 0, 1); t = (t * t * (3 - 2 * t))[:, None, None]; return A[i] * (1 - t) + A[i + 1] * t


def s_y(y, arriere):
    d = np.arange(20.0, 60.0, .05) if arriere else np.arange(97.0, 121.5, .05); return float(d[np.abs(K.point(au(d)[0])[:, 1] - y).argmin()])


def retour(P, y):
    """trois derniers points et dos : retour sous la garniture de cabine au-dessus de la tablette, bord replie au-dessous"""
    n = len(P); t = lisse_(y, 11.5, 12.5)[:, None]; P = P.copy(); p6 = P[:, 6]
    for i, (e, d) in ((7, (.16, .05)), (8, (.27, .16)), (9, (.30, .36))): P[:, i] = t * P[:, i] + (1 - t) * (p6 + (e, d))
    d1, d2, eb = F.COLLERETTE; u = np.ones((n, 1)); do = [t * (u * (eb, d1)) + (1 - t) * (P[:, 9] + (-.05, .10)), t * np.stack([np.clip(P[:, 7, 0] + .14, .74, 1.14), d1 + .16 * np.clip((P[:, 7, 0] - .72) / .3, 0, 1)], 1) + (1 - t) * (P[:, 8] + (-.10, .12)), t * (P[:, 5] + (.24, .30)) + (1 - t) * (P[:, 6] + (.10, .14)), P[:, 3] + (.09, .02), P[:, 0] + (.08, .02)]
    return np.concatenate([P, np.stack(do, 1)], 1)


def charn(n):
    """repere d'une charniere : colonnes p (vers l'arriere), t (axe, vers le haut), n (dehors) ; origine sur l'axe. zs(t) : hauteur de la peau."""
    c = TR.centre(n); t = TR.AXE; q = K.normale(K.de_points(c[None]))[0]; q = _n(q - (q @ t) * t); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.cross(t, q), t, q, c; return M


def z_peau(M, p, t):
    """hauteur de la peau au-dessus du plan (p, t) de la charniere"""
    s = 0.0
    for _ in range(8): P = (M @ [p, t, s, 1])[:3]; q = K.de_points(P[None]); s += float((K.point(q)[0] - P) @ K.normale(q)[0] / (M[:3, 2] @ K.normale(q)[0]))
    return s


S_CH = [float(abscisse([(charn(n) @ [p, 0, .6, 1])[:3]])[0]) for n, p in (("HAUTE", 1.55), ("BASSE", 1.44))]                    # les deux charnieres sur le contour


def cadre():
    L = []; en = []
    for c in S_CH: en += [c - .545, c - .53, c + .53, c + .545]                                                              # entailles ou passent les bras
    s = pas_s(pas=3.2, plus=en); h = ch(s); P0 = habit(s)[:, 0]; D0 = -.10 - 1.13 * h; bas = (s > BAS[0] + TOUR); ent = np.any([np.abs(s - c) < .535 for c in S_CH], 0); n = len(s); PR = np.zeros((n, 7, 2)); ha = np.where(ent, -.72, -.056)
    P0 = np.where(bas[:, None], (.06, -.62), P0)
    for i, (e, d) in enumerate(((.03, ha), (.025, np.minimum(D0, ha - .01)), (-.005, D0 - .44), (P0[:, 0] + .012, P0[:, 1] - .07), (P0[:, 0] + .07, P0[:, 1] - .07), (.09, D0 - .44), (.09, ha))): PR[:, i, 0] = e; PR[:, i, 1] = d
    p = file_(s, PR, "gris_boitier", True)
    for c, (a, b) in zip(S_CH, ((1.30, 1.95), (1.55, 1.35))):                                                               # ferrure usinee de chaque charniere, plaquee sur la paroi : son bord fait un petit relief [M] n330kt_XF
        z = np.array([c - a, c - .56, c - .545, c + .545, c + .56, c + b]); z = np.sort(np.r_[z, (c - a + c - .56) / 2, (c + b + c + .56) / 2]); e2 = np.abs(z - c) < .55; u = np.where(e2, -.735, -.066); PR = np.zeros((len(z), 4, 2)); fo = -.80 - .02 * np.arange(len(z))
        for i, (e, d) in enumerate(((.045, u), (.002, u), (.002, fo), (.045, fo))): PR[:, i, 0] = e; PR[:, i, 1] = d
        p = p + file_(z, PR, "gris_boitier")
    for c in S_RECEPT:                                                                                                      # fond visible derriere les receptacles
        z = np.linspace(c - 1.6, c + 1.6, 4); p = p + file_(z, [(.10, -.84), (.10, -2.95), (.15, -2.95), (.15, -.84)], "gris_boitier")
    r = .075; riv = revolution([(-.012, r), (.022, r * .92), (.045, r * .55), (.052, 0)], 6, "gris_boitier", seuil=80); M = []
    for s0, s1 in ((47.5, 57.2), (80.2, 90.2), (93.6, 118.6)):
        z = np.arange(s0, s1, .97); q = habit(z)[:, 0]; l = -.10 - 1.13 * ch(z) - .44; m = np.stack([(q[:, 0] + .012 - .005) / 2, (q[:, 1] - .07 + l) / 2 + .02], 1); M += [rep_chant(v, d, e)[:4, :4] @ rot("X", 180) for v, (e, d) in zip(z, m)]
    L.append(dict(p=p + T.seme(riv, M), nom="PP_CADRE", os_=FU, atlas="D", densite=.9, ouvert=1, eclate=(3, 0, 0), ref="[M] [P]", libelle="Encadrement de la porte : paroi de la baie peinte en gris ardoise, ferrures des charnières et bande de rivets à tête ronde au pas de 25 mm"))
    s = pas_s(pas=3.2); h = ch(s); D0 = -.10 - 1.13 * h; k = np.where((s > BAS[0] + TOUR - 1), .62, 1.0); PR = np.zeros((len(s), 9, 2))
    for i, (e, d) in enumerate(((.05, 0), (-.11, -.03), (-.02, -.125), (-.11, -.185), (-.02, -.28), (-.11, -.335), (-.07, -.40), (-.02, -.45), (.05, -.45))): PR[:, i, 0] = np.where(e < 0, e * k, e); PR[:, i, 1] = D0 + d
    L.append(dict(p=X.lisse(file_(s, PR, "joint_caoutchouc", True), 50), nom="PP_CADRE_JOINT", os_=FU, atlas="D", densite=.9, eclate=(5, 0, 0), ref="[M] [P]", libelle="Joint noir à trois lèvres, sur tout le tour de la baie ; il passe derrière les charnières"))
    return L


def habillage():
    """Habillage des montants : clair en haut, gris ardoise en bas, puis fond sombre jusqu'a la garniture basse de la cabine."""
    L = []; s_ar, s_av = s_y(Y_CLAIR_AR, True), s_y(Y_CLAIR_AV, False); cl, gr, fo = Piece(), Piece(), Piece(); dz = DEMI_REC

    def bande(a, b, fin, pas=2.6): s = pas_s(a, b, pas=pas); return file_(s, retour(habit(s), K.point(au(s)[0])[:, 1]), fin)
    for a, b in ((s_ar, S_RECEPT[0] - dz), (S_RECEPT[0] + dz, S_RECEPT[1] - dz), (S_RECEPT[1] + dz, s_av)): cl = cl + bande(a, b, "garniture_claire")
    for a, b in ((S0, s_ar - .03), (s_av + .03, TOUR + BAS[0])): gr = gr + bande(a, b, "gris_boitier", 3.0)
    L.append(dict(p=X.lisse(cl, 45), nom="PP_HABILLAGE_CLAIR", os_=FU, atlas="C", densite=.9, eclate=(-6, 0, 0), ref="[M] [P]", libelle="Habillage clair des montants et du haut de la baie, interrompu au droit des deux gâches"))
    yh = F.Y_TABLETTE + .15; xi = F.X_BAS
    for a, b in ((S0, s_y(yh, True)), (s_y(yh, False), TOUR + BAS[0])):
        s = pas_s(a, b, pas=3.4); q, w, _ = au(s); P = K.point(q); D = K.point(q + .1 * w) - P; D[:, 0] = 0; D /= np.linalg.norm(D, axis=1, keepdims=True); p6 = habit(s)[:, 6]; e0 = p6[:, 0] + .13; A = K.point(q + e0[:, None] * w, p6[:, 1] + .22); V = []
        for de, x in ((0, None), (0, xi - .15), (1.15, xi - .15), (1.15, xi - .01), (.10, xi - .01), (.10, None)):
            v = A + D * ((1.15 - e0) if de == 1.15 else np.full(len(s), de))[:, None]; v[:, 0] = A[:, 0] if x is None else x; V.append(v)
        fo = fo + coque(np.stack(V, 1), "garniture_noire")
    L.append(dict(p=X.lisse(gr + fo, 45), nom="PP_HABILLAGE_GRIS", os_=FU, atlas="C", densite=.8, eclate=(-6, 0, 0), ref="[M] [P] ; joue sombre [E]", libelle="Habillage gris ardoise du bas des deux montants, et joue sombre jusqu'à la garniture basse de la cabine"))
    return L


def seuil():
    """Seuil plat, tole nue, qui recoit le marchepied ; bord releve sous le joint, nez vers la cabine."""
    s = np.linspace(TOUR + BAS[0] - .22, TOUR + BAS[1] + .22, 22); q, w, _ = au(s, .02); P = K.point(q, -.30); a = P[:, 2]; xe = P[:, 0]; n = len(a); y = Y_SEUIL; V = []
    for x, z in ((xe, y), (X_SEUIL + .06, y), (X_SEUIL, y - .06), (X_SEUIL, y - .34), (X_SEUIL + .06, y - .34), (X_SEUIL + .06, y - .10), (xe, y - .05)): V.append(np.stack([np.broadcast_to(x, n), np.full(n, z), a], 1))
    p = coque(np.stack(V, 1), "alu_brosse"); V = []
    for x, z in ((X_SEUIL - .01, y - .12), (F.X_BAS - .15, y - .12), (F.X_BAS - .15, y - .95), (F.X_BAS - .01, y - .95), (F.X_BAS - .01, y - .20), (X_SEUIL - .01, y - .20)): V.append(np.stack([np.full(n, x), np.full(n, z), a], 1))
    p = p + coque(np.stack(V, 1), "gris_boitier"); return [dict(p=p, nom="PP_SEUIL", os_=FU, atlas="D", densite=1.0, eclate=(2, -6, 0), ref="[R] [M]", libelle="Seuil plat de la porte pilote, en tôle nue, sur lequel est posé le marchepied")]

# ================================================================== charnieres : deux bras en col de cygne
def _arc(r, a0, a1, n): t = np.linspace(a0, a1, n) * RAD; return [(r * math.cos(v), r * math.sin(v)) for v in t]


def unis(O):
    """reunit des objets Blender (toles) dans le premier"""
    import bpy
    for q in O:
        if not q.users_collection: bpy.context.scene.collection.objects.link(q)
    with bpy.context.temp_override(active_object=O[0], object=O[0], selected_objects=O, selected_editable_objects=O): bpy.ops.object.join()
    return O[0]


def charnieres():
    """Plan (p, z) d'une charniere : p vers l'arriere, z dehors, l'axe en (0, 0). Bras verifie en rotation par travail/porte_pilote/outils/bras2d.py : il sort de sa poche sans toucher la peau.
    Le bras passe au-dessus de la bande de tole qui separe la poche de la baie, redescend dans la fente de la porte, et s'ancre dans le caisson."""
    br, po, tr = Piece(), Piece(), []; L = []; plaques = []
    for nom, p0, corps, ens, lang in (("HAUTE", -.90, _arc(.40, 95, 262, 9) + [(.28, -.33), (.62, -.23), (1.16, -.03), (1.18, .01), (1.18, .43)], (.66, -.16, 20.0), 1.515), ("BASSE", -1.36, [(-.56, .715), (-.56, .50)] + _arc(.40, 165, 262, 7) + [(.28, -.32), (.62, -.13), (1.03, .23), (1.05, .28), (1.05, .715)], (.60, -.06, 41.0), 1.406)):
        M = charn(nom); z0 = z_peau(M, .6, 0.0); k = (z_peau(M, .6, .5) - z_peau(M, .6, -.5)); B = np.eye(4); B[:3, 0], B[:3, 1], B[:3, 2], B[:3, 3] = M[:3, 0], M[:3, 2], -(M[:3, 1] + k * M[:3, 2]), M[:3, 3] + (z0 - (.469 if nom == "HAUTE" else .753)) * M[:3, 2]; zs = .469 if nom == "HAUTE" else .753
        br = br + X.bloc(corps[::-1], -.49, .49, .05, "peinture_noire", bas=.05).T(B)                                    # corps
        c, zf, an = ens; I = B @ tra(c, zf, 0) @ rot("Z", an) @ rot("X", 90); br = br + X.bloc(X.rect(1.02, .94, .10), -.02, .085, .02, "peinture_noire", trous=[stade(.70, .42, n=8)]).T(I)       # face interieure evidee
        g, d = lang, zs; ha = (lambda z: math.sqrt((g + .008) ** 2 + d ** 2 - z * z) if (g + .008) ** 2 + d ** 2 > z * z else g)              # face avant de la languette : a la distance de l'arete de tole ou rien ne touche
        pr = [(1.10, d + .014), (1.10, d + .030), (g + .063, d + .030), (g + .063, d - .064), (g + .44, d - .064), (g + .44, d - .34), (ha(d - .34) + .004, d - .34), (ha(d - .18), d - .18), (ha(d - .06), d - .06), (g + .008, d + .014)]; br = br + extrusion(pr, -.47, .47, fin="peinture_noire").T(B)
        # plaque peinte affleurante : elle ferme la poche, sauf un vide noir a l'avant
        x0 = -.25 if nom == "HAUTE" else -.72; Q = X.rect(1.50 - x0 - (.10 if nom == "BASSE" else 0), .97, .10, cx=(x0 + 1.50 - (.10 if nom == "BASSE" else 0)) / 2); q = np.array([(M @ [x, y, z_peau(M, .6, 0) + k * y, 1])[:3] for x, y in Q]); plaques.append((nom, K.de_points(q)))
        # poche : fond et cotes, ouverte vers la baie par l'entaille de la paroi
        f = [(p0 - .04, d - .058), (p0 - .04, -.30), (-.70, -.55), (.35, -.55), (1.05, d - .75), (g + .02, d - .705)] if nom == "HAUTE" else [(p0 - .04, d - .058), (p0 - .04, -.70), (-1.0, -1.10), (-.10, -1.10), (.45, -.62), (1.0, d - .75), (g + .02, d - .705)]
        f = np.array(f); ce = np.array([.1, .1])

        def hors(k):                                                                 # la ligne du fond, repoussee de k vers le dehors de la poche
            r = []
            for i in range(len(f)):
                v = _n(f[min(i + 1, len(f) - 1)] - f[max(i - 1, 0)]); q = f[i] + k * np.array([v[1], -v[0]]); r.append(q if np.linalg.norm(q - ce) > np.linalg.norm(f[i] - ce) else 2 * f[i] - q)
            r = np.array(r); r[0, 1] = f[0, 1]; return r
        po = po + extrusion(list(map(tuple, f)) + list(map(tuple, hors(.06)[::-1])), -.585, .585, fin="noir_mat").T(B); h = hors(.03); h[0, 1] = d - .062
        for z in (-.62, .55): po = po + extrusion([tuple(v) for v in h] + [(h[-1][0], d - .062)], z, z + .07, fin="noir_mat").T(B)
        po = po + tige(-.56, .56, .15, 16, "acier_poli", .03).T(B)
        tr += [(a, y) for y, a in TR.CHARNIERES[nom][3]]
    v = T.vis_fraisee(.31, "visserie"); po2 = T.seme(v, [m @ rot("Z", 23.0 * i) for i, m in enumerate(rep_peau(ay(tr)))])
    L.append(dict(p=br, nom="PP_BRAS", os_=PP, atlas="D", densite=1.1, eclate=(10, 0, 6), ref="[M] [P]", libelle="Bras de charnière en col de cygne, noirs, face intérieure évidée"))
    o = [T.tole("PP_BRAS_PLAQUE_" + nom, K, q, d0=.012, d1=.045, maille=(1.2, 2.0), biseau=.015, fin="fuselage_ext", fin_dos="peinture_noire", fin_chant="fuselage_ext", bord=(1.0, 1.6)) for nom, q in plaques]
    L.append(dict(p=unis(o), nom="PP_BRAS_PLAQUES", os_=PP, atlas="D", densite=1.3, eclate=(16, 0, 6), ref="[M] hf_pilote", libelle="Plaques peintes des deux bras de charnière, qui ferment leurs poches"))
    L.append(dict(p=po, nom="PP_POCHES", os_=FU, atlas="D", densite=.8, eclate=(-4, 0, 6), ref="[E] [M]", libelle="Poches des charnières sous la peau, avec leur axe"))
    L.append(dict(p=po2, nom="PP_POCHES_VIS", os_=FU, atlas="D", densite=1.3, niv=1, ouvert=1, eclate=(14, 0, 8), ref="[M] hf_pilote", libelle="Huit vis cruciformes des ferrures de charnière"))
    return L

# ================================================================== poignee exterieure, serrure [M] planche 087 du manuel et hf_pilote
LEV_L, LEV_H, LEV_R = 5.50, 1.04, .61                                                # longueur du levier depuis son axe, hauteur, rayon du bout rond


def contour_levier(j=0.0, x1=None):
    """contour du levier exterieur dans son repere (X vers le bout, Y vers le bas), agrandi de j"""
    r, h, l = LEV_R + j, LEV_H / 2 + j, (LEV_L if x1 is None else x1) + j; a0 = math.degrees(math.asin(h / r)); a = np.linspace(180 - a0, 180 + a0, 5); a = np.linspace(a0, 360 - a0, 17); P = [(r * math.cos(v * RAD), r * math.sin(v * RAD)) for v in a]; c = .07 + j
    return P + [(l - c, -h), (l - .3 * c, -h + .3 * c), (l, -h + c), (l, h - c), (l - .3 * c, h - .3 * c), (l - c, h)]


def poignee():
    L = []; M = M_POI; Z = rep_poignee(); st = stade(STADE[0] - .04, STADE[1] - .04, cx=CX_POI); tr = contour_levier(.055)
    pla = T.tole("PP_POIGNEE_CUVETTE", K, plat(M, st), trous=[plat(M, tr)], d0=-.05, d1=-.006, maille=(1.0, 1.6), biseau=.012, fin="alu_poli_ext", fin_dos="alu_poli_ext", fin_chant="alu_poli_ext", bord=(.6, 1.2))
    L.append(dict(p=pla, nom="PP_POIGNEE_CUVETTE", os_=PP, atlas="D", densite=1.6, eclate=(17, 0, 0), ref="[O] planche 087 [M] hf_pilote", libelle="Cuvette polie de la poignée extérieure, découpée autour du levier"))
    # boite du mecanisme sous la platine : bride, parois, fond, palier de l'axe
    c2 = contour_levier(.075); c3 = contour_levier(.115); b = extrusion(stade(STADE[0] + .30, STADE[1] + .30, cx=CX_POI), -.115, -.075, trous=[c2], fin="peinture_noire") + extrusion(c3, -.70, -.095, trous=[c2], fin="noir_mat") + extrusion(c3, -.74, -.68, fin="noir_mat") + tige(-.69, -.42, .30, 18, "acier_phosphate", .03)
    # serrure : bague chromee, barillet de bronze, fente de la cle, couvercle de poussiere
    s = revolution([(-.09, .27), (-.004, .3025), (.012, .295), (.018, .275), (.012, .245), (-.012, .236)], 28, "chrome", ferme=True) + revolution([(-.09, 0), (-.09, .22), (-.012, .232), (.004, .222), (.004, .0)], 24, "bronze") + X.bloc(X.rect(.20, .046, .02), .0045, .010, .003, "fond_vis") + X.bloc(X.rect(.05, .10, .02, cx=-.065), .0045, .0095, .003, "fond_vis")
    L.append(dict(p=(b + s.T(tra(CX_POI + STADE[0] / 2 - .94, 0, -.004) @ rot("Z", 90))).T(M), nom="PP_POIGNEE_BOITE", os_=PP, atlas="D", densite=1.2, eclate=(13, 0, 0), ref="[O] planche 087 [M]", libelle="Boîte du mécanisme de la poignée extérieure et serrure à clé"))
    # levier affleurant : plaque a bout rond, trait pres du bout, nervure dessous
    z0, z1 = -.245, -.008; xt = LEV_L - .38; a = X.bloc([p for p in contour_levier(0, xt - .012) if True], z0, z1, .022, "alu_poli_ext", bas=.03); e = X.bloc(X.rect(LEV_L - xt - .012, LEV_H, .05, cx=(LEV_L + xt + .012) / 2, pas=30), z0, z1, .022, "alu_poli_ext", bas=.03); n = X.bloc(X.rect(4.42, .66, .10, cx=3.19), -.345, -.20, .01, "alu_poli_ext", bas=.05)
    n = n + X.bloc(X.rect(.26, .90, .02, cx=xt), -.215, -.05, .005, "peinture_noire") + tige(-.40, -.22, .20, 16, "acier_poli", .02)
    L.append(dict(p=(a + e + n).T(Z), nom="PP_LEVIER_EXT", os_="PP_LEVIER_EXT", atlas="D", densite=1.6, eclate=(22, 0, 0), ref="[O] planche 087 [M] hf_pilote", libelle="Levier extérieur affleurant : on appuie sur PUSH, le bout sort, puis on le tourne vers le bas"))
    # reperes : PUSH se lit de bas en haut au bout avant ; fleche et lettres noires, sans fond, derriere la cuvette [M] hf_pilote
    o = (Z @ [-.06, 0, 0, 1])[:3]; DECORS.append(dict(nom="pp_push", sur="PP_LEVIER_EXT", o=tuple(o), n=tuple(Z[:3, 2]), x=tuple(-Z[:3, 1]), l=DE.TAILLES["pp_push"][0], h=DE.TAILLES["pp_push"][1], forme="rect", libelle="Marquage PUSH gravé sur le bout avant du levier", ref="[O] planche 087"))
    o = (Z @ [CX_POI + STADE[0] / 2 + .72, -.20, 0, 1])[:3]; DECORS.append(dict(nom="pp_turn_to_open", sur="PP_PEAU", o=tuple(o), n=tuple(Z[:3, 2]), x=tuple(Z[:3, 0]), l=DE.TAILLES["pp_turn_to_open"][0], h=DE.TAILLES["pp_turn_to_open"][1], forme="rect", libelle="Autocollant TURN TO OPEN, flèche vers le bas", ref="[M] hf_pilote, planche 087"))
    return L


# ================================================================== levier et bouton interieurs [M] poignee_porte_pilote (gros plan), t980_pilote_z, hls_vyb, n964bl_46_pilote, planche 088
LI_L, LI_R, LI_B = 5.98, .66, .53                                                    # entraxe des deux bouts ronds du levier interieur, rayon du cote de l'axe, rayon du bout


def rep_int(o):
    """repere d'une commande interieure : X vers l'avant, Y vers le haut, Z vers la cabine"""
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = (0, 0, 1), (0, 1, 0), (-1, 0, 0), o; return M


def olive(x1, r1, x2, r2, n):
    """contour convexe de deux cercles poses sur l'axe X, n points par bout, pris aux memes directions quelle que soit la taille"""
    f = math.acos(np.clip((r1 - r2) / max(x2 - x1, 1e-6), -1, 1)); a, b = np.linspace(-f, f, n), np.linspace(f, 2 * math.pi - f, n); return np.r_[np.stack([x2 + r2 * np.cos(a), r2 * np.sin(a)], 1), np.stack([x1 + r1 * np.cos(b), r1 * np.sin(b)], 1)]


def ourlet(x, r, sens, ang, haut, m=13):
    """bout chrome du levier : la tranche polie y descend plus bas que le long des cotes, jusqu'a une limite courbe ; haut(t) : descente a l'angle t (degres) compte depuis l'axe"""
    V = []
    for v in np.linspace(-ang, ang, m): c, s, h = sens * math.cos(v * RAD), math.sin(v * RAD), haut(abs(v)); V.append([(x + q * c, q * s, z) for q, z in ((r, .02), (r, -h), (r - .07, -h), (r - .07, .02))])
    return coque(np.array(V), "chrome")


def levier_int():
    """lame plate a bouts ronds, plus large vers l'axe : face et tranche chromees ; corps noir en retrait derriere elle, qui s'evase en un socle rond pose sur la paroi"""
    L = []; M = rep_int(MV.INT); zm = MV.INT[0] - x_fond(MV.INT[2]); l, r, b = LI_L, LI_R, LI_B; ep = lambda x: .46 - .037 * x                    # zm : hauteur de la paroi, derriere le levier ; ep : epaisseur du corps noir
    p = X.bloc(olive(0, r, l, b, 17), 0, .17, .045, "chrome"); o1, o2 = olive(0, r - .035, l, b - .035, 12), olive(0, r - .08, l, b - .08, 12); p = p + coque(np.array([np.c_[o2, -ep(o2[:, 0])], np.c_[o1, .045 - ep(o1[:, 0])], np.c_[o1, np.full(24, .02)]]), "plastique_noir")
    p = p + ourlet(0, r - .003, -1, 78, lambda v: .005 + .235 * math.sqrt(max(1 - (v / 78) ** 2, 0))) + ourlet(l, b - .003, 1, 80, lambda v: .005 + .245 * min(1.0, (80 - v) / 42) ** .7)
    S_ = [(-.36, .575, 1.95), (-.475, .60, 1.62), (-.55, .635, 1.34), (-.63, .685, 1.12), (-.72, .75, .98), (-.81, .82, .91), (-.90, .87, .885), (zm - .13, .88, .88)]; t = np.arange(28) * 2 * math.pi / 28          # socle : (z, rayon, avancee sous la lame)
    p = p + coque(np.array([np.stack([np.where(np.cos(t) > 0, xf, R_) * np.cos(t), R_ * np.sin(t), np.full(28, z)], 1) for z, R_, xf in S_]), "plastique_noir")
    L.append(dict(p=p.T(M @ rot("Z", MV.INT_REPOS)), nom="PP_LEVIER_INT", os_="PP_LEVIER_INT", atlas="C", densite=1.6, eclate=(-16, 0, 0), ref="[P] poignee_porte_pilote [M] t980_pilote_z, hls_vyb", libelle="Levier intérieur : lame chromée polie sur un corps noir ; on le tire et on le monte pour ouvrir la porte"))
    b = revolution([(-.115, 0), (-.115, .55), (-.10, .565), (-.03, .565), (-.008, .55), (0, .515), (-.012, .45), (-.03, .36), (-.03, 0)], 28, "plastique_noir")
    L.append(dict(p=b.T(rep_int(MV.BOUTON)), nom="PP_BOUTON", os_="PP_BOUTON", atlas="C", densite=1.4, eclate=(-18, 0, 0), ref="[M] hls_vyb, n330kt_ml_pil", libelle="Bouton de déverrouillage : on le tient enfoncé pour pouvoir bouger le levier"))
    zb = MV.BOUTON[0] - x_fond(MV.BOUTON[2]); q = revolution([(zb - .10, .60), (zb - .10, 1.035), (zb + .010, 1.03), (zb + .05, .975), (zb + .12, .90), (zb + .175, .83), (zb + .19, .765), (zb + .175, .71), (zb + .13, .655), (zb + .075, .605)], 32, "garniture_noire", ferme=True, seuil=60)
    L.append(dict(p=q.T(rep_int(MV.BOUTON)), nom="PP_BAGUE_BOUTON", os_=PP, atlas="C", densite=1.2, eclate=(-14, 0, 0), ref="[P] poignee_porte_pilote [M] hls_vyb, n330kt_ml_pil", libelle="Cuvette moulée autour du bouton de déverrouillage"))
    return L

# ================================================================== phare de givre, encastre dans la porte, dirige vers l'arriere et l'aile [M] icelight, hf_pilote
def phare():
    L = []; w, h = PHARE_L; ra = .30; ct = lambda j: X.rect(w + 2 * j, h + 2 * j, ra + j, pas=22.5)
    p = extrusion(ct(.16), -.115, -.072, trous=[ct(-.03)], fin="phare_fond") + extrusion(ct(.02), -1.12, -.10, trous=[ct(-.03)], fin="phare_fond") + extrusion(ct(.02), -1.17, -1.10, fin="phare_fond")          # bride sous la peau, parois, fond
    p = p + extrusion(ct(-.022), -.105, -.066, trous=[ct(-.10)], fin="joint_noir")                                                                    # portee du verre
    op = [((.41, .23), .30), ((.74, .58), .30), ((.17, .73), .24)]; di = []                                                                           # trois optiques : centre en fraction de la fenetre vue de dehors (nez a gauche), rayon
    for (fx, fy), r in op:
        cx, cy = -(fx - .5) * w, (fy - .5) * h; T_ = tra(cx, cy, 0)
        p = p + revolution([(-1.105, 0), (-1.105, r * .70), (-.24, r + .035), (-.195, r + .03), (-.215, r), (-.46, r * .72), (-.80, r * .33), (-.83, 0)], 20, "phare_optique", fins=["phare_corps", "phare_corps", "phare_corps", "phare_corps", "phare_optique", "phare_optique", "phare_corps"]).T(T_)
        di.append(revolution([(-.796, 0), (-.80, r * .16), (-.815, r * .27), (-.84, r * .27), (-.84, 0)], 12, "diode_blanche").T(T_))
    for x, y, r in ((.30, .10, .055), (-.02, -.16, .05), (.06, .30, .05), (.42, -.42, .06), (-.44, .48, .05), (.38, .52, .05)): p = p + revolution([(-1.105, 0), (-1.105, r * 1.4), (-.95, r * 1.2), (-.80, r * .9), (-.78, 0)], 7, "phare_corps").T(tra(x, y, 0))
    L.append(dict(p=p.T(M_PH), nom="PP_PHARE", os_=PP, atlas="D", densite=1.4, eclate=(14, 0, 0), ref="[M] icelight, hf_pilote", libelle="Phare de givre de la porte : boîtier encastré et trois optiques dirigées vers l'aile"))
    L.append(dict(p=X.bloc(ct(-.018), -.062, -.004, .012, "verre_feu", bas=.008).T(M_PH), nom="PP_PHARE_VERRE", os_=PP, atlas="V", densite=1.0, eclate=(18, 0, 0), ref="[M] icelight", libelle="Glace affleurante du phare de givre"))
    L.append(dict(p=somme(di).T(M_PH), nom="PP_PHARE_DIODES", os_=PP, atlas="L", densite=1.0, eclate=(15, 0, 0), ref="[M] icelight", libelle="Diodes du phare de givre"))
    v = T.vis_fraisee(.25, "vis_peinte"); q = [K.de_points((M_PH @ [sx * (w / 2 + .17), sy * (h / 2 + .10), 0, 1])[None, :3])[0] for sx in (-1, 1) for sy in (-1, 1)]
    L.append(dict(p=T.seme(v, [m @ rot("Z", 31.0 * i) for i, m in enumerate(rep_peau(np.array(q)))]), nom="PP_PHARE_VIS", os_=PP, atlas="D", densite=1.3, niv=1, ouvert=1, eclate=(19, 0, 0), ref="[M] icelight", libelle="Quatre vis cruciformes peintes autour du phare de givre"))
    FEUX.append(dict(nom="FEU_GIVRE", genre="givre", p=tuple(PHARE_H), dir=(.75, -.1, -.65), piece="PP_PHARE_DIODES")); return L

# ================================================================== relief de la porte : (x, y, a) -> u, a, d, e, w, bases et pentes du chant, profondeur de la face vue
def tps(Q, z, P, lisse=.004):
    """surface lisse (plaque mince) par des points : Q (n, 2), z (n,), evaluee en P (m, 2)."""
    Q = np.asarray(Q, float); z = np.asarray(z, float); n = len(Q); U = lambda r2: np.where(r2 > 1e-12, .5 * r2 * np.log(np.maximum(r2, 1e-12)), 0.0); c, s = Q.mean(0), Q.std()
    q = (Q - c) / s; A = np.zeros((n + 3, n + 3)); A[:n, :n] = U(((q[:, None] - q) ** 2).sum(2)) + lisse * np.eye(n); A[:n, n] = 1; A[:n, n + 1:] = q; A[n:, :n] = A[:n, n:].T; k = np.linalg.solve(A, np.r_[z, 0, 0, 0]); out = np.empty(len(P))
    for i in range(0, len(P), 40000):
        p = (P[i:i + 40000] - c) / s; out[i:i + 40000] = U(((p[:, None] - q) ** 2).sum(2)) @ k[:n] + k[n] + p @ k[n + 1:]
    return out


# Face vue de la garniture. Le chant suit a peu pres la direction ou part la porte quand elle s'ouvre : horizontal en haut et en bas, penche vers l'avant en haut de l'arriere [M] cretes relevees sur t980_pilote_z et n330kt_ml_pil
FACE_S = [(39.5, -1.95, -3.35), (37.0, -1.87, -3.45), (34.4, -1.60, -3.72), (32.0, -1.35, -4.1), (30.0, -1.20, -4.5), (27.0, -.90, -4.95), (20.0, -.45, -5.1), (16.0, -.30, -5.2), (11.5, 0.0, -5.3), (42.8, -2.0, -3.3), (46.0, -2.05, -3.4), (50.0, -2.05, -3.4), (56.6, -2.0, -3.42), (59.3, -1.5, -3.5),
          (60.8, -.9, -3.55), (62.2, .9, -3.65), (64.5, 1.40, -3.72), (66.0, 1.45, -3.84), (67.6, 1.47, -3.95), (69.0, 1.30, -3.96), (70.2, .95, -3.88), (71.2, .57, -3.80), (72.6, .15, -3.73), (75.0, -.27, -3.64), (77.5, -.34, -3.58), (80.0, -.40, -3.54), (85.0, -.48, -3.50), (90.0, -.58, -3.48), (93.0, -.62, -3.44), (94.5, -.80, -3.40), (96.5, -1.08, -3.36), (98.8, -1.26, -3.52), (100.0, -1.19, -3.79), (101.4, -1.17, -4.08), (102.4, -1.13, -4.31), (103.2, -1.12, -4.46), (104.4, -1.10, -4.60),
          (106.2, -1.54, -5.01), (107.0, -1.52, -5.05), (108.0, -1.40, -4.99), (109.8, -1.35, -5.04), (110.8, -1.28, -5.05), (111.4, -1.32, -5.01)]      # crete : (s, e, d)
FACE_H = [(23.24, 10.5, -135.26), (20.95, -2.47, -135.9), (20.6, -4.5, -133.0), (20.45, -7.0, -130.0), (20.24, -10.27, -125.74), (20.5, -4.0, -127.0), (20.5, 0.0, -126.5), (20.9, 2.5, -131.0), (20.75, 1.0, -119.0), (20.6, -8.0, -119.0)]
FACE_D = [(-131.0, 9.9, -2.86), (-127.0, 9.1, -3.2), (-121.9, 8.45, -3.55), (-118.3, 8.0, -3.85), (-131.0, 11.8, -2.89), (-134.0, 12.2, -2.87), (-126.0, 10.7, -3.1), (-121.7, 9.8, -3.5), (-140.0, 11.0, -2.98), (-137.5, 13.2, -2.92), (-138.0, 26.4, -3.45), (-129.0, 21.9, -3.45), (-121.2, 16.33, -3.27), (-119.4, 14.6, -3.32)]                      # (a, y, d)
BASE_C = [(0.0, -1.06), (36.0, -1.03), (41.0, -.80), (72.0, -.80), (76.0, -.80), (82.0, -.77), (88.2, -.77), (89.5, -.80), (91.4, -.83), (92.5, -.44), (93.7, -.42), (94.3, -.62), (95.0, -.94), (96.0, -1.13), (97.2, -1.23), (99.2, -1.28), (100.2, -1.38), (102.2, -1.53), (102.8, -1.51), (103.8, -1.24), (105.0, -.95), (106.2, -.88), (109.0, -.88), (TOUR, -1.06)]                    # retrait du chant de la partie claire, a .77 in sous la peau (1.82 derriere les charnieres)
BASE_F = [(0.0, -1.33), (.6, -1.32), (1.6, -1.18), (2.8, -.92), (3.7, -.74), (4.5, -.64), (7.0, -.60), (9.5, -.70), (11.3, -.83), (13.0, -.84), (16.0, -.80), (50.0, -.80), (100.0, -1.6), (106.0, -1.85), (112.0, -1.84), (114.0, -1.56), (116.0, -1.40), (117.5, -1.28), (119.0, -1.27), (TOUR, -1.33)]                          # partie foncee
PENTE_C = [(0.0, .25), (40.0, .43), (41.0, .45), (55.5, .45), (57.4, .37), (59.2, .26), (60.3, .11), (61.0, -.13), (61.4, -.42), (61.9, -.75), (62.5, -.95), (63.2, -1.04), (64.2, -1.05), (66.0, -1.11), (68.2, -1.17), (69.6, -1.11), (70.7, -.96), (71.7, -.67), (72.4, -.545), (73.0, -.44), (74.9, -.22), (76.0, -.15), (78.0, -.11), (80.0, -.09), (85.0, -.05), (91.0, -.05), (94.5, -.03), (96.0, -.02), (98.8, .0), (100.0, -.05), (102.4, -.115), (103.8, -.055), (105.0, .03), (106.5, .08), (109.0, .08), (TOUR, .25)]      # retrait en plus par pouce de profondeur
PENTE_F = [(0.0, -.11), (1.5, -.08), (3.5, -.10), (5.0, -.16), (6.0, -.18), (8.5, -.11), (10.3, -.09), (12.0, -.10), (16.0, -.10), (20.0, -.08), (23.0, -.04), (27.0, .02), (30.0, .11), (32.0, .16), (34.4, .27), (37.0, .39), (40.0, .45), (45.0, .45), (50.0, .43), (100.0, -.05), (106.0, -.12), (108.0, -.15), (111.4, -.16), (113.5, -.12), (117.0, -.11), (TOUR, -.11)]
# paroi de l'embrasure de la glace : (abscisse sur le contour de la glace, ecart w de la levre a 1,38 in sous la peau, ecart w de la crete a 3,30 in) ; elle habille l'encadrement interieur de la glace et le recouvre partout de quelques centiemes [M] aretes croisees entre t980_pilote_z et n330kt_ml_pil
LEVRE = [(0.0, -.74, .49), (.7, -.60, .85), (1.4, -.50, 1.12), (2.1, -.38, 1.12), (2.8, -.31, 1.12), (18.2, -.30, 1.12), (19.6, -.34, 1.12), (21.0, -.35, 1.12), (22.4, -.52, 1.12), (23.1, -.92, 1.10), (23.8, -1.30, 1.06), (25.2, -1.38, .90), (26.6, -1.38, .87), (33.6, -1.38, .87), (35.0, -1.50, .91), (36.4, -1.45, 1.10), (37.1, -1.12, 1.14), (37.8, -.82, 1.18), (39.2, -.67, 1.18), (40.6, -.51, 1.18), (42.0, -.50, 1.18), (43.4, -.42, 1.19), (44.8, -.28, 1.19), (47.6, -.25, 1.17), (49.0, -.23, 1.14), (50.4, -.22, 1.10), (51.8, -.22, 1.04),
         (53.2, -.21, .96), (54.6, -.21, .87), (56.0, -.21, .77), (57.4, -.22, .70), (58.8, -.22, .63), (60.2, -.22, .57), (61.6, -.23, .53), (63.0, -.26, .49), (63.7, -.30, .46), (64.4, -.42, .44), (65.1, -.70, .42), (65.8, -.95, .40), (66.5, -1.05, .40), (67.2, -1.02, .40), (67.8, -.90, .43)]
CV0 = T.serre(V0, .15, .15); LV0 = T.longueur(CV0); TV0 = float(LV0[-1])


def paroi_v(s):
    """paroi de l'embrasure a l'abscisse s du contour de la glace : ecart w a 2,6 in sous la peau, evasement par pouce de profondeur"""
    t = np.array(LEVRE); l, c = (np.interp(s, t[:, 0], t[:, k], period=TV0) for k in (1, 2)); p = (c - l) / 1.92; return l + 1.22 * p, p


def flou(g, k):
    """lissage d'une carte (n, m) : moyenne glissante passee trois fois sur 2 k + 1 points"""
    for _ in range(3):
        for ax in (0, 1): c = np.cumsum(np.pad(g, [(k + 1, k) if i == ax else (0, 0) for i in (0, 1)], mode="edge"), axis=ax); n = g.shape[ax]; g = (np.take(c, np.arange(n) + 2 * k + 1, ax) - np.take(c, np.arange(n), ax)) / (2 * k + 1)
    return g


class Relief:
    """Tables : 2D sur la peau au pas de .125 in, puis 3D dans H au pas de .25 in, lues par interpolation lineaire. Une lecture coute huit prises, quel que soit le champ."""
    CH = ("u", "a", "d", "e", "w", "ec", "ef", "pc", "pf", "pw", "D", "db", "wi", "li"); NC = 14

    def __init__(self):
        self.u = np.arange(-20.0, 28.01, .125); self.a = np.arange(-150.0, -111.4, .125); U_, A_ = np.meshgrid(self.u, self.a, indexing="ij"); G = np.stack([U_.ravel(), A_.ravel()], 1); f = U_.shape; self.f = f
        self.cle = np.concatenate([np.array(t, float).ravel() for t in (FACE_S, FACE_H, FACE_D, BASE_C, BASE_F, PENTE_C, PENTE_F, LEVRE, TRANS, D_BRIDE)] + [K.point(C0).ravel(), V0.ravel(), [PROF, 18]])
        self.o = np.array([14.0, -15.0, -149.0]); self.n = np.array([55, 187, 147]); h = self.h = .25; cache = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(F.__file__))), "travail", "porte_pilote", "relief.npz")
        garde = os.environ.get("PP_CACHE") == "1"                                     # pour les essais seulement : table gardee dans le dossier de travail (70 Mo), refaite si une cote a change
        if garde and os.path.exists(cache):
            try:
                with np.load(cache) as z:
                    if len(z["cle"]) == len(self.cle) and np.abs(z["cle"] - self.cle).max() < 1e-9: self.t2, self.t2b, self.t3 = z["t2"], z["t2b"], z["t3"]; return
            except Exception: pass
        Xp = K.point(G).reshape(*f, 3); Eu, Ea = np.gradient(Xp, .125, axis=0), np.gradient(Xp, .125, axis=1); N = np.cross(Eu, Ea); N /= np.linalg.norm(N, axis=2, keepdims=True); N *= np.sign((N * (Xp - [0, 8, 0]) * [1, 1, 0]).sum(2, keepdims=True)); self.t2 = np.concatenate([Xp, N, Eu, Ea], 2).astype(np.float32)
        i = np.concatenate([((g[:, None] - CF) ** 2).sum(2).argmin(1) for g in np.array_split(G, 60)]); ve = epure(V0); e = T.distance(G, CE) * np.where(T.dedans(G, CE), -1, 1); w = T.distance(G, ve) * np.where(T.dedans(G, ve), -1, 1); s = LS[i]
        L = [e, w] + [flou(np.interp(s, *np.array(t).T).reshape(f), 4).ravel() for t in (BASE_C, BASE_F, PENTE_C, PENTE_F)]; r = flou((d_bride(s) + .75 + 1.05 * ch(s)).reshape(f), 4).ravel(); L[2:4] = [np.minimum(L[k] + L[k + 2] * r, -.42) for k in (2, 3)]; j = np.concatenate([((g[:, None] - CV0) ** 2).sum(2).argmin(1) for g in np.array_split(G, 40)]); wi, pw = (flou(v.reshape(f), 2).ravel() for v in paroi_v(LV0[j])); L += [pw]
        q = self.inverse(np.array(FACE_H)); fs = np.array(FACE_S); qs = np.concatenate([au([v[0]], v[1])[0] for v in FACE_S]); D = tps(np.r_[qs, q[:, :2], ay([(p[0], p[1]) for p in FACE_D])], np.r_[fs[:, 2], q[:, 2], [p[2] for p in FACE_D]], G)
        self.t2b = np.stack(L + [D, d_bride(s) - .02, wi, np.interp(s, [60.3, 62.3, 71.0, 74.5], [0.0, 1.0, 1.0, 0.0])], 1).reshape(*f, self.NC - 3).astype(np.float32); g = [self.o[k] + np.arange(self.n[k]) * h for k in range(3)]; P = np.stack(np.meshgrid(*g, indexing="ij"), -1).reshape(-1, 3)
        with ThreadPoolExecutor(6) as ex: r = np.concatenate(list(ex.map(self.inverse, np.array_split(P, 36))))
        self.t3 = np.concatenate([r, self.lit2(self.t2b, r[:, :2])], 1).reshape(*self.n, self.NC).astype(np.float32)
        if garde:
            tmp = cache + ".%d.npz" % os.getpid()
            try: np.savez(tmp, cle=self.cle, t2=self.t2, t2b=self.t2b, t3=self.t3); os.replace(tmp, cache)
            except OSError:
                if os.path.exists(tmp): os.remove(tmp)

    def lit2(self, t, q):
        x = np.clip((q[:, 0] - self.u[0]) / .125, 0, self.f[0] - 1.001); y = np.clip((q[:, 1] - self.a[0]) / .125, 0, self.f[1] - 1.001); i, j = x.astype(int), y.astype(int); x, y = (x - i)[:, None].astype(np.float32), (y - j)[:, None].astype(np.float32)
        return (t[i, j] * (1 - x) + t[i + 1, j] * x) * (1 - y) + (t[i, j + 1] * (1 - x) + t[i + 1, j + 1] * x) * y

    def inverse(self, P, tours=6):
        """projection exacte sur la peau : (x, y, a) -> (u, a, d)."""
        P = np.asarray(P, float); q = K.de_points(P)
        for _ in range(tours):
            t = self.lit2(self.t2, q).astype(float); r = P - t[:, :3]; d = (r * t[:, 3:6]).sum(1); r -= d[:, None] * t[:, 3:6]; q = q + .92 * np.stack([(r * t[:, 6:9]).sum(1), (r * t[:, 9:12]).sum(1)], 1)
        t = self.lit2(self.t2, q); return np.c_[q, ((P - t[:, :3]) * t[:, 3:6]).sum(1)]

    def __call__(self, P):
        q = (P - self.o) / self.h; q = np.clip(q, 0, self.n - 1.001); i = q.astype(int); f = (q - i).astype(np.float32); a, b, c = i.T; x, y, z = f[:, :1], f[:, 1:2], f[:, 2:]; t = self.t3
        r = ((t[a, b, c] * (1 - x) + t[a + 1, b, c] * x) * (1 - y) + (t[a, b + 1, c] * (1 - x) + t[a + 1, b + 1, c] * x) * y) * (1 - z) + ((t[a, b, c + 1] * (1 - x) + t[a + 1, b, c + 1] * x) * (1 - y) + (t[a, b + 1, c + 1] * (1 - x) + t[a + 1, b + 1, c + 1] * x) * y) * z
        return r.astype(float).T


_REL = [None]


def REL(P):
    if _REL[0] is None: _REL[0] = Relief()
    return _REL[0](np.asarray(P, float))


def abs_ex(P):
    """abscisse exacte d'un point H : pied de la normale a la peau, puis point du contour le plus proche"""
    r = REL(np.asarray(P, float)[None])[:, 0]; return float(LS[((r[:2] - CF) ** 2).sum(1).argmin()])

# ================================================================== champs
# Les trois garnitures sont des volumes : distance signee en pouces dans H, a partir du relief ; C.coule en fait des maillages.
def i2(a, b, r):
    """intersection a arete arrondie (r peut etre un tableau)"""
    r = np.maximum(r, 1e-6); return np.minimum(-r, np.maximum(a, b)) + np.hypot(np.maximum(r + a, 0), np.maximum(r + b, 0))


def u2(a, b, r): return -i2(-a, -b, r)


Y_CH = {"av": 4.50, "ar": 9.40}; E_CH = {"av": -1.50, "ar": -1.98}                    # sur le chant, la partie claire descend plus bas que sur la face [M] n330kt_ml_pil, t980_pilote_z
_HA = np.array([(-d, e) for e, d in HA[:9]])
YT = [(-141.6, 3.08), (-140.66, 3.25), (-135.9, 4.12), (-133.9, 4.45), (-130.7, 5.0), (-129.5, 5.05), (-128.3, 4.88), (-127.1, 4.52), (-125.9, 4.06), (-124.9, 3.70), (-124.2, 3.60), (-123.2, 3.70), (-122.1, 3.74), (-121.0, 3.68), (-120.0, 3.64), (-119.2, 3.85), (-118.6, 4.3), (-115.0, 5.2)]                # dessus de l'accoudoir au bord (a, y) [O] figure du manuel [M] couture relevee sur t980_pilote_z et hls_vyb
YB = [(-141.6, 1.0), (-139.9, 1.26), (-134.6, 2.25), (-132.75, 2.70), (-131.4, 2.84), (-130.2, 2.74), (-129.2, 2.28), (-128.3, 1.66), (-127.3, 1.16), (-126.5, .90), (-125.7, .62), (-124.8, .35), (-122.1, .29), (-119.5, .33), (-116.6, .45), (-113.0, .5)]                                          # dessous de l'accoudoir
_AF = np.arange(-150.0, -110.0, .05); _YT, _YB = pch(_AF, YT), pch(_AF, YB)
CREUX = [(-142.9, 9.45), (-143.3, 13.0), (-113.5, 13.0), (-113.5, .78), (-125.4, .78), (-127.0, 1.42), (-129.4, 2.66), (-131.4, 3.12), (-133.0, 2.96), (-139.9, 1.55), (-140.6, 3.25)]                                  # creux ou se logent levier, bouton et accoudoir ; en haut il est ferme par un talus
POCHE = [(-139.95, 1.9), (-139.75, .6), (-139.2, -.33), (-138.2, -1.71), (-137.0, -2.5), (-135.7, -2.73), (-134.9, -2.73), (-133.9, -2.3), (-132.5, -.92), (-131.5, -.49), (-127.1, -.49), (-126.75, -.2), (-126.75, 1.28), (-129.3, 2.62), (-131.4, 3.12), (-133.0, 2.96)]
_G = {n: C._polygone([tuple(v) for v in p]) for n, p in (("creux", CREUX), ("poche", POCHE))}
A_MP = -125.22                                                                       # renfoncement du marchepied : paroi arriere [M] n330kt_ml_pil


def x_mp(y, a):
    """face du panneau sous l'accoudoir : son bord avant croise entre t980_pilote_z et n330kt_ml_pil ; elle rentre ensuite pour degager le marchepied replie"""
    v = 22.2 - .062 * (y + 3.5); return v + (np.maximum(22.72, v + .30) - v) * (1 - lisse_(a, -119.5, -117.2))
NEZ_P, NEZ_N = np.array([22.12, 5.6, -119.3]), _n([-.45, .10, -.88])                    # bouche d'air au bout de l'accoudoir [M]
M_NEZ = np.eye(4); M_NEZ[:3, 0] = _n(np.cross([0, 1.0, 0], NEZ_N)); M_NEZ[:3, 2] = NEZ_N; M_NEZ[:3, 1] = np.cross(NEZ_N, M_NEZ[:3, 0]); M_NEZ[:3, 3] = NEZ_P


def f_av(P): return (P[:, 2] + 117.75 + (5.0 - P[:, 1]) * .36 + .50 * np.clip(P[:, 0] - 20.6, -1.0, 2.2)) * .86          # bout avant de l'accoudoir : plan parallele a la langue de la bouche d'air [M] fente sombre de n330kt_ml_pil


def lim_face(a): return np.interp(a, [-150.0, -135.3, -127.9, -127.1, -126.0, -123.0, -118.75, -117.5, -116.6, -110.0], [10.65, 10.65, 9.42, 9.20, 8.95, 8.39, 7.61, 7.37, 7.08, 6.9])


def vers_clair(P, r):
    """distance a la limite clair / fonce, positive du cote clair"""
    a, y, e = P[:, 2], P[:, 1], r[3]; av = a > -130; return np.maximum((y - lim_face(a)) * .985, -i2(np.where(av, Y_CH["av"], Y_CH["ar"]) - y, np.where(av, E_CH["av"], E_CH["ar"]) - e, .22))


def tronc(r, clair):
    """chant et face de la garniture : (chant, face, dos), positifs dehors"""
    d, e, D, db = r[2], r[3], r[10], r[11]; eb, p = (r[5], r[7]) if clair else (r[6], r[8]); ch = (e - eb + p * (db - d)) / np.sqrt(1 + p * p)
    if clair: a = np.where(-d < 2.79, np.minimum(np.interp(-d, _HA[:, 0], _HA[:, 1]) - .16, np.maximum(-d - 2.26, -.2)), -d - 2.26); ch = np.maximum(ch, e - (a * (1 - r[13]) + np.maximum(-.93 * d - 1.49, -.2) * r[13]))          # passe sous l'habillage du haut de la baie, et sous son linteau quand la porte s'ouvre
    return ch, D - d, d - db


TROUS_HAUT, TROUS_BAS, TROUS_ACC, BOSSE_BAS = [], [], [], []                          # evidements des trois garnitures et portee plane de l'anneau, remplis par trous_()


def fente_(M, l, h, prof, r=None):
    """evidement oblong ou rectangulaire (coins r) de l par h, d'axe Z du repere M, jusqu'a prof sous son origine"""
    r = h / 2 if r is None else r

    def g(P):
        q = (P - M[:3, 3]) @ M[:3, :3]; a, b = np.abs(q[:, 0]) - l / 2 + r, np.abs(q[:, 1]) - h / 2 + r; return np.maximum(np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r, -prof - q[:, 2])
    return g


_LEV = C._polygone([(-.95, .9), (-.50, .05), (-.10, -.60), (.10, -.76), (4.30, -.93), (4.62, -.80), (5.25, .05), (5.9, .9)])
_FPO = C._polygone([(-.20, -2.0), (3.25, -2.0), (3.25, -.05), (-.20, -.05)])                 # fente entre le bord de la poignee et l'embrasure : (q, v), entre 1,66 et 1,82 in sous la peau [M] t980_pilote_z
FENTE_AIR = np.array([(23.62, 13.13, -118.22), (23.72, 12.82, -118.19), (23.84, 12.37, -118.25), (23.92, 11.93, -118.42), (24.0, 11.52, -118.69), (24.08, 11.10, -119.01), (24.145, 10.76, -119.32), (24.17, 10.50, -119.62)])          # fente courbe du montant avant de l'embrasure [M] t980_pilote_z [P] poignee_porte_pilote, n964bl_46_pilote


def paroi(r):
    """distance signee a la paroi de l'embrasure, positive du cote de la glace"""
    return (r[12] + r[9] * (-2.6 - r[2]) - r[4]) / np.sqrt(1 + r[9] ** 2)


def fente_air(P, q, l=.13, prof=.18):
    """logement de la fente courbe et de sa bague : largeur 2 l autour de sa ligne, prof sous la paroi"""
    f = np.full(len(P), 9.0); k = np.nonzero(np.abs(P - [24.0, 11.8, -118.6]).max(1) < 1.8)[0]
    if len(k):
        A, E = FENTE_AIR[:-1], np.diff(FENTE_AIR, axis=0); d2 = np.full(len(k), 99.0)
        for a, e in zip(A, E): t = np.clip(((P[k] - a) @ e) / (e @ e), 0, 1); d2 = np.minimum(d2, ((P[k] - a - t[:, None] * e) ** 2).sum(1))
        f[k] = np.maximum(np.sqrt(np.maximum(d2 - q[k] ** 2, 0)) - l, -prof - q[k])
    return f


def f_poignee(P, r, ch):
    """poignee de maintien : un bloc sous l'arete du montant oblique, dont le bord s'avance devant la glace en laissant une fente [O] figure du manuel [M] t980_pilote_z : bord a 1,85 in sous la peau"""
    a, y, d = P[:, 2], P[:, 1], r[2]; q = (a + 129.2) * .809 - (y - 22.2) * .588; v = (a + 129.2) * .588 + (y - 22.2) * .809; n = np.maximum(_LEV(np.stack([q, v], 1)), ch + .30)
    return i2(i2(n, r[10] + .02 - d, .22), d + 1.80, .045), np.maximum(_FPO(np.stack([q, v], 1)), np.abs(d + 1.745) - .08)


def f_haut(P):
    r = REL(P); d, w, pw, D, wi = r[2], r[4], r[9], r[10], r[12]; ch, fa, dos = tronc(r, True); f = i2(ch, fa, np.interp(P[:, 2], [-143.2, -139.5], [.72, .38])); q = paroi(r)
    f = i2(f, q, np.clip((-2.72 - D) * .8, .05, .36)); f = i2(f, np.minimum(np.minimum(2.39 - 4 * np.maximum(0, .35 - pw) - .573 * w + .819 * d, 1.22 - w), -q - .20), .03)                    # bord franc sur la collerette de l'encadrement ; au-dela, une peau de .2 in l'habille jusqu'a la glace
    f = i2(f, np.minimum(d + 1.44, 1.22 - w), .02); g, h = f_poignee(P, r, ch); f = i2(i2(u2(f, g, .16), -h, .02), -fente_air(P, q), .02); f = i2(np.maximum(f, dos), .0175 - vers_clair(P, r), .05)
    for g in TROUS_HAUT: f = i2(f, -g(P), .02)
    return f


def x_fond(a): return np.interp(a, [-141.0, -136.0, -132.4, -125.0, -116.0], [24.05, 23.92, 23.74, 23.66, 23.45])                     # paroi du creux [M] rosace et arcs rouges vus sur trois photos


def f_creux(P):
    """creux : paroi verticale, talus qui descend du bandeau vers elle [M] pli et arcs rouges croises entre t980_pilote_z, n330kt_ml_pil et hls_vyb"""
    x, y, a = P.T; xf, xh, yh = x_fond(a), np.interp(a, [-141.0, -132.0, -127.0, -122.0, -118.5], [23.0, 22.95, 22.87, 22.6, 22.3]), lim_face(a) - .15; h = xf - xh
    ta = ((y - yh) * h + (x - xh) * 1.20) / np.sqrt(h * h + 1.44); return i2(i2(np.maximum(_G["creux"](P[:, [2, 1]]) + .28 * (x - 21.0) - .25, ta), x - xf, .45), f_av(P) - .07, .05)


def f_poche(P): x, y, a = P.T; return i2(_G["poche"](P[:, [2, 1]]) + .05 * (x - 20.5), x - 24.35, .40)


def f_marche(P):
    """renfoncement ou se replie le marchepied, sous l'accoudoir, et cavite de la plaque argentee"""
    x, y, a = P.T; yb = np.interp(a, [-120.5, -119.7], [.62, .45]); g = i2(i2(A_MP - a, x - x_mp(y, a), .14), y - yb, .02); lv = -3.44 - .035 * (a + 125.0); c = i2(i2(i2(A_MP - a, y - yb, .05), i2(a + 119.1 + .173 * y, lv - y, .42), .02), x - 24.60, .15); return np.minimum(g, c)


def f_bas(P):
    r = REL(P); ch, fa, dos = tronc(r, False); f = i2(ch, fa, np.interp(P[:, 2], [-126.0, -120.0], [.38, .22]))
    for g in BOSSE_BAS: f = u2(f, g(P), .25)
    f = np.maximum(f, dos); f = i2(f, .0175 + vers_clair(P, r), .05); f = i2(f, -f_creux(P), .13); f = i2(f, -f_poche(P), .13); f = i2(f, -f_marche(P), .16)
    for o, R_, x in ((MV.BOUTON, .62, 24.05), (MV.INT, .935, x_fond(MV.INT[2]) + .26)): f = np.maximum(f, np.minimum(R_ - np.hypot(P[:, 1] - o[1], P[:, 2] - o[2]), x - P[:, 0]))          # logements du bouton et du socle du levier
    for g in TROUS_BAS: f = i2(f, -g(P), .02)
    return f


_NZ = C._polygone([(1.42 * math.cos(v * RAD), 1.42 * math.sin(v * RAD)) for v in range(0, 181, 15)] + [(-1.50, -4.0), (2.0, -4.0)])


def f_acc(P):
    r = REL(P); d, D = r[2], r[10]; x, y, a = P.T; q = (P - NEZ_P) @ M_NEZ[:3, :3]; nez = i2(_NZ(q[:, :2]), q[:, 2], .16); t = np.interp(a, [-128.5, -124.5], [.02, .20])
    f = u2((y - np.interp(a, _AF, _YT) - t * np.clip(x - 20.9, 0, 3.0)) * .97, nez, 1.15); f = i2(f, D - np.interp(a, [-131.0, -125.0, -121.0, -119.8], [.10, .24, .24, .34]) - d, .24); f = i2(f, np.interp(a, _AF, _YB) - y, .18); f = i2(f, f_av(P), .10); f = np.maximum(f, x - x_fond(a) - .14)
    f = np.maximum(f, _G["creux"](P[:, [2, 1]]) + .28 * np.minimum(x - 21.0, 1.6) - .45)
    for g in TROUS_ACC: f = i2(f, -g(P), .02)
    return f


def pose_sur(f, o, v, t1=12.0):
    """premier point de la surface f = 0 sur le rayon o + t v (o dehors) et normale sortante."""
    o, v = np.asarray(o, float), _n(v); t = np.arange(0, t1, .02); d = f(o + t[:, None] * v); i = np.nonzero(d <= 0)[0]
    if not len(i): raise SystemExit("porte_pilote : pose hors de la garniture %s" % (np.round(o, 2),))
    i = max(int(i[0]), 1); k = d[i - 1] / (d[i - 1] - d[i]); p = o + (t[i - 1] + .02 * k) * v; h = .02; g = np.array([f((p + e)[None])[0] - f((p - e)[None])[0] for e in np.eye(3) * h]); return p, _n(g)


def rep_sur(f, o, v, x=(0, 0, 1.0), t1=12.0):
    """repere pose sur la surface : Z = normale sortante, X = projection de x"""
    p, z = pose_sur(f, o, v, t1); return X.repere(p, z, x)


def rep_pene(n):
    """repere d'un pene : origine sur le chant, Z vers l'encadrement, X le long du contour, Y vers l'exterieur"""
    v = MV.PENES[n]; return X.repere(np.array(v["p"]), np.array(v["n"]), np.array(v["x"]))


# fentes des penes dans la garniture : (longueur, hauteur, profondeur, coins, decalage vers l'exterieur) [M] t980_pilote_z, n330kt_ml_pil, hahf_pilote, n960dh_pilote
FENTES = {"PP_PENE_AR": [(2.16, .80, .42, .09, 0.0), (2.10, .28, .90, .06, -.12)], "PP_PENE_HAUT": [(2.0, .34, .98, None, 0.0)], "PP_PENE_AV": [(2.0, .34, 1.05, None, 0.0)], "PP_PENE_BAS": [(1.72, .40, .86, None, 0.0)]}
TIR_L, TIR_H = 3.20, 1.10                                                            # tirette de l'accoudoir [M] hls_vyb
AN_R, AN_T = 1.375, .92                                                              # anneau blanc du bas : rayon exterieur, rayon du trou [M] n960dh_pilote, hahf_pilote, t980_pilote_z
_REP = {}


def trous_():
    """remplit une fois les listes d'evidements : fentes des penes, bouche d'air, tirette, anneau"""
    if _REP: return _REP
    M = sur_porte(f_bas, 27.45, -3.40); M = X.repere(M[:3, 3], sur_porte(f_bas, 29.0, -3.40)[:3, 2], M[:3, 0])          # l'anneau est dans le plan du pan arriere, au-dessus du coin
    c = [(k * AN_R * math.cos(v * RAD), k * AN_R * math.sin(v * RAD)) for k in (.55, .95) for v in range(0, 360, 20)]; z = np.arange(-.8, 1.2, .02); h = [z[(f_bas((M @ [x, y, 0, 1])[:3] + z[:, None] * M[:3, 2]) > -.02).argmax()] for x, y in c]; M[:3, 3] += M[:3, 2] * float(np.percentile(h, 88)); _REP["anneau"] = M
    BOSSE_BAS.append(lambda P: (lambda q: i2(np.hypot(q[:, 0], q[:, 1]) - AN_R - .07, q[:, 2], .06))((P - M[:3, 3]) @ M[:3, :3])); TROUS_BAS.append(fente_(M, 2 * AN_T + .10, 2 * AN_T + .10, .20))
    for n, L in FENTES.items():
        _REP[n] = rep_pene(n)
        for l, h, p, r, y in L: (TROUS_BAS if n.endswith("BAS") else TROUS_HAUT).append(fente_(_REP[n] @ tra(0, y, 0), l, h, p, r))
    _REP["tirette"] = rep_sur(f_acc, (22.05, 6.0, -122.30), (0, -1.0, 0), (.115, 0, 1.0)); TROUS_ACC.append(fente_(M_NEZ, 1.60, 1.60, .46)); TROUS_ACC.append(fente_(_REP["tirette"], TIR_L - .44, TIR_H - .30, .42, .05)); return _REP


def normales_(o, angle=34.0):
    """normales des garnitures moulees : moyenne des faces voisines ponderee par leur aire et leur angle, coupee aux aretes plus vives que angle ; les grandes faces restent calmes a cote des conges"""
    me = o.data; m = len(me.loops); F_ = np.empty(m, np.int32); me.loops.foreach_get("vertex_index", F_); F_ = F_.reshape(-1, 3); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3); T_ = V[F_]; G = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]); A = np.linalg.norm(G, axis=1); G = G / np.maximum(A, 1e-20)[:, None]
    e1, e2 = np.roll(T_, -1, 1) - T_, np.roll(T_, 1, 1) - T_; e1 /= np.maximum(np.linalg.norm(e1, axis=2, keepdims=True), 1e-20); e2 /= np.maximum(np.linalg.norm(e2, axis=2, keepdims=True), 1e-20); W_ = np.arccos(np.clip((e1 * e2).sum(2), -1, 1)) * A[:, None]
    E = {}; co = math.cos(angle * RAD); I, J = [], []
    for f, t in enumerate(F_.tolist()):
        for k in range(3):
            a, b = t[k], t[(k + 1) % 3]; c = (min(a, b), max(a, b)); u = (3 * f + k, 3 * f + (k + 1) % 3) if a < b else (3 * f + (k + 1) % 3, 3 * f + k)
            if c in E:
                g, w = E[c]
                if G[g] @ G[f] > co: I += w; J += u
            else: E[c] = (f, u)
    I, J, L = np.array(I), np.array(J), np.arange(m)
    for _ in range(60):
        q = np.minimum(L[I], L[J]); N_ = L.copy(); np.minimum.at(N_, I, q); np.minimum.at(N_, J, q)
        if (N_ == L).all(): break
        L = N_
    S_ = np.zeros((m, 3)); np.add.at(S_, L, (G[:, None] * W_[:, :, None]).reshape(-1, 3)); N_ = S_[L]; me.normals_split_custom_set((N_ / np.maximum(np.linalg.norm(N_, axis=1, keepdims=True), 1e-30)).tolist()); me.update(); return o


def garnitures(quoi=("haut", "bas", "acc"), tri=(5300, 5000, 1800)):
    L = []; trous_()
    if "haut" in quoi: L.append(dict(p=normales_(C.coule(f_haut, (15.2, 3.9, -146.6), (25.9, 28.8, -113.4), "PP_GARNITURE_HAUT", tri[0], "garniture_claire", None, .075)), nom="PP_GARNITURE_HAUT", os_=PP, atlas="C", densite=1.0, eclate=(-8, 0, 0), ref="[M] t980_pilote_z, n330kt_ml_pil, hls_vyb [O] figure du manuel", libelle="Garniture claire du haut de la porte, moulée autour de la glace, avec la poignée de maintien"))
    if "bas" in quoi: L.append(dict(p=normales_(C.coule(f_bas, (19.6, -11.4, -145.6), (25.9, 11.2, -113.0), "PP_GARNITURE_BAS", tri[1], "garniture_noire", None, .075)), nom="PP_GARNITURE_BAS", os_=PP, atlas="C", densite=1.0, eclate=(-8, 0, 0), ref="[M] t980_pilote_z, n330kt_ml_pil, hls_vyb [O] figure du manuel", libelle="Garniture foncée du bas de la porte : creux du levier, poche et renfoncement où se replie le marchepied"))
    if "acc" in quoi: L.append(dict(p=normales_(C.coule(f_acc, (19.4, .4, -142.2), (24.9, 7.8, -115.8), "PP_ACCOUDOIR", tri[2], "cuir_noir", None, .07)), nom="PP_ACCOUDOIR", os_=PP, atlas="C", densite=1.1, eclate=(-12, 0, 0), ref="[M] hls_vyb, n330kt_ml_pil [O] figure du manuel", libelle="Accoudoir gainé de cuir, qui remonte à l'avant pour porter la bouche d'air"))
    return L

# ================================================================== ferrures, voyants, commandes et garnitures rapportees
RX = np.diag([1.0, -1.0, -1.0, 1.0])                                                     # demi-tour autour de X


def sur_porte(f, s, d, e0=.5):
    """repere pose sur le chant de la porte (garniture de champ f), au point d'abscisse s et de profondeur d : Z vers l'encadrement, X le long du contour, Y vers l'exterieur"""
    q, w, _ = au([s]); e = np.arange(e0, -3.0, -.02); g = f(K.point(q + e[:, None] * w, d)); i = np.nonzero(g <= 0)[0]
    if not len(i): raise SystemExit("porte_pilote : chant introuvable s %.2f d %.2f" % (s, d))
    i = max(int(i[0]), 1); e = e[i - 1] - .02 * g[i - 1] / (g[i - 1] - g[i]); p = K.point(q + e * w, d)[0]; n = _n(np.array([f((p + v)[None])[0] - f((p - v)[None])[0] for v in np.eye(3) * .02])); return X.repere(p, n, rep_chant(s, d, e)[:3, 0])


def sur_cadre(s, d):
    """repere pose sur l'habillage de l'encadrement : Z vers la porte, X le long du contour, Y vers l'interieur"""
    def pt(s_, d_): h = habit(np.array([s_]))[0]; q, w, _ = au([s_]); return K.point(q + np.interp(-d_, -h[:7, 1], h[:7, 0]) * w, d_)[0]
    x, y = pt(s + .3, d) - pt(s - .3, d), pt(s, d - .25) - pt(s, d + .25); return X.repere(pt(s, d), np.cross(x, y), x)


def place(M, x, y, z=0.0): return M @ tra(x, y, z)


def tetes(M, P, r=.15, fin="visserie", n=10):
    """petites vis a tete bombee aux points (x, y) du plan de M"""
    v = revolution([(-.02, r), (.03, r), (.058, r * .72), (.058, 0)], n, fin, seuil=40); return somme([v.T(place(M, *p)) for p in P])


def anneau_(M):
    """anneau d'air : joint blanc epais autour d'un trou ferme par un tamis [M] n960dh_pilote, hahf_pilote, t980_pilote_z"""
    r, t = AN_R, AN_T; return revolution([(-.08, r - .05), (.05, r), (.14, r - .03), (.19, r - .12), (.19, t + .17), (.14, t + .05), (.04, t), (-.12, t), (-.12, 0)], 36, "joint_blanc", seuil=42, fins=["joint_blanc"] * 7 + ["grille"]).T(M)


def cuvette(l, h, prof, r, fond=None):
    """doublure noire d'une fente de pene ; fond : ouverture (l, h, y) laissee dans son fond"""
    r = h / 2 - .011 if r is None else r; c = X.rect(l - .02, h - .02, r, pas=30); return extrusion(c, -prof + .012, -.012, trous=[X.rect(l - .075, h - .075, r - .02, pas=30)], fin="noir_mat") + extrusion(c, -prof + .004, -prof + .03, trous=[X.rect(fond[0], fond[1], .04, cy=fond[2], pas=45)] if fond else [], fin="noir_mat")


def doigt(v):
    """doigt basculant d'un pene, dans son repere : lame coudee autour de son axe"""
    a, c, b = v["pivot"], v["coude"], v["bout"]; k = lambda p, q, r, s, e, ch: X.bloc(X.enveloppe([(*p, r), (*q, s)], 12), -e, e, ch, "acier_poli")
    return (k(a, c, .125, .115, .066, .018) + k(c, (b[0], b[1] - .075), .112, .075, .082, .022) + X.bloc(cercle(*a, .175, 16), -.092, .092, .015, "acier_poli") + tige(-.135, .135, .07, 10, "visserie", .01).T(tra(*a, 0))).T(rot("X", 90))


def languette(l, y0, yc, y1, n=9):
    """plaque en D : bord droit en y0, contre le joint, bout rond en y1"""
    return [(l / 2, y0), (-l / 2, y0)] + [(-l / 2 * math.cos(t), yc - (yc - y1) * math.sin(t)) for t in np.linspace(0, math.pi, n)]


# ferrure a quatre vis, bord droit contre le joint, deux oreilles du cote de la cabine [M] t980_pilote_z, hahf_pilote, n960dh_pilote
PAPILLON = [(-.87, -.81), (-.55, -.76), (-.30, -.66), (.30, -.66), (.55, -.76), (.87, -.81), (1.10, -.74), (1.25, -.55), (1.27, -.35), (1.18, -.12), (1.12, .10), (1.15, .35), (1.22, .64), (-1.22, .64), (-1.15, .35), (-1.12, .10), (-1.18, -.12), (-1.27, -.35), (-1.25, -.55), (-1.10, -.74)]


def details_porte():
    L = []; R = trous_(); fe = fixations()
    noms = {"PP_PENE_AR": "Pêne arrière : doigt basculant qui entre dans le montant arrière", "PP_PENE_HAUT": "Pêne haut du pan oblique : doigt basculant qui entre dans la gâche dorée du haut", "PP_PENE_AV": "Pêne avant du pan oblique : doigt basculant qui entre dans la gâche dorée du bas", "PP_PENE_BAS": "Pêne bas : doigt basculant qui verrouille le bas de la porte"}
    for n, lib in noms.items():
        v = MV.PENES[n]; L.append(dict(p=doigt(v).T(R[n] @ tra(0, v["y"], 0)), nom=n, os_=n, atlas="D", densite=1.2, eclate=tuple(R[n][:3, 2] * 6), ref="[M] fentes vues sur t980_pilote_z, n330kt_ml_pil, n960dh_pilote ; forme et mouvement [E]", libelle=lib)); q = FENTES[n]
        fe = fe + cuvette(*q[0][:4], fond=(q[1][0] - .08, q[1][1] - .06, q[1][4]) if len(q) > 1 else None).T(R[n])
        for l, h, p, r, y in q[1:]: fe = fe + cuvette(l, h, p - q[0][2], r).T(R[n] @ tra(0, y, -q[0][2]))
    # cadre noir de la fente arriere, plaque en D du pene bas
    fe = fe + X.bloc(X.rect(2.42, 1.04, .16, pas=45), -.04, .05, .02, "plastique_noir", trous=[X.rect(2.09, .73, .07, pas=45)]).T(R["PP_PENE_AR"]) + X.bloc(languette(2.30, .60, .10, -.75, 11), -.06, .055, .022, "plastique_noir", trous=[X.rect(1.67, .35, .17, pas=45)]).T(R["PP_PENE_BAS"])
    # ferrure a quatre vis ; plaque en D et son plot a bille ; anneau d'air
    M = sur_porte(f_haut, 44.3, -1.25); fe = fe + X.bloc(PAPILLON, -.07, .09, .03, "peinture_noire").T(M) + tetes(M, [(sx * .87, sy * .41, .085) for sx in (-1, 1) for sy in (-1, 1)], .145)
    M = sur_porte(f_bas, 39.5, -.94); fe = fe + X.bloc(languette(1.48, .32, .06, -.68), -.06, .055, .022, "plastique_noir").T(M) + X.bloc(languette(1.12, .22, .06, -.50), .04, .085, .02, "peinture_noire").T(M)
    fe = fe + revolution([(.07, .345), (.105, .335), (.112, .30), (.09, .255), (.09, .13), (.15, .12), (.19, .075), (.20, 0)], 14, "inox_poli", seuil=40, fins=["inox_poli"] * 3 + ["noir_mat"] + ["inox_poli"] * 3).T(M) + anneau_(R["anneau"])
    fe = fe + T.seme(T.vis_fraisee(d=.40, fin="visserie", empreinte="croix", h=.012, prof=.06, n=12), [sur_porte(f_haut, 60.35, -.84), sur_porte(f_haut, 47.1, -.89), sur_porte(f_bas, 18.5, -1.02)]) + tetes(sur_porte(f_bas, 34.4, -.72), [(0, 0)], .18, "visserie", 12)
    pb = lambda s, e: rep_peau(au([s], e)[0], float(d_bride(s)), dedans=True)[0]; fe = fe + X.bloc(X.enveloppe([(0, -.075, .15), (0, .075, .15)], 14), -.02, .12, .04, "visserie").T(pb(110.62, -1.66)) + revolution([(-.02, .17), (.04, .17), (.07, .13), (.07, 0)], 12, "visserie", seuil=40).T(pb(110.42, -1.05)) + X.bloc(X.rect(.50, .42, .10, pas=45), -.02, .10, .03, "plastique_blanc").T(pb(4.87, -.61))
    L.append(dict(p=fe, nom="PP_FERRURES_PORTE", os_=PP, atlas="D", densite=1.1, ouvert=1, eclate=(6, 0, 0), ref="[M] t980_pilote_z, hahf_pilote, n960dh_pilote, n330kt_ml_pil", libelle="Ferrures du chant de la porte : fentes des pênes, ferrure noire à quatre vis, plaque en D et son plot, anneau d'air et son tamis, vis, fixations dorées"))
    # voyants de verrouillage : godet noir, repere vert ; vis de la garniture
    vo = Piece(); g = revolution([(-.04, .22), (.022, .22), (.036, .20), (.030, .168), (.006, .152), (.006, 0)], 14, "plastique_noir", seuil=40) + X.bloc(X.rect(.08, .20, .035, pas=45), .003, .013, .003, "vert_vif")
    n = _n([.77, .62, .16])
    for M in (sur_porte(f_haut, 57.86, -3.10) @ rot("Z", 90), rep_sur(f_haut, (17.0, 16.2, -121.2), (1.0, 0, 0)), rep_sur(f_haut, np.array([18.29, 24.49, -131.85]) - 3 * n, n)): vo = vo + g.T(M)
    M = rep_sur(f_bas, (20.0, 5.0, -136.1), (1.0, 0, 0)); vo = vo + (revolution([(-.04, .50), (.035, .50), (.065, .45), (.06, .42), (.012, .40), (.012, 0)], 22, "plastique_noir", seuil=40) + X.bloc(X.rect(.46, .72, .22, pas=30), .006, .035, .012, "plastique_blanc") + X.bloc(X.rect(.15, .46, .06, pas=45), .03, .042, .004, "vert_vif")).T(M)
    n = _n([.15, .97, .1]); vo = vo + T.vis_fraisee(d=.36, fin="garniture_grise", h=.02, prof=.05, n=12).T(rep_sur(f_haut, np.array([19.56, 25.0, -135.3]) - 4 * n, n)) + T.vis_fraisee(d=.46, fin="visserie", h=.03, prof=.06, n=12).T(rep_sur(f_bas, (18.5, -1.68, -118.22), (1.0, 0, 0)))
    vo = vo + somme([tetes(rep_sur(f_bas, (18.5, y, a), (1.0, 0, 0)), [(0, 0)], .21, "plastique_noir", 12) for y, a in ((-8.40, -123.40), (-8.37, -119.70))])
    L.append(dict(p=vo, nom="PP_VOYANTS", os_=PP, atlas="C", densite=1.6, ouvert=1, eclate=(-13, 0, 0), ref="[O] figure du manuel [M] t980_pilote_z, n330kt_ml_pil", libelle="Voyants de verrouillage des pênes, à repère vert, et vis des garnitures"))
    # bouche d'air orientable au bout de l'accoudoir
    bo = revolution([(-.44, 0), (-.44, .775), (.0, .775), (.0, 1.04), (.03, 1.04), (.05, .99), (.045, .84), (.01, .79), (-.10, .765), (-.40, .74), (-.40, 0)], 32, "plastique_noir", seuil=40)
    a = [22, 40, 58, 72, 84]; bu = revolution([(-.40, .30), (-.40, .60)] + [(-.42 + .60 * math.sin(v * RAD) * .72, .10 + .62 * math.cos(v * RAD) * .95) for v in a[:4]] + [(-.06, .30), (-.20, .27)], 22, "noir_mat", ferme=True, seuil=60)
    ai = somme([X.bloc(X.rect(.60, .03, .0), -.36, -.10, 0, "plastique_noir").T(rot("Z", v)) for v in (0, 90)]) + tige(-.36, -.05, .075, 10, "plastique_noir", .02)
    L.append(dict(p=(bo + bu.T(rot("X", 9)) + ai).T(M_NEZ), nom="PP_BOUCHE_AIR", os_=PP, atlas="C", densite=1.5, eclate=(-16, 0, 0), ref="[M] hls_vyb, t980_pilote_z, dh_pilote", libelle="Bouche d'air orientable au bout de l'accoudoir"))
    # tirette de l'accoudoir : cadre, logement noir, barrette
    M = R["tirette"]; c = X.rect(TIR_L, TIR_H, .03, pas=90); h = X.rect(TIR_L - .50, TIR_H - .36, .05, pas=45); t = X.bloc(c, -.06, .035, .018, "alu_brosse", trous=[h]) + extrusion(X.rect(TIR_L - .46, TIR_H - .32, .05, pas=45), -.405, -.37, fin="noir_mat") + extrusion(X.rect(TIR_L - .46, TIR_H - .32, .05, pas=45), -.39, -.02, trous=[h], fin="noir_mat")
    t = t + X.bloc(X.rect(TIR_L - .52, .36, .05, cy=-.17, pas=45), -.10, .015, .05, "chrome", bas=.04)
    L.append(dict(p=t.T(M), nom="PP_TIRETTE", os_=PP, atlas="C", densite=1.5, eclate=(-17, 0, 0), ref="[M] hls_vyb, t980_pilote_z", libelle="Tirette chromée dans l'accoudoir, devant la bouche d'air"))
    # plaque argentee qui ferme le bas du renfoncement : tole polie, bourrelet en bas, bout arriere arrondi, deux pattes vers le fond [M] n330kt_ml_pil, bout avant croise avec t980_pilote_z [O] figure du manuel
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = (0, 1.0, 0), (-1.0, 0, 0), (0, 0, 1.0), (22.52, -2.69, -121.65); r, l = .225, 2.62          # X vers le haut, Y vers la cabine, Z vers le nez
    p = extrusion([(1.23, .01), (1.23, .06), (.28, .06)] + [(r * math.cos(v * RAD), r * math.sin(v * RAD)) for v in range(24, 361, 21)], -l, l, fin="alu_poli_ext") + somme([revolution([(-.03, 0), (-.03, r * .90)] + [(r * math.sin(v * RAD) * .95, r * math.cos(v * RAD) * .99) for v in range(0, 91, 18)], 12, "alu_poli_ext", seuil=80).T(tra(0, 0, e * (l - .01)) @ rot("X", 0 if e > 0 else 180)) for e in (-1, 1)])
    p = p + X.bloc(X.enveloppe([(.12, .04, .085), (1.145, .04, .085)], 10), -l - .06, -l + .10, .03, "alu_poli_ext") + somme([X.bloc([(.45, -1.98), (.75, -1.98), (.75, .02), (.45, .02)], e * 1.9 - .30, e * 1.9 + .30, .01, "noir_mat") for e in (-1, 1)])
    L.append(dict(p=p.T(M), nom="PP_PLAQUE_PIED", os_=PP, atlas="C", densite=1.2, eclate=(-14, -2, 0), ref="[O] figure du manuel [M] n330kt_ml_pil, t980_pilote_z", libelle="Plaque argentée sous l'accoudoir, contre laquelle se range le marchepied : tôle polie à bourrelet"))
    L += [coutures(), bords_embrasure(), placard_limites()]; return L


COUTURE = [(-140.2, 2.62), (-139.6, 2.77), (-138.5, 2.95), (-137.15, 3.27), (-135.8, 3.60), (-134.4, 3.88), (-133.0, 4.10), (-131.4, 4.38), (-129.7, 4.58), (-128.6, 4.62), (-127.4, 4.38), (-126.1, 3.96), (-124.85, 3.52), (-123.66, 3.22), (-122.3, 3.03), (-120.9, 3.02), (-119.7, 3.05)]          # (a, y) sur la joue de l'accoudoir [M] t980_pilote_z


def coutures():
    """couture contrastee pres du bord de l'accoudoir ; rainure du panneau avant ; fond sombre de la poignee de maintien"""
    P, N = [], []
    for a in np.arange(-140.2, -119.6, .6): p, n = pose_sur(f_acc, (17.5, float(pch(a, COUTURE)), a), (1.0, 0, 0)); P.append(p); N.append(n)
    P, N = np.array(P), np.array(N); LL = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = Piece(); V, F_, U = [], [], []; g = lambda A, v: np.array([np.interp(v, LL, A[:, i]) for i in range(3)])
    for k, v in enumerate(np.arange(.12, LL[-1] - .15, .27)):
        a, b = g(P, v), g(P, v + .20); n = _n(g(N, v + .10)); c = _n(np.cross(n, b - a)) * .022; h = n * .018; i = len(V); V += [a - c + n * .003, b - c + n * .003, b + c + n * .003, a + c + n * .003, a + (b - a) * .12 + h, a + (b - a) * .88 + h]; F_ += [(i, i + 1, i + 5, i + 4), (i + 2, i + 3, i + 4, i + 5)]; U += [[(k * .3, 0), (k * .3 + .2, 0), (k * .3 + .18, .03), (k * .3 + .02, .03)], [(k * .3 + .2, .08), (k * .3, .08), (k * .3 + .02, .05), (k * .3 + .18, .05)]]
    m.ajoute(np.array(V), F_, U, ["couture_claire"] * len(F_)); ru = lambda A, B_, fin: Piece().ajoute(np.r_[A, B_], [(i, i + 1, len(A) + i + 1, len(A) + i) for i in range(len(A) - 1)], [[(i, 0), (i + 1, 0), (i + 1, .1), (i, .1)] for i in range(len(A) - 1)], [fin] * (len(A) - 1))
    Q = [];                                                                          # rainure horizontale du panneau avant [M] n330kt_ml_pil
    for a in (-118.9, -118.5, -118.0, -117.4, -117.05, -116.88, -116.80): p, n = pose_sur(f_bas, (17.0, 1.95, a), (1.0, 0, 0)); Q.append(p + n * .008)
    Q = np.array(Q); m = m + ru(Q - (0, .03, 0), Q + (0, .03, 0), "joint_noir")
    return dict(p=m, nom="PP_COUTURES", os_=PP, atlas="C", densite=1.6, niv=1, ouvert=1, eclate=(-15, 0, 0), ref="[M] t980_pilote_z, hls_vyb", libelle="Couture contrastée de l'accoudoir et rainure du panneau avant")


def pt_qvd(q, v, d):
    """point du montant oblique : q le long du montant, v en travers (repere de la poignee de maintien), d sous la peau"""
    a, y = -129.2 + .809 * q + .588 * v, 22.2 - .588 * q + .809 * v; x = np.linspace(17.0, 26.0, 451); r = REL(np.stack([x, np.full(451, y), np.full(451, a)], 1))[2] - d; i = max(int((r > 0).argmax()), 1); return np.array([x[i - 1] + (x[i] - x[i - 1]) * r[i - 1] / (r[i - 1] - r[i]), y, a])


def bords_embrasure():
    """bord net de l'embrasure tout autour de la glace, bague et fond noir de la fente d'air courbe, doublure noire de la fente de la poignee de maintien"""
    s = np.unique(np.round(np.r_[np.arange(0, 3.1, .5), np.linspace(3.1, 21.5, 8), np.arange(21.5, 26.2, .55), np.linspace(26.2, 34.0, 4), np.arange(34.0, 38.6, .65), np.arange(38.6, 46.0, .9), np.linspace(46.4, 62.5, 7), np.arange(62.5, TV0 - .2, .5)], 3)); s = s[np.r_[True, np.diff(s) > .2]]; W0 = T._dehors(CV0); C_, W_ = (np.stack([np.interp(s, LV0, np.r_[A[:, k], A[:1, k]]) for k in (0, 1)], 1) for A in (CV0, W0)); W_ /= np.linalg.norm(W_, axis=1, keepdims=True); wi, pw = paroi_v(s); n = len(s); PR = np.zeros((n, 7, 2))
    for k, (d, c) in enumerate(((-1.70, -.03), (-1.64, .009), (-1.47, .011), (-1.395, .0), (-1.36, -.05), (-1.36, -.14), (-1.62, -.14))): PR[:, k, 0] = wi + pw * (-2.6 - d) - c * np.sqrt(1 + pw * pw); PR[:, k, 1] = d
    p = moulure_v(C_, PR, "garniture_claire", True, W=W_); A = FENTE_AIR; h = np.eye(3) * .05; N = np.stack([paroi(REL(A + v)) - paroi(REL(A - v)) for v in h], 1); N /= np.linalg.norm(N, axis=1, keepdims=True); t = np.gradient(A, axis=0); t -= (t * N).sum(1, keepdims=True) * N; t /= np.linalg.norm(t, axis=1, keepdims=True); b = np.cross(N, t); f = np.arange(30, 151, 30) * RAD
    P, U_, Z_ = [list(x) for x in (A, b, N)]; e = lambda i, sg: [(A[i], sg * (math.cos(v) * b[i] + math.sin(v) * t[i]), N[i]) for v in f]; R = list(zip(A, b, N)) + e(-1, 1) + list(zip(A[::-1], -b[::-1], N[::-1])) + e(0, -1)          # tour de la fente : (ligne, direction, normale)
    p = p + coque(np.array([[c + x * u + z * v for x, z in ((.092, -.150), (.092, .0), (.100, .012), (.116, .016), (.150, .010), (.168, -.014), (.125, -.150))] for c, u, v in R]), "garniture_claire", ferme=True)
    B_ = A.copy(); B_[0] -= .07 * t[0]; B_[-1] += .07 * t[-1]; p = p + coque(np.stack([B_ + x * b + z * N for x, z in ((-.105, -.148), (.105, -.148), (.105, -.132), (-.105, -.132))], 1), "noir_mat")
    p = p + coque(np.array([[pt_qvd(q, v, d) for v, d in ((-.775, -1.670), (-.06, -1.670), (-.06, -1.818), (-.078, -1.818), (-.078, -1.686), (-.775, -1.686))] for q in np.linspace(-.185, 3.235, 5)]), "noir_mat")
    return dict(p=X.lisse(p, 55), nom="PP_BORDS_EMBRASURE", os_=PP, atlas="C", densite=1.2, eclate=(-9, 1, 0), ref="[M] t980_pilote_z [P] poignee_porte_pilote, n964bl_46_pilote", libelle="Bord de l'embrasure de la glace, fente d'air courbe du montant avant et fente de la poignée de maintien")


def placard_limites():
    """plaque des limites d'emploi, sur la pente entre la glace et la crete de l'appui : tole mince a coins ronds [O] manuel, placard 1 : sous la glace avant gauche [M] bouts releves sur t980_pilote_z [P] poignee_porte_pilote, n964bl_46_pilote"""
    A0, A1 = -129.35, -119.85; V = np.r_[V0, V0[:1]]; Y = K.point(V)[:, 1]
    def bas(a): return min(((Y[i] + (Y[i + 1] - Y[i]) * t, V[i, 0] + (V[i + 1, 0] - V[i, 0]) * t) for i in range(len(V) - 1) if (V[i, 1] - a) * (V[i + 1, 1] - a) <= 0 and V[i, 1] != V[i + 1, 1] for t in [(a - V[i, 1]) / (V[i + 1, 1] - V[i, 1])]))[1]
    u0, u1 = bas(-129.0), bas(-121.2); g = _n([u1 - u0, 7.8]); w = np.array([-g[1], g[0]]); lg = (A1 - A0) / g[1]; ha = 1.76; R_ = .24                         # la plaque suit le bord bas de la glace, droit
    ts = np.r_[0, .07, R_, np.linspace(R_, lg - R_, 8)[1:-1], lg - R_, lg - .07, lg]; re = np.r_[R_, .07, 0, np.zeros(6), 0, .07, R_] / ha; S_ = []
    for t, c in zip(ts, re):
        a = A0 + t * g[1]; q = np.array([u0 + (a + 129.0) * g[0] / g[1], a]); h_ = lisse_(a, -121.8, -119.9); hd = -1.50 - .22 * h_; P = K.point(np.r_[[q - .24 * w], [q + .80 * w]], np.array([hd, -2.90 - .05 * h_])); S_.append((P[0] + (P[1] - P[0]) * c, P[1] + (P[0] - P[1]) * c))
    S_ = np.array(S_); m, k = S_[:, 0], S_[:, 1]; n = np.cross(k[6] - m[6], m[9] - m[3]); n = _n(n); n = n if n[0] < 0 else -n; p = coque(np.stack([k, k + .02 * n, m + .02 * n, m], 1), "plaque_alu"); o = (m[6] + k[6]) / 2 * 0 + (m[2] + k[2] + m[-3] + k[-3]) / 4 + .4 * n; x = _n(k[-3] - k[2] + m[-3] - m[2])
    DECORS.append(dict(nom="pp_limites", sur="PP_PLACARD", o=tuple(o), n=tuple(n), x=tuple(_n(x - (x @ n) * n)), l=DE.TAILLES["pp_limites"][0], h=DE.TAILLES["pp_limites"][1], forme="rect", libelle="Placard des limites d'emploi : vitesses, masses, centrage, facteurs de charge", ref="[O] manuel, section 2.9, placard 1"))
    return dict(p=p, nom="PP_PLACARD", os_=PP, atlas="C", densite=1.0, eclate=(-10, 3, 0), ref="[O] manuel, placard 1 [M] t980_pilote_z [P] poignee_porte_pilote", libelle="Plaque des limites d'emploi, sur l'appui sous la glace du pilote")


def details_cadre():
    L = []; fe = Piece(); go = Piece()
    for n, s in zip(("PP_PENE_HAUT", "PP_PENE_AV"), S_RECEPT):                       # gaches dorees : platine, bossage fendu, axe ou se pose le pene [M] n330kt_XF
        v = MV.PENES[n]; M = rep_chant(s, -1.92, .10) @ RX; t = np.linalg.inv(M) @ rep_pene(n) @ [v["bout"][0], v["y"], v["bout"][1], 1]; x, y = float(t[0]) + .07, float(np.clip(t[1], .0, .7))
        c = X.enveloppe([(-.68, -.66, .34), (.66, -.58, .34), (-.66, .50, .34), (.60, .60, .34)], 16); go = go + X.bloc(c, -.03, .11, .025, "or_anodise").T(M); bo = X.bloc(X.enveloppe([(x, y - .40, .42), (x, y + .78, .37)], 18), .09, .46, .05, "or_anodise", trous=[X.enveloppe([(x, y - .02, .25), (x, y + .62, .22)], 14)])
        k = bo.v[:, 2] > .2; bo.v[k, 2] -= .14 * np.clip((bo.v[k, 1] - y) / .9, 0, 1); go = go + bo.T(M) + (tige(.02, .755, .105, 12, "acier_poli", .02) + tige(.40, .49, .155, 12, "acier_poli", .02)).T(M @ tra(x - .07, y + .86, .235) @ rot("X", 90))
        go = go + somme([six_pans(.34, .15, fin="visserie", z0=.10).T(M @ tra(a, b, 0)) for a, b in ((-.72, -.70), (.72, -.62), (-.72, .52), (.68, .62))])
    L.append(dict(p=X.propre(go), nom="PP_GACHES", os_=FU, atlas="D", densite=1.2, eclate=(4, 2, 0), ref="[M] n330kt_XF, ho_pilote, dh_pilote", libelle="Gâches dorées des deux pênes du pan oblique, à quatre boulons, avec leur bossage fendu"))
    for n, (l, h, z) in (("PP_PENE_AR", (1.75, .92, .28)), ("PP_PENE_BAS", (1.35, .90, .24))):    # fentes des penes arriere et bas : boitier noir en saillie sur l'habillage, ou entre le bout du pene
        v = MV.PENES[n]; t = (rep_pene(n) @ [.06, v["y"], v["bout"][1], 1])[:3]; M = sur_cadre(abs_ex(t), float(REL(t[None])[2][0])); fe = fe + X.bloc(X.rect(l, h, .15, pas=30), -.05, z, .03, "plastique_noir", trous=[X.rect(l - .32, h - .30, .08, pas=45)]).T(M) + X.bloc(X.rect(l - .24, h - .22, .08, pas=45), -.05, .012, 0, "noir_mat").T(M)
    M = sur_cadre(44.65, -1.62); fe = fe + X.bloc(X.rect(1.72, 1.02, .30, pas=30), -.05, .09, .03, "peinture_noire").T(M) + tetes(M, [(sx * .62, sy * .30, .085) for sx in (-1, 1) for sy in (-1, 1)], .11) + revolution([(.07, 0), (.07, .21), (.17, .15), (.20, .08), (.20, 0)], 12, "acier_phosphate", seuil=40).T(M)          # ferrure noire a quatre vis
    M = sur_cadre(s_y(14.7, True), -2.12); fe = fe + revolution([(-.03, 0), (-.03, .19), (.035, .19), (.05, .165), (.03, .135), (.03, 0)], 14, "chrome", seuil=40).T(M) + revolution([(.02, 0), (.02, .13), (.055, .11), (.085, .06), (.09, 0)], 12, "vert_vif", seuil=60).T(M)          # petit voyant vert
    fe = fe + anneau_(sur_cadre(26.74, -3.08))
    M = sur_cadre(s_y(1.45, False), -2.18); fe = fe + X.bloc(X.rect(1.65, .62, .17, pas=30), -.07, .025, .012, "anodise_gris").T(M) + tetes(M, [(-.60, -.10, .02), (.60, -.10, .02)], .11)           # equerre du cordon
    M = X.repere(MV.CORDON[0], sur_cadre(s_y(1.64, False), -2.62)[:3, 2], (0, 1.0, 0)); fe = fe + revolution([(-.05, 0), (-.05, .19), (.012, .19), (.022, .165), (.022, 0)], 14, "noir_mat", seuil=40).T(M)
    M = sur_cadre(s_y(2.35, False), -2.90); fe = fe + revolution([(-.02, .41), (-.02, .83), (.02, .85), (.40, .85), (.46, .80), (.46, .47), (.40, .41)], 24, "caoutchouc_noir", ferme=True, seuil=40).T(M) + revolution([(-.02, .345), (-.02, .42), (.52, .42), (.53, .40), (.53, .36)], 20, "alu_brosse", ferme=True, seuil=40).T(M)          # bague de mousse et son tube
    M = sur_cadre(s_y(-2.05, False), -2.42); fe = fe + X.bloc(X.rect(.95, .56, .16, pas=30), -.04, .30, .07, "plastique_noir").T(M) + tetes(M, [(.22, 0, .29)], .10)
    L.append(dict(p=fe, nom="PP_FERRURES_CADRE", os_=FU, atlas="D", densite=1.0, ouvert=1, eclate=(-3, 0, 0), ref="[M] n330kt_XF, ho_pilote, dh_pilote", libelle="Ferrures de l'encadrement : fentes des pênes, ferrure noire à quatre vis, voyant vert, anneau et sa grille, équerre du cordon, bague de mousse"))
    A, B_ = MV.CORDON; k = B_ - A; m = [A + k * t + np.array([0, -.03 * math.sin(math.pi * t), 0]) for t in np.linspace(0, 1, 5)]
    L.append(dict(p=X.balaye(np.array(m), .11, 10, "gaine_verte"), nom="PP_CORDON", os_="PP_CORDON", atlas="D", densite=1.2, eclate=(2, 0, 3), ref="[M] n330kt_XF, n330kt_ml_pil", libelle="Cordon vert tressé qui retient la porte ouverte")); return L


# ================================================================== etiquettes rouges et blanches de l'interieur [O] planche 088 [M] position croisee sur trois photos
def etiquettes():
    for A, lib in ((DE.ARC_PULL, "Étiquette PULL & TURN : sens du levier intérieur"), (DE.ARC_HOLD, "Étiquette HOLD TO UNLOCK, autour du bouton")):
        for i in range(len(A["parts"])):
            m, l, y0, y1 = DE.cadre_arc(A, i); t = m * RAD; Y_ = np.array([math.cos(t), math.sin(t)]); X_ = np.array([math.sin(t), -math.cos(t)]); o = np.array(A["c"]) + Y_ * (y0 + y1) / 2          # plan (a, y)
            DECORS.append(dict(nom="%s_%d" % (A["nom"], i + 1), sur="PP_GARNITURE_BAS", o=(float(x_fond(o[0])) - .25, float(o[1]), float(o[0])), n=(-1.0, 0, 0), x=(0, float(X_[1]), float(X_[0])), l=2 * l, h=y1 - y0, forme="rect", libelle=lib, ref="[O] planche 088 [M]"))
    l, h = DE.TAILLES["pp_hold_pointe"]; DECORS.append(dict(nom="pp_hold_pointe", sur="PP_BAGUE_BOUTON", o=(MV.BOUTON[0] - .6, MV.BOUTON[1] + .985 - h / 2, MV.BOUTON[2]), n=(-1.0, 0, 0), x=(0, 0, 1.0), l=l, h=h, forme="rect", libelle="Pointe rouge de l'étiquette HOLD TO UNLOCK, vers le bouton", ref="[O] planche 088 [P] poignee_porte_pilote"))
    return []

# ================================================================== assemblage
def pieces():
    L = []; q = os.environ.get("PP"); q = q.split(",") if q else None; DECORS[:], LIGNES[:], FEUX[:] = [], [], []
    for nom, f in (("tole", porte_tole), ("tole", caisson), ("cadre", cadre), ("cadre", habillage), ("cadre", seuil), ("charnieres", charnieres), ("poignee", poignee), ("phare", phare), ("leviers", levier_int),
                   ("haut", lambda: garnitures(("haut",))), ("bas", lambda: garnitures(("bas",))), ("acc", lambda: garnitures(("acc",))), ("details", details_porte), ("cadre", details_cadre), ("bas", etiquettes)):
        if q is None or nom in q: L += f()
    return L
