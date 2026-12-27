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

# ================================================================== la ligne du joint : pres de la peau partout, 1,05 in plus profonde derriere les charnieres (bas du montant avant) [M] n330kt_ml_pil, n330kt_XF
PI_ = math.pi
S0 = 12.2                                                                            # origine des boucles : l'arriere du seuil
BAS = (3.4, 12.2)                                                                    # zone du seuil
TRANS = [(102.0, 104.9), (117.6, 120.4)]; PROF = 1.05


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


def d_tube(s): return -.40 - PROF * ch(s)
def d_bride(s): return d_tube(s) - .35


VIS_DOREES = [(12.5, 1), (11.65, 1), (9.84, 1), (3.5, 1), (-1.0, 1), (-6.1, 1), (-10.0, 1)]           # fixations dorees du chant avant (y) [M] photo n330kt_ml_pil


def s_avant(y):
    """abscisse du bord avant de la porte a la hauteur y"""
    d = np.arange(97.0, 121.5, .05); return float(d[np.abs(K.point(au(d)[0])[:, 1] - y).argmin()])


def caisson():
    s = pas_s(pas=3.2); h = ch(s); dc = d_tube(s); db = d_bride(s); y = K.point(au(s)[0])[:, 1]; bas = lisse_(tr_(s), 104.5, 108.5) * (1 - lisse_(tr_(s), 121.5, 126.0)); n = len(s); PR = np.zeros((n, 8, 2)); ea = -.74 + .68 * h; da = dc + .285; fi = -2.15 - .55 * bas
    for i, (e, d) in enumerate(((ea, -.056), (ea, da), (-.80, da), (-.80, db), (fi, db), (fi, db + .06), (-.86, db + .06), (-.86, -.056))): PR[:, i, 0] = e; PR[:, i, 1] = d
    L = [dict(p=file_(s, PR, "peinture_noire", True), nom="PP_CAISSON", os_=PP, atlas="D", densite=.9, eclate=(11, 0, 0), ref="[M] [P]", libelle="Caisson noir de la porte : chant et aile intérieure qui portent le joint et la garniture")]
    a = np.linspace(0, 2 * PI_, 11, endpoint=False); PR = np.stack([np.broadcast_to(-.43 + .32 * np.cos(a), (n, 11)), dc[:, None] + .235 * np.sin(a)], 2)
    L.append(dict(p=X.lisse(file_(s, PR, "cadre_porte_gris", True), 60), nom="PP_JOINT_TUBE", os_=PP, atlas="D", densite=.9, eclate=(8, 0, 0), ref="[M] [P]", libelle="Joint tubulaire gris clair qui s'écrase contre l'encadrement quand la porte est fermée ; il plonge derrière les charnières"))
    vis = X.bombee(.145, "cadmium_jaune", 10) + revolution([(-.02, .19), (.012, .19), (.018, .165), (.018, .10)], 12, "cadmium_jaune")
    q = [s_avant(y) for y, _ in VIS_DOREES] + [float(abscisse([(23.6, 18.7, -121.4)])[0]), float(abscisse([(25.9, 2.76, -143.05)])[0]), 17.0, 28.5, 33.5]
    M = [rep_peau(au([v], -1.0)[0], float(d_bride(v)), dedans=True)[0] for v in q]
    L.append(dict(p=T.seme(vis, M), nom="PP_FIXATIONS", os_=PP, atlas="D", densite=1.2, niv=1, ouvert=1, eclate=(10, 0, 0), ref="[M] [P]", libelle="Fixations dorées du chant de la porte"))
    return L

# ================================================================== encadrement fixe (groupe FUSELAGE)
Y_SEUIL, X_SEUIL = -11.4, 19.5
S_RECEPT, DEMI_REC = (78.2, 91.9), 1.28                                              # receptacles des deux penes du pan oblique, demi-largeur de l'interruption de l'habillage [M] ho_pilote, dh_pilote
Y_CLAIR_AV, Y_CLAIR_AR = 2.6, 12.62                                                  # l'habillage est clair au-dessus, gris ardoise au-dessous [M]
# sections de l'habillage (e, d) : du bord de la bande rivetee (0) a l'arrondi (6) puis au retour sous la garniture de cabine (9) [M] largeurs relevees sur hahf_pilote, n330kt_XF, us_avant
HA = [(-.02, -.88), (-.05, -1.05), (-.08, -1.35), (-.06, -1.80), (.03, -2.15), (.18, -2.45), (.40, -2.66), (.70, -2.78), (1.10, -2.79), (1.15, -2.75)]                    # haut et pan oblique
HB = [(-.02, -.88), (-.07, -1.10), (-.16, -1.60), (-.26, -2.20), (-.33, -2.75), (-.28, -3.12), (-.10, -3.34), (.22, -3.36), (.76, -3.06), (1.15, -2.75)]                  # montant avant, au-dessus des charnieres
HC = [(-.04, -2.10), (-.08, -2.20), (-.16, -2.45), (-.26, -2.75), (-.32, -3.05), (-.26, -3.30), (-.08, -3.46), (.24, -3.44), (.78, -3.10), (1.15, -2.75)]                  # montant avant, a la hauteur des charnieres
HR = [(-.14, -.60), (-.25, -.82), (-.50, -1.40), (-.78, -2.05), (-1.0, -2.60), (-1.06, -2.95), (-.95, -3.22), (-.60, -3.36), (.35, -3.18), (1.15, -2.75)]                  # montant arriere bas : penche comme le chant de la porte
HL = [(-.36, -1.10), (-.42, -1.25), (-.56, -1.60), (-.76, -2.10), (-.90, -2.60), (-.94, -2.95), (-.84, -3.20), (-.50, -3.34), (.40, -3.16), (1.15, -2.75)]                  # montant arriere, bas de la partie claire
HH = [(-.55, -1.86), (-.58, -1.98), (-.62, -2.20), (-.62, -2.55), (-.57, -2.90), (-.42, -3.16), (-.18, -3.30), (.16, -3.28), (.72, -3.02), (1.15, -2.75)]                  # montant arriere haut
HS = [(-.05, -.62), (-.10, -.80), (-.18, -1.20), (-.26, -1.80), (-.33, -2.45), (-.34, -2.90), (-.24, -3.18), (.02, -3.34), (.60, -3.12), (1.15, -2.75)]                    # aux deux bouts du seuil
CLES = [(12.0, HS), (15.5, HS), (24.0, HR), (43.9, HR), (44.6, HL), (46.4, HL), (49.0, HH), (56.6, HH), (59.6, HA), (95.0, HA), (99.0, HB), (102.0, HB), (104.9, HC), (117.6, HC), (120.4, HS), (134.0, HS)]


def habit(s):
    """section de l'habillage a l'abscisse s : (n, 10, 2)"""
    s = tr_(s); x = np.array([c[0] for c in CLES]); A = np.array([c[1] for c in CLES]); i = np.clip(np.searchsorted(x, s, side="right") - 1, 0, len(x) - 2); t = np.clip((s - x[i]) / (x[i + 1] - x[i]), 0, 1); t = (t * t * (3 - 2 * t))[:, None, None]; return A[i] * (1 - t) + A[i + 1] * t


def s_y(y, arriere):
    d = np.arange(20.0, 60.0, .05) if arriere else np.arange(97.0, 121.5, .05); return float(d[np.abs(K.point(au(d)[0])[:, 1] - y).argmin()])


def retour(P, y):
    """trois derniers points et dos : retour sous la garniture de cabine au-dessus de la tablette, bord replie au-dessous"""
    n = len(P); t = lisse_(y, 11.5, 12.5)[:, None]; P = P.copy(); p6 = P[:, 6]
    for i, (e, d) in ((7, (.16, .05)), (8, (.27, .16)), (9, (.30, .36))): P[:, i] = t * P[:, i] + (1 - t) * (p6 + (e, d))
    d1, d2, eb = F.COLLERETTE; u = np.ones((n, 1)); do = [t * (u * (eb, d1)) + (1 - t) * (P[:, 9] + (-.05, .10)), t * (u * (.74, d1)) + (1 - t) * (P[:, 8] + (-.10, .12)), t * (P[:, 5] + (.24, .30)) + (1 - t) * (P[:, 6] + (.10, .14)), P[:, 3] + (.09, .02), P[:, 0] + (.08, .02)]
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
    r = .075; riv = revolution([(-.012, r), (.022, r * .92), (.045, r * .55), (.052, 0)], 7, "gris_boitier", seuil=80); M = []
    for s0, s1 in ((47.5, 57.2), (80.2, 90.2), (93.6, 118.6)):
        z = np.arange(s0, s1, .97); q = habit(z)[:, 0]; l = -.10 - 1.13 * ch(z) - .44; m = np.stack([(q[:, 0] + .012 - .005) / 2, (q[:, 1] - .07 + l) / 2 + .02], 1); M += [rep_chant(v, d, e)[:4, :4] @ rot("X", 180) for v, (e, d) in zip(z, m)]
    L.append(dict(p=p, nom="PP_CADRE", os_=FU, atlas="D", densite=.9, eclate=(3, 0, 0), ref="[M] [P]", libelle="Encadrement de la porte : paroi de la baie peinte en gris ardoise, ferrures des charnières et bande rivetée"))
    L.append(dict(p=T.seme(riv, M), nom="PP_CADRE_RIVETS", os_=FU, atlas="D", densite=.8, niv=1, ouvert=1, eclate=(5, 0, 0), ref="[M] [P]", libelle="Rivets à tête ronde de l'encadrement, au pas de 25 mm"))
    s = pas_s(pas=3.2); h = ch(s); D0 = -.10 - 1.13 * h; k = np.where((s > BAS[0] + TOUR - 1), .62, 1.0); PR = np.zeros((len(s), 11, 2))
    for i, (e, d) in enumerate(((.05, 0), (-.085, -.012), (-.115, -.05), (-.02, -.125), (-.09, -.165), (-.115, -.205), (-.02, -.28), (-.09, -.315), (-.115, -.355), (-.02, -.45), (.05, -.45))): PR[:, i, 0] = np.where(e < 0, e * k, e); PR[:, i, 1] = D0 + d
    L.append(dict(p=X.lisse(file_(s, PR, "joint_caoutchouc", True), 50), nom="PP_CADRE_JOINT", os_=FU, atlas="D", densite=.9, eclate=(5, 0, 0), ref="[M] [P]", libelle="Joint noir à trois lèvres, sur tout le tour de la baie ; il passe derrière les charnières"))
    return L


def habillage():
    """Habillage des montants : clair en haut, gris ardoise en bas, puis fond sombre jusqu'a la garniture basse de la cabine."""
    L = []; s_ar, s_av = s_y(Y_CLAIR_AR, True), s_y(Y_CLAIR_AV, False); cl, gr, fo = Piece(), Piece(), Piece(); dz = DEMI_REC

    def bande(a, b, fin, pas=2.6): s = pas_s(a, b, pas=pas); return file_(s, retour(habit(s), K.point(au(s)[0])[:, 1]), fin)
    for a, b in ((s_ar, S_RECEPT[0] - dz), (S_RECEPT[0] + dz, S_RECEPT[1] - dz), (S_RECEPT[1] + dz, s_av)): cl = cl + bande(a, b, "garniture_claire")
    for a, b in ((S0, s_ar - .03), (s_av + .03, TOUR + BAS[0])): gr = gr + bande(a, b, "gris_boitier", 3.0)
    L.append(dict(p=X.lisse(cl, 45), nom="PP_HABILLAGE_CLAIR", os_=FU, atlas="C", densite=.9, eclate=(-6, 0, 0), ref="[M] [P]", libelle="Habillage clair des montants et du haut de la baie, interrompu au droit des deux gâches"))
    L.append(dict(p=X.lisse(gr, 45), nom="PP_HABILLAGE_GRIS", os_=FU, atlas="C", densite=.8, eclate=(-6, 0, 0), ref="[M] [P]", libelle="Habillage gris ardoise du bas des deux montants"))
    yh = F.Y_TABLETTE + .15; xi = F.X_BAS
    for a, b in ((S0, s_y(yh, True)), (s_y(yh, False), TOUR + BAS[0])):
        s = pas_s(a, b, pas=3.4); q, w, _ = au(s); P = K.point(q); D = K.point(q + .1 * w) - P; D[:, 0] = 0; D /= np.linalg.norm(D, axis=1, keepdims=True); p6 = habit(s)[:, 6]; e0 = p6[:, 0] + .13; A = K.point(q + e0[:, None] * w, p6[:, 1] + .22); V = []
        for de, x in ((0, None), (0, xi - .15), (1.15, xi - .15), (1.15, xi - .01), (.10, xi - .01), (.10, None)):
            v = A + D * ((1.15 - e0) if de == 1.15 else np.full(len(s), de))[:, None]; v[:, 0] = A[:, 0] if x is None else x; V.append(v)
        fo = fo + coque(np.stack(V, 1), "garniture_noire")
    L.append(dict(p=X.lisse(fo, 45), nom="PP_HABILLAGE_FOND", os_=FU, atlas="C", densite=.5, eclate=(-9, 0, 0), ref="[E]", libelle="Joue sombre de la baie, entre l'habillage du montant et la garniture basse de la cabine"))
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
        f = np.array(f); ext = np.array(X.rentre([(x, y) for x, y in f[::-1]] + [], 0)) if False else f; dehors = []
        for i in range(len(f)):
            a = f[max(i - 1, 0)]; b = f[min(i + 1, len(f) - 1)]; v = b - a; v = v / np.linalg.norm(v); dehors.append(f[i] + .06 * np.array([v[1], -v[0]]) * (-1 if np.cross(np.r_[v, 0], [0, 0, 1])[1] > 9 else 1))
        dehors = np.array(dehors); ce = np.array([.1, .1]); dehors = np.where((np.linalg.norm(dehors - ce, axis=1) > np.linalg.norm(f - ce, axis=1))[:, None], dehors, 2 * f - dehors); dehors[0, 1] = f[0, 1]
        po = po + extrusion(list(map(tuple, f)) + list(map(tuple, dehors[::-1])), -.60, .60, fin="noir_mat").T(B)
        cote = [(p0 - .05, d - .058)] + [tuple(v) for v in f[1:]] + [(g + .02, d - .058)]
        for z in (-.60, .55): po = po + extrusion(cote, z, z + .05, fin="noir_mat").T(B)
        po = po + tige(-.56, .56, .15, 16, "acier_poli", .03).T(B)
        tr += [(a, y) for y, a in TR.CHARNIERES[nom][3]]
    v = T.vis_fraisee(.31, "visserie"); po2 = T.seme(v, [m @ rot("Z", 23.0 * i) for i, m in enumerate(rep_peau(ay(tr)))])
    L.append(dict(p=br, nom="PP_BRAS", os_=PP, atlas="D", densite=1.1, eclate=(10, 0, 6), ref="[M] [P]", libelle="Bras de charnière en col de cygne, noirs, face intérieure évidée"))
    for nom, q in plaques: L.append(dict(p=T.tole("PP_BRAS_PLAQUE_" + nom, K, q, d0=.012, d1=.045, maille=(1.2, 2.0), biseau=.015, fin="fuselage_ext", fin_dos="peinture_noire", fin_chant="fuselage_ext", bord=(1.0, 1.6)), nom="PP_BRAS_PLAQUE_" + nom, os_=PP, atlas="D", densite=1.3, eclate=(16, 0, 6), ref="[M] hf_pilote", libelle="Plaque peinte du bras de charnière %s, qui ferme sa poche" % ("haut" if nom == "HAUTE" else "bas")))
    L.append(dict(p=po, nom="PP_POCHES", os_=FU, atlas="D", densite=.8, eclate=(-4, 0, 6), ref="[E] [M]", libelle="Poches des charnières sous la peau, avec leur axe"))
    L.append(dict(p=po2, nom="PP_POCHES_VIS", os_=FU, atlas="D", densite=1.3, niv=1, ouvert=1, eclate=(14, 0, 8), ref="[M] hf_pilote", libelle="Huit vis cruciformes des ferrures de charnière"))
    return L

# ================================================================== relief de la porte : (x, y, a) -> u, a, d, e, w, base du chant, profondeur de la face vue
def tps(Q, z, P, lisse=.004):
    """surface lisse (plaque mince) par des points : Q (n, 2), z (n,), evaluee en P (m, 2)."""
    Q = np.asarray(Q, float); z = np.asarray(z, float); n = len(Q); U = lambda r2: np.where(r2 > 1e-12, .5 * r2 * np.log(np.maximum(r2, 1e-12)), 0.0); c, s = Q.mean(0), Q.std()
    q = (Q - c) / s; A = np.zeros((n + 3, n + 3)); A[:n, :n] = U(((q[:, None] - q) ** 2).sum(2)) + lisse * np.eye(n); A[:n, n] = 1; A[:n, n + 1:] = q; A[n:, :n] = A[:n, n:].T; k = np.linalg.solve(A, np.r_[z, 0, 0, 0]); out = np.empty(len(P))
    for i in range(0, len(P), 40000):
        p = (P[i:i + 40000] - c) / s; out[i:i + 40000] = U(((p[:, None] - q) ** 2).sum(2)) @ k[:n] + k[n] + p @ k[n + 1:]
    return out


# face vue de la garniture : points releves (x, y, a) sur les photos calees [M], completes par des points (a, y, d)
FACE_H = [(17.5, 27.4, -134.1), (22.74, 10.23, -143.73), (23.43, 10.5, -135.26), (21.36, 7.68, -116.17), (22.19, 10.34, -115.94), (22.62, 11.76, -115.81), (23.23, 13.16, -115.74), (21.41, 8.04, -116.11), (21.14, 5.79, -116.37),
          (22.43, 7.35, -143.6), (22.44, 4.4, -142.5), (22.33, 1.4, -141.5), (22.0, -.8, -140.65), (21.3, -2.65, -139.5), (20.95, -2.47, -135.9), (20.6, -4.5, -133.0), (20.45, -7.0, -130.0), (20.24, -10.27, -125.74), (20.5, -4.0, -127.0), (20.5, 0.0, -126.5), (20.9, 2.5, -131.0), (20.75, 1.0, -119.0), (20.6, -8.0, -119.0)]
FACE_D = [(-144.3, 12.0, -3.45), (-144.3, 15.0, -3.45), (-144.3, 20.0, -3.20), (-144.2, 24.5, -3.0), (-142.5, 27.3, -2.95), (-138.0, 27.6, -2.95), (-130.0, 24.3, -2.75), (-126.0, 21.6, -2.80), (-122.0, 18.9, -2.90), (-119.0, 16.6, -2.90), (-130.0, 9.6, -2.80), (-130.0, 11.4, -2.80), (-125.0, 8.75, -3.6), (-124.5, 10.4, -3.5), (-135.0, 12.3, -2.62), (-140.0, 13.0, -3.0), (-119.5, 9.3, -4.1)]
CHANT_S = [(0.0, -1.95), (2.5, -1.95), (6.0, -1.75), (12.5, -1.5), (17.0, -1.15), (24.0, -1.10), (60.0, -1.10), (72.0, -1.10), (80.0, -1.30), (92.0, -1.35), (99.0, -1.42), (105.0, -1.45), (107.5, -1.60), (110.5, -1.90), (TOUR, -1.95)]      # retrait de la base du chant de garniture (e a d = -.72) le long du contour [M]


class Relief:
    """Tables : 2D sur la peau au pas de .125 in, puis 3D dans H au pas de .25 in, lues par interpolation lineaire. Une lecture coute huit prises, quel que soit le champ."""
    CH = ("u", "a", "d", "e", "w", "eb", "D", "db")

    def __init__(self):
        self.u = np.arange(-20.0, 28.01, .125); self.a = np.arange(-150.0, -111.4, .125); U_, A_ = np.meshgrid(self.u, self.a, indexing="ij"); G = np.stack([U_.ravel(), A_.ravel()], 1); f = U_.shape; self.f = f; self.cle = np.r_[np.array(FACE_H).ravel(), np.array(FACE_D).ravel(), np.array(CHANT_S).ravel(), K.point(C0).ravel(), V0.ravel(), np.array(TRANS).ravel(), PROF, 4]
        self.o = np.array([14.0, -15.0, -149.0]); self.n = np.array([55, 187, 147]); h = self.h = .25; cache = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(F.__file__))), "travail", "porte_pilote", "relief.npz")
        garde = os.environ.get("PP_CACHE") == "1"                                     # pour les essais seulement : table gardee dans le dossier de travail (50 Mo), refaite si une cote a change
        if garde and os.path.exists(cache):
            try:
                with np.load(cache) as z:
                    if len(z["cle"]) == len(self.cle) and np.abs(z["cle"] - self.cle).max() < 1e-9: self.t2, self.t2b, self.t3 = z["t2"], z["t2b"], z["t3"]; return
            except Exception: pass
        Xp = K.point(G).reshape(*f, 3); Eu, Ea = np.gradient(Xp, .125, axis=0), np.gradient(Xp, .125, axis=1); N = np.cross(Eu, Ea); N /= np.linalg.norm(N, axis=2, keepdims=True); N *= np.sign((N * (Xp - [0, 8, 0]) * [1, 1, 0]).sum(2, keepdims=True)); self.t2 = np.concatenate([Xp, N, Eu, Ea], 2).astype(np.float32)
        i = np.concatenate([((g[:, None] - CF) ** 2).sum(2).argmin(1) for g in np.array_split(G, 60)]); ve = epure(V0); e = T.distance(G, CE) * np.where(T.dedans(G, CE), -1, 1); w = T.distance(G, ve) * np.where(T.dedans(G, ve), -1, 1); eb = np.interp(LS[i], *np.array(CHANT_S).T); db = d_bride(LS[i]) - .02
        q = self.inverse(np.array(FACE_H)); D = tps(np.r_[q[:, :2], ay([(p[0], p[1]) for p in FACE_D])], np.r_[q[:, 2], [p[2] for p in FACE_D]], G); self.t2b = np.stack([e, w, eb, D, db], 1).reshape(*f, 5).astype(np.float32); g = [self.o[k] + np.arange(self.n[k]) * h for k in range(3)]; P = np.stack(np.meshgrid(*g, indexing="ij"), -1).reshape(-1, 3); 
        with ThreadPoolExecutor(6) as ex: r = np.concatenate(list(ex.map(self.inverse, np.array_split(P, 36))))
        self.t3 = np.concatenate([r, self.lit2(self.t2b, r[:, :2])], 1).reshape(*self.n, 8).astype(np.float32)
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
    return _REL[0](P)

# ================================================================== assemblage
def pieces():
    L = []; q = os.environ.get("PP"); q = q.split(",") if q else None; DECORS[:], LIGNES[:], FEUX[:] = [], [], []
    for nom, f in (("tole", porte_tole), ("tole", caisson), ("cadre", cadre), ("cadre", habillage), ("cadre", seuil), ("charnieres", charnieres)):
        if q is None or nom in q: L += f()
    return L
