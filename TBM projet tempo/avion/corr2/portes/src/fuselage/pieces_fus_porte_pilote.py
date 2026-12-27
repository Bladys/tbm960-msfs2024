# -*- coding: utf-8 -*-
"""Module `porte_pilote` : porte d'acces du pilote (groupe PORTE_PILOTE), son encadrement et ses charnieres (groupe FUSELAGE), leviers, bouton, penes, cordon.
Tout est dessine dans l'etat FERME, repere H = (x, y, a) en pouces.
  (u, a) : carte de tolerie K (theta0 = 85) ; e : ecart au contour de la porte (negatif = dans la baie) ; d : hauteur sur la peau (negatif = dans le fuselage) ; w : ecart au contour de la glace (positif = hors de la glace)
  s : abscisse le long du contour de la porte, sens direct vu de dehors : bas avant (0), bas (3 a 12), pan arriere bas (12 a 40), arriere (40 a 60), haut (62 a 74), pan oblique (76 a 95), avant (98 a 119)
Formes mesurees sur les photos calees ho_pilote, dh_pilote, hf_pilote et sur trois photos calees par moi (t980_pilote_z, n330kt_ml_pil, hls_vyb), et sur la figure du manuel (g980_pil).
Construction partielle pour les essais : variable d'environnement PP=tole,cadre,charnieres,leviers,phare,haut,bas,accoudoir,details."""
import os, math, time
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


def gobelet(C, z0, z1, fin, trou=None):
    """creux borgne vu de l'interieur : paroi de z0 (fond) a z1 (ouverture) et fond, normales vers le vide ; trou : ouverture laissee dans le fond"""
    C = [tuple(q) for q in C]; C = C if aire(C) > 0 else C[::-1]; m = len(C); p = Piece(); V = [(x, y, z0) for x, y in C] + [(x, y, z1) for x, y in C]; F_, U, a = [], [], 0.0
    for i in range(m):
        j = (i + 1) % m; l = math.dist(C[i], C[j]); F_.append((j, i, m + i, m + j)); U.append([(6000 + a + l, 0), (6000 + a, 0), (6000 + a, z1 - z0), (6000 + a + l, z1 - z0)]); a += l
    p.ajoute(V, F_, U, fin); e = extrusion(C, z0 - 1.0, z0, trous=[trou] if trou else [], fin=fin); n = m + (len(trou) if trou else 0); k = [i for i, f in enumerate(e.f) if all(v < n for v in f)]; f = Piece(); f.v = e.v; f.f = [e.f[i] for i in k]; f.uv = [e.uv[i] for i in k]; f.m = [fin] * len(k); return p + X.propre(f)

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


def stade(l, h, cx=0.0, cy=0.0, n=20):
    r = h / 2; a = np.linspace(-90, 90, n) * RAD; D = np.stack([cx + l / 2 - r + r * np.cos(a), cy + r * np.sin(a)], 1); return np.r_[D, np.stack([cx - l / 2 + r - r * np.cos(a), cy - r * np.sin(a)], 1)]


M_POI = rep_poignee(); CX_POI = STADE[0] / 2 - .94                                   # la cuvette commence .94 in devant le pivot
PHARE_H = np.array([26.0, -5.40, -128.43])                                           # phare de givre [M]
M_PH = T.reperes(K, K.de_points(PHARE_H[None]), 0.0, (0.0, 1.0))[0]; PHARE_L = (1.32, 1.50)          # fenetre du phare : X vers le nez, Y vers le haut


def porte_tole():
    trous = [F.dans(K, "vitre_pilote", F.JEU), plat(M_POI, stade(*STADE, cx=CX_POI)), plat(M_PH, X.rect(*PHARE_L, .30, pas=15))]
    o = T.tole("PP_PEAU", K, F.panneau("pilote")[1], trous=trous, d0=-F.EP_PEAU, d1=0.0, maille=(1.5, 4.4), biseau=.02, fin="fuselage_ext", fin_dos="peinture_noire", fin_chant="peinture_noire", bord=(1.3, 3.6))
    return [dict(p=o, nom="PP_PEAU", os_=PP, atlas="D", densite=1.3, eclate=(16, 0, 0), ref="[M]", libelle="Tôle extérieure de la porte d'accès du pilote, percée pour la glace, la poignée et le phare de givre")]


# joint tubulaire : demi-axes .30 (vers la baie) et .28 (en profondeur) ; aile du caisson : au ras du joint a l'arriere, loin sous lui derriere les charnieres [M] bandes redressees de t980_pilote_z et n330kt_ml_pil
D_BRIDE = [(S0, -.62), (16.0, -.58), (54.0, -.58), (57.5, -.68), (72.0, -.68), (97.0, -.73), (128.0, -.75), (S0 + TOUR, -.62)]


def d_tube(s): return -.33 - PROF * ch(s)
def d_bride(s): h = ch(s); return (1 - h) * np.interp(tr_(s), *np.array(D_BRIDE).T) - 1.80 * h


VIS_DOREES = [(87.23, -.70), (98.64, -1.06), (99.79, -1.04), (101.80, -1.06), (108.82, -.86), (113.43, -.88), (118.44, -1.02), (123.56, -.86)]           # fixations dorees de l'aile du caisson, pan oblique, avant et coin du bas : (s, e) [M] n330kt_ml_pil


def caisson():
    s = pas_s(pas=3.4, tol=.024, fin=.6); h = ch(s); dc = d_tube(s); db = d_bride(s); y = K.point(au(s)[0])[:, 1]; bas = lisse_(tr_(s), 104.5, 108.5) * (1 - lisse_(tr_(s), 121.5, 126.0)); n = len(s); PR = np.zeros((n, 8, 2)); ea = -.60 + .40 * h; da = dc + .15 + .10 * h; fi = -2.15 - .55 * bas          # levre a .10 sous la peau, loin de la face vue meme dans les coins tres galbes
    for i, (e, d) in enumerate(((ea, -.10), (ea, da), (-.64, da), (-.64, db), (fi, db), (fi, db + .06), (-.86, db + .06), (-.86, -.10))): PR[:, i, 0] = e; PR[:, i, 1] = d
    L = [dict(p=file_(s, PR, "peinture_noire", True), nom="PP_CAISSON", os_=PP, atlas="D", densite=.9, eclate=(11, 0, 0), ref="[M] [P]", libelle="Caisson noir de la porte : chant et aile intérieure qui portent le joint et la garniture")]
    s = pas_s(pas=4.0, tol=.025, fin=.6); n = len(s); dc = d_tube(s); a = np.linspace(0, 2 * PI_, 8, endpoint=False) + PI_ / 8; PR = np.stack([np.broadcast_to(-.37 + .315 * np.cos(a), (n, 8)), dc[:, None] + .295 * np.sin(a)], 2)
    L.append(dict(p=X.lisse(file_(s, PR, "cadre_porte_gris", True), 60), nom="PP_JOINT_TUBE", os_=PP, atlas="D", densite=.9, eclate=(8, 0, 0), ref="[M] [P]", libelle="Joint tubulaire gris clair qui s'écrase contre l'encadrement quand la porte est fermée ; il plonge derrière les charnières"))
    return L


def fixations():
    """fixations dorees sur l'aile du caisson, visibles entre le joint et la garniture du chant avant [M] n330kt_ml_pil"""
    vis = revolution([(-.02, .185), (.014, .18), (.02, .13), (.085, .10), (.095, 0)], 8, "cadmium_jaune", seuil=50); return T.seme(vis, [rep_peau(au([v], e)[0], float(d_bride(v)), dedans=True)[0] for v, e in VIS_DOREES])

# ================================================================== encadrement fixe (groupe FUSELAGE)
Y_SEUIL, X_SEUIL = -11.4, 19.5
S_RECEPT, DEMI_REC = (78.14, 90.65), 1.30                                              # receptacles des deux penes du pan oblique, demi-largeur de l'interruption de l'habillage [M] ho_pilote, dh_pilote
DEMI_BANDE, RANG_BANDE = .90, 4.8                                                    # l'habillage continue derriere la gache par une bande de .55 in de large, du rang RANG_BANDE de sa section jusqu'a la crete ; demi-largeur de l'ouverture du cote de la cabine [M] n330kt_XF
Y_CLAIR_AV, Y_CLAIR_AR = 2.6, 12.62                                                  # l'habillage est clair au-dessus, gris presque noir au-dessous [M]
Y_JOUE_AV = 2.0                                                                      # haut de la joue sombre du montant avant : rien au-dessus ne cache la planche de bord [M] n330kt_XF, ho_pilote
# sections de l'habillage (e, d) : du bord de la bande rivetee (0) a l'arrondi (6) puis au retour sous la garniture de cabine (9) [M] largeurs relevees sur hahf_pilote, n330kt_XF, us_avant
HA = [(-.02, -.88), (-.05, -1.05), (-.08, -1.35), (-.06, -1.80), (.03, -2.15), (.18, -2.45), (.40, -2.66), (.70, -2.78), (1.10, -2.79), (1.15, -2.75)]                    # haut et pan oblique
HT = [(-.02, -.88), (-.05, -1.02), (-.05, -1.24), (.04, -1.50), (.33, -1.82), (.61, -2.12), (.85, -2.38), (1.03, -2.58), (1.12, -2.715), (1.15, -2.75)]                  # haut : linteau horizontal a y 27,70, comme le chant de la porte qui sort a l'horizontale ; crete de la porte relevee sur t980_pilote_z
HV = [(.09, -.88), (.15, -1.02), (.235, -1.24), (.35, -1.50), (.52, -1.82), (.69, -2.12), (.87, -2.38), (1.04, -2.58), (1.12, -2.715), (1.15, -2.75)]                  # coin haut arriere : degage du coin de la garniture, qui sort en montant [M] bande claire plus large sur hahf_pilote et n960dh_pilote
HB = [(-.02, -.88), (-.07, -1.10), (-.16, -1.60), (-.26, -2.20), (-.33, -2.75), (-.28, -3.12), (-.10, -3.34), (.22, -3.36), (.76, -3.06), (1.15, -2.75)]                  # montant avant, au-dessus des charnieres
HC = [(-.04, -2.10), (-.08, -2.20), (-.16, -2.45), (-.26, -2.75), (-.32, -3.05), (-.26, -3.30), (-.08, -3.46), (.24, -3.44), (.78, -3.10), (1.15, -2.75)]                  # montant avant, a la hauteur des charnieres
HR = [(-.12, -.60), (-.16, -.90), (-.24, -1.50), (-.34, -2.30), (-.45, -3.20), (-.56, -4.15), (-.60, -4.72), (-.44, -5.02), (.35, -4.40), (1.15, -2.75)]                  # montant arriere bas : large joue ou s'ouvre la grille du haut-parleur [M] hahf_pilote
HL = [(-.36, -1.10), (-.42, -1.25), (-.56, -1.60), (-.76, -2.10), (-.90, -2.60), (-.94, -2.95), (-.84, -3.20), (-.50, -3.34), (.40, -3.16), (1.15, -2.75)]                  # montant arriere, bas de la partie claire
HH = [(-.55, -1.86), (-.58, -1.98), (-.62, -2.20), (-.62, -2.55), (-.57, -2.90), (-.42, -3.16), (-.18, -3.30), (.16, -3.28), (.72, -3.02), (1.15, -2.75)]                  # montant arriere haut
HS = [(-.05, -.62), (-.10, -.80), (-.18, -1.20), (-.26, -1.80), (-.33, -2.45), (-.34, -2.90), (-.24, -3.18), (.02, -3.34), (.60, -3.12), (1.15, -2.75)]                    # aux deux bouts du seuil
CLES = [(12.0, HS), (15.5, HS), (21.0, HR), (41.0, HR), (44.6, HL), (46.4, HL), (49.0, HH), (54.8, HH), (60.6, HV), (62.0, HV), (66.8, HT), (71.0, HT), (74.5, HA), (95.0, HA), (99.0, HB), (102.0, HB), (104.9, HC), (117.6, HC), (120.4, HS), (134.0, HS)]


def habit(s):
    """section de l'habillage a l'abscisse s : (n, 10, 2)"""
    s = tr_(s); x = np.array([c[0] for c in CLES]); A = np.array([c[1] for c in CLES]); i = np.clip(np.searchsorted(x, s, side="right") - 1, 0, len(x) - 2); t = np.clip((s - x[i]) / (x[i + 1] - x[i]), 0, 1); t = (t * t * (3 - 2 * t))[:, None, None]; P = A[i] * (1 - t) + A[i + 1] * t; an, jo = lisse_(s, 22.0, 24.2) * (1 - lisse_(s, 28.9, 31.0)), lisse_(s, 14.5, 16.5) * (1 - lisse_(s, 24.0, 26.0))
    for k, a, b in ((3, .16, 0), (4, .21, .02), (5, .21, .12), (6, .16, .13), (7, .06, .08)): P[:, k, 0] += np.maximum(a * an, b * jo)          # joue creusee derriere l'anneau d'air, et en retrait en face du coin arriere bas de la garniture
    return P


def s_y(y, arriere):
    d = np.arange(20.0, 60.0, .05) if arriere else np.arange(97.0, 121.5, .05); return float(d[np.abs(K.point(au(d)[0])[:, 1] - y).argmin()])


S_CORDON = s_y(1.45, False)                                                          # echancrure de l'habillage gris d'ou sort le cordon de retenue [P] n330kt_XF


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


def pas_clair():
    """abscisses de l'habillage clair, les memes pour la paroi qui le borde : les deux surfaces, tres proches, ne se croisent pas."""
    a, b = s_y(Y_CLAIR_AR, True), s_y(Y_CLAIR_AV, False); g = np.r_[np.linspace(DEMI_REC, DEMI_BANDE, max(2, math.ceil((DEMI_REC - DEMI_BANDE) / .15) + 1)), .35 * DEMI_BANDE]
    return pas_s(a, b, pas=1.9, tol=.014, fin=.55, plus=[c + e * v for c in S_RECEPT for e in (-1, 1) for v in g] + list(np.arange(54.8, 67.0, .61)))


def cadre():
    L = []; en = []
    for c in S_CH: en += [c - .545, c - .53, c + .53, c + .545]                                                              # entailles ou passent les bras
    s = pas_s(pas=3.4, tol=.02, plus=en, fin=.55); zc = pas_clair(); zc = zc[(zc > zc[1] + .01) & (zc < S_RECEPT[0] - DEMI_REC - .01)]; s = np.sort(np.r_[s[(s < zc[0] - .3) | (s > zc[-1] + .3)], zc])
    h = ch(s); P0 = habit(s)[:, 0]; gc = .040 + .1 * np.maximum(P0[:, 0] + .02, 0); D0 = -.10 - 1.13 * h; bas = (s > BAS[0] + TOUR); ent = np.any([np.abs(s - c) < .535 for c in S_CH], 0); n = len(s); PR = np.zeros((n, 7, 2)); ha = np.where(ent, -.72, -.056)
    P0 = np.where(bas[:, None], (.06, -.62), P0)
    for i, (e, d) in enumerate(((.03, ha), (.025, np.minimum(D0, ha - .01)), (-.005, D0 - .44), (P0[:, 0] + gc, P0[:, 1] - .07), (P0[:, 0] + gc + .028, P0[:, 1] - .07), (.09, D0 - .44), (.09, ha))): PR[:, i, 0] = e; PR[:, i, 1] = d
    p = file_(s, PR, "fond_vis", True)                                                                                       # paroi presque noire [M] F-HAHF, 960 blanc, N960DH
    for c, (a, b) in zip(S_CH, ((1.30, 1.95), (1.55, 1.35))):                                                               # ferrure usinee de chaque charniere, plaquee sur la paroi : son bord fait un petit relief [M] n330kt_XF
        z = np.array([c - a, c - .56, c - .545, c + .545, c + .56, c + b]); z = np.sort(np.r_[z, (c - a + c - .56) / 2, (c + b + c + .56) / 2]); e2 = np.abs(z - c) < .55; u = np.where(e2, -.735, -.066); PR = np.zeros((len(z), 4, 2)); fo = -.80 - .02 * np.arange(len(z))
        for i, (e, d) in enumerate(((.045, u), (.002, u), (.002, fo), (.045, fo))): PR[:, i, 0] = e; PR[:, i, 1] = d
        p = p + file_(z, PR, "fond_vis")
    for c in S_RECEPT:                                                                                                      # fond visible derriere les receptacles
        z = np.linspace(c - 1.6, c + 1.6, 4); p = p + file_(z, [(.10, -.84), (.10, -1.36), (.36, -1.96), (.42, -2.30), (.52, -2.52), (.71, -2.70), (.76, -2.65), (.57, -2.47), (.48, -2.28), (.42, -1.93), (.16, -1.33), (.16, -.84)], "fond_vis")          # il s'enfonce sous les ailes pliees de la gache, puis suit l'habillage par derriere
    r = .075; riv = revolution([(-.012, r), (.030, r * .74), (.050, 0)], 6, "fond_vis", seuil=80); M = []
    for s0, s1 in ((47.5, 57.2), (80.2, 89.5), (93.6, 118.6)):
        z = np.arange(s0, s1, .97); z = z[np.abs(z - S_CORDON) > .95]; q = habit(z)[:, 0]; l = -.10 - 1.13 * ch(z) - .44; m = np.stack([(q[:, 0] + .040 - .005) / 2, (q[:, 1] - .07 + l) / 2 + .02], 1); M += [rep_chant(v, d, e)[:4, :4] @ rot("X", 180) for v, (e, d) in zip(z, m)]
    L.append(dict(p=garde_sens(p + T.seme(riv, M)), nom="PP_CADRE", os_=FU, atlas="D", densite=.9, ouvert=1, eclate=(3, 0, 0), ref="[M] [P]", libelle="Encadrement de la porte : paroi de la baie peinte en gris presque noir, ferrures des charnières et bande de rivets à tête ronde au pas de 25 mm"))
    s = pas_s(pas=3.8, tol=.022, fin=.6); h = ch(s); D0 = -.10 - 1.13 * h; k = np.interp(s, [102.0, 106.0, 114.0, 118.0, 121.0], [1.0, .8, .7, .5, .62]); PR = np.zeros((len(s), 9, 2))
    for i, (e, d) in enumerate(((.05, 0), (-.11, -.03), (-.02, -.125), (-.11, -.185), (-.02, -.28), (-.11, -.335), (-.07, -.40), (-.02, -.45), (.05, -.45))): PR[:, i, 0] = np.where(e < 0, e * k, e); PR[:, i, 1] = D0 + d
    L.append(dict(p=X.lisse(file_(s, PR, "joint_caoutchouc", True), 50), nom="PP_CADRE_JOINT", os_=FU, atlas="D", densite=.9, eclate=(5, 0, 0), ref="[M] [P]", libelle="Joint noir à trois lèvres, sur tout le tour de la baie ; il passe derrière les charnières"))
    return L


def ouvre(s, PR, centres=S_RECEPT, demi=DEMI_REC, fond=DEMI_BANDE, rang=RANG_BANDE):
    """section de l'habillage echancree devant les gaches : au milieu de l'ouverture il ne reste que la bande du cote de la cabine ; les points sautes se rangent sur la tranche, qui reste fermee.
    demi, fond : demi-largeurs de l'echancrure au bord et au fond ; rang : point de la section ou elle s'arrete"""
    PR = PR.copy(); D1 = [float(np.interp(rang, np.arange(10), PR[i, :10, 1])) for i in range(len(s))]
    for i, v in enumerate(s):
        t = min(max((demi - min(abs(v - c) for c in centres)) / (demi - fond), 0.0), 1.0)
        if t <= 1e-6: continue
        P = PR[i].copy(); r = float(np.interp(-(P[0, 1] + (D1[i] - P[0, 1]) * t), -P[:7, 1], np.arange(7))); j = min(int(r), 5); q = P[j] + (r - j) * (P[j + 1] - P[j]); n = max(1, math.ceil(r)); ep = np.array([.08, .02]) + t * np.array([-.01, .07])
        for m in range(n): PR[i, m] = q + ep * (.85 * (1 - m / (n - 1)) if n > 1 else 0)
        PR[i, 14] = q + ep
        if r > 2.7: b = P[12] + t * (q + ep + (.16, -.10) - P[12]); PR[i, 12] = b; PR[i, 13] = (q + ep + b) / 2
    return PR


MUR_AV_A, MUR_AV_X = -149.88, ((-14.5, -8.5, -2.5, 3.5, 6.5, 9.5), (21.21, 21.57, 22.02, 22.46, 22.66, 22.85))          # bout avant du mur bas de la cabine (CABINE_MUR_BAS_G) : a, puis |x| selon y [D]


def habillage():
    """Habillage des montants : clair en haut, gris presque noir en bas, puis fond sombre jusqu'a la garniture basse de la cabine."""
    L = []; s_ar, s_av = s_y(Y_CLAIR_AR, True), s_y(Y_CLAIR_AV, False); cl, gr, fo = Piece(), Piece(), Piece()

    def bande(a, b, fin, pas=2.6, ec=None):
        plus = [c + e * v for c in ec[0] for e in (-1, 1) for v in np.r_[np.linspace(ec[1], ec[2], max(2, math.ceil((ec[1] - ec[2]) / .15) + 1)), .35 * ec[2]]] if ec else (); s = pas_clair() if fin == "garniture_claire" else pas_s(a, b, pas=pas, tol=.02, fin=.55, plus=plus); PR = retour(habit(s), K.point(au(s)[0])[:, 1]); return file_(s, ouvre(s, PR, *ec) if ec else PR, fin)
    cl = bande(s_ar, s_av, "garniture_claire", ec=(S_RECEPT, DEMI_REC, DEMI_BANDE, RANG_BANDE))          # une seule piece : elle passe derriere les gaches
    for a, b in ((S0, s_ar - .03), (s_av + .03, TOUR + BAS[0])): gr = gr + bande(a, b, "fond_vis", 3.4, ec=((S_CORDON,), .21, .17, 1.88) if a > 60 else None)          # a l'avant, echancrure d'ou sort le cordon
    L.append(dict(p=X.lisse(cl, 45), nom="PP_HABILLAGE_CLAIR", os_=FU, atlas="C", densite=.9, eclate=(-6, 0, 0), ref="[M] [P]", libelle="Habillage clair des montants et du haut de la baie, échancré au droit des deux gâches ; une bande continue derrière elles"))
    yh = F.Y_TABLETTE + .15; xi = F.X_BAS
    for a, b in ((S0, s_y(yh, True)), (s_y(Y_JOUE_AV, False), TOUR + BAS[0])):                                               # a l'avant, la joue s'arrete sous la planche de bord, dont la colonne gauche se voit de la porte ouverte [M] n330kt_XF
        s = pas_s(a, b, pas=3.8, tol=.03, fin=.7); q, w, _ = au(s); P = K.point(q); D = K.point(q + .1 * w) - P; D[:, 0] = 0; D /= np.linalg.norm(D, axis=1, keepdims=True); p6 = habit(s)[:, 6]; e0 = p6[:, 0] + .13; A = K.point(q + e0[:, None] * w, p6[:, 1] + .22); V = []
        wy = .10 + .90 * lisse_(-P[:, 1], -Y_JOUE_AV, 2.6) if a > 60 else np.ones(len(s))                                    # a l'avant elle s'elargit en biseau vers le bas
        for de, x in ((0, None), (0, xi - .15), (1.15, xi - .15), (1.15, xi + .45), (.10, xi + .45), (.10, None)):          # dos a .6 in de la face vue : les facettes de ces deux nappes gauches ne se croisent plus
            v = A + D * ((1.15 - e0) * wy if de == 1.15 else np.full(len(s), de))[:, None]; v[:, 0] = A[:, 0] if x is None else A[:, 0] + (x - A[:, 0]) * wy
            if a <= 60 and de == 1.15: v[:, 2] = MUR_AV_A; v[0, 1] = -15.4; v[:, 0] = np.interp(v[:, 1], *MUR_AV_X) + (.02 if x < xi - .1 else .62)          # a l'arriere elle va jusqu'au bout avant du mur bas de la cabine, et jusqu'au plancher : l'appret vert de la peau ne se voit plus derriere le siege
            V.append(v)
        fo = fo + coque(np.stack(V, 1), "garniture_noire")
    L.append(dict(p=X.lisse(gr + fo, 45), nom="PP_HABILLAGE_GRIS", os_=FU, atlas="C", densite=.8, eclate=(-6, 0, 0), ref="[M] [P] ; joue sombre [E]", libelle="Habillage gris presque noir du bas des deux montants, et joue sombre jusqu'à la garniture basse de la cabine"))
    return L


def seuil():
    """Seuil plat, tole nue, qui recoit le marchepied ; bord releve sous le joint, nez vers la cabine."""
    s = np.linspace(TOUR + BAS[0] - .22, TOUR + BAS[1] + .22, 12); q, w, _ = au(s, .02); P = K.point(q, -.30); a = P[:, 2]; xe = P[:, 0]; n = len(a); y = Y_SEUIL; V = []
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
    """Plan (p, z) d'une charniere : p vers l'arriere, z dehors, l'axe en (0, 0). Jeux verifies en rotation : bout arrondi a .34 in au moins de l'arete avant de la tole pendant la course, plaque a .09 in (haute) et .07 in (basse) porte grande ouverte.
    L'entaille est ouverte jusqu'a la porte : le bras y passe tout droit, sous une plaque peinte affleurante qui rejoint la tole de la porte par un trait fin, et s'ancre dans le caisson [M] n330kt (kt_pilote), n330kt_XF."""
    br, po, tr = Piece(), Piece(), []; L = []; plaques = []
    # corps du bras ; face interieure evidee (centre, angle) ; g : bord de la tole de la porte ; bout arrondi : debut a la peau, pointe avant (fente noire de .24 in devant elle), hauteur de la pointe
    for nom, p0, corps, ens, g, (xa, xn, zn) in (("HAUTE", -.90, _arc(.40, 95, 262, 9) + [(.28, -.33), (.62, -.23), (1.16, -.06), (1.80, -.06), (1.80, .411)], (.66, -.16, 20.0), 1.549, (-.20, -.66, .04)), ("BASSE", -1.36, [(-.60, .693), (-.60, .50)] + _arc(.40, 165, 262, 7) + [(.28, -.32), (.62, -.13), (1.03, .20), (1.70, .20), (1.70, .693)], (.60, -.06, 41.0), 1.441, (-.66, -1.12, .30))):
        M = charn(nom); z0 = z_peau(M, .6, 0.0); k = (z_peau(M, .6, .5) - z_peau(M, .6, -.5)); B = np.eye(4); B[:3, 0], B[:3, 1], B[:3, 2], B[:3, 3] = M[:3, 0], M[:3, 2], -(M[:3, 1] + k * M[:3, 2]), M[:3, 3] + (z0 - (.469 if nom == "HAUTE" else .753)) * M[:3, 2]; zs = .469 if nom == "HAUTE" else .753
        br = br + X.bloc(corps[::-1], -.49, .49, .05, "peinture_noire", bas=.05).T(B)                                    # corps
        nz = [(xa - (xa - xn) * math.sin(v * RAD), zn + (zs - zn) * math.cos(v * RAD)) for v in (0, 14, 30, 46, 62, 78, 90)] + [(xn + .02, zn - .12)]; nz = [(xa + .015, zs + .0015)] + nz          # il recouvre a peine le bord de la plaque : une seule surface a l'oeil
        tg = np.gradient(np.array(nz), axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); br = br + X.lisse(extrusion(nz + [tuple(q + .05 * np.array([-v[1], v[0]])) for q, v in zip(np.array(nz), tg)][::-1], -.52, .52, fin="fuselage_ext"), 50).T(B)          # bout arrondi, peint comme l'avion, dans la suite de la plaque, qui plonge dans la poche [M] n330kt (kt_pilote)
        c, zf, an = ens; I = B @ tra(c, zf, 0) @ rot("Z", an) @ rot("X", 90); br = br + X.bloc(X.rect(1.02, .94, .10), -.02, .085, .02, "peinture_noire", trous=[stade(.70, .42, n=8)]).T(I)       # face interieure evidee
        d = zs          # plaque peinte affleurante, dans le plan de la peau : du bout arrondi jusqu'a la tole de la porte (jeu de .004 : on ne voit que le trait des deux biseaux), jeu de .04 de chaque cote de l'entaille
        s = S_CH[nom == "BASSE"] + np.linspace(-.9, .9, 19); ar = K.point(au(s, .004)[0]); y = (ar - M[:3, 3]) @ M[:3, 1]; o = np.argsort(y); ar = [np.array([np.interp(v, y[o], ar[o, i]) for i in range(3)]) for v in (-.52, 0.0, .52)]
        q = np.array([(M @ [xa, v, z_peau(M, .6, 0) + k * v, 1])[:3] for v in (.52, -.52)] + ar); plaques.append((nom, K.de_points(q)))
        # poche : fond et cotes, ouverte vers la baie par l'entaille de la paroi
        f = [(p0 - .04, d - .058), (p0 - .04, -.42), (-.62, -.80), (.40, -.80), (1.05, d - .79), (g - .01, d - .735)] if nom == "HAUTE" else [(p0 - .04, d - .058), (p0 - .04, -.80), (-1.0, -1.30), (.50, -1.30), (.78, -.60), (1.04, d - .79), (g - .01, d - .735)]
        f = np.array(f); ce = np.array([.1, .1])

        def hors(k):                                                                 # la ligne du fond, repoussee de k vers le dehors de la poche
            r = []
            for i in range(len(f)):
                v = _n(f[min(i + 1, len(f) - 1)] - f[max(i - 1, 0)]); q = f[i] + k * np.array([v[1], -v[0]]); r.append(q if np.linalg.norm(q - ce) > np.linalg.norm(f[i] - ce) else 2 * f[i] - q)
            r = np.array(r); r[0, 1] = f[0, 1]; return r
        po = po + extrusion(list(map(tuple, f)) + list(map(tuple, hors(.06)[::-1])), -.585, .585, fin="gris_boitier").T(B); h = hors(.03); h[0, 1] = d - .062          # poche peinte en gris ardoise, comme la paroi de la baie [P] n330kt_XF
        for z in (-.63, .56): po = po + extrusion([tuple(v) for v in h] + [(h[-1][0], d - .062)], z, z + .07, fin="gris_boitier").T(B)
        po = po + tige(-.56, .56, .15, 16, "acier_poli", .03).T(B)
        sg = 1 if nom == "HAUTE" else -1; S_ = []                                              # bossage de l'axe : son logement bombe la tole, au-dessus du bras du haut, au-dessous du bras du bas [M] n330kt (kt_pilote)
        for y, k_ in ((.61, 1), (1.52, 1), (1.62, .85), (1.70, .55), (1.745, .15)):
            R_ = .469 + .058 * k_; b_ = math.sqrt(R_ * R_ - .469 ** 2); S_.append([(M @ [x, sg * y, z_peau(M, x, sg * y) + e, 1])[:3] for x, e in [(b_ * u, math.sqrt(R_ * R_ - (b_ * u) ** 2) - .469 + .002) for u in (-1, -.55, 0, .55, 1)] + [(b_, -.02), (-b_, -.02)]])
        po = po + X.lisse(coque(np.array(S_)[::sg], "fuselage_ext"), 50)
        tr += [(a, y) for y, a in TR.CHARNIERES[nom][3]]
    v = T.vis_fraisee(.44, "visserie", n=13); po2 = T.seme(v, [m @ rot("Z", 23.0 * i) for i, m in enumerate(rep_peau(ay(tr)))])          # tete de .40 a .47 in [M] n330kt (kt_pilote), fhahf554
    L.append(dict(p=br, nom="PP_BRAS", os_=PP, atlas="D", densite=1.1, eclate=(10, 0, 6), ref="[M] [P]", libelle="Bras de charnière en col de cygne, noirs, face intérieure évidée"))
    o = [T.tole("PP_BRAS_PLAQUE_" + nom, K, q, d0=-.05, d1=0.0, maille=(1.2, 2.0), biseau=.006, fin="fuselage_ext", fin_dos="peinture_noire", fin_chant="fuselage_ext", bord=(1.0, 1.6)) for nom, q in plaques]
    L.append(dict(p=unis(o), nom="PP_BRAS_PLAQUES", os_=PP, atlas="D", densite=1.3, eclate=(16, 0, 6), ref="[M] kt_pilote, hf_pilote", libelle="Plaques peintes des deux bras de charnière, affleurantes, de l'entaille jusqu'à la tôle de la porte"))
    L.append(dict(p=po, nom="PP_POCHES", os_=FU, atlas="D", densite=.8, eclate=(-4, 0, 6), ref="[E] [M]", libelle="Poches des charnières sous la peau, avec leur axe"))
    L.append(dict(p=po2, nom="PP_POCHES_VIS", os_=FU, atlas="D", densite=1.3, niv=1, ouvert=1, eclate=(14, 0, 8), ref="[M] hf_pilote", libelle="Huit vis cruciformes des ferrures de charnière"))
    return L

# ================================================================== poignee exterieure, serrure [M] planche 087 du manuel et hf_pilote
LEV_L, LEV_H, LEV_R = 5.50, 1.04, .665                                               # longueur du levier depuis son axe, hauteur, rayon du bout rond


def contour_levier(j=0.0, x1=None):
    """contour du levier exterieur dans son repere (X vers le bout, Y vers le bas), agrandi de j"""
    r, h, l = LEV_R + j, LEV_H / 2 + j, (LEV_L if x1 is None else x1) + j; a0 = math.degrees(math.asin(h / r)); a = np.linspace(a0, 360 - a0, 25); P = [(r * math.cos(v * RAD), r * math.sin(v * RAD)) for v in a]; c = .07 + j
    return P + [(l - c, -h), (l - .3 * c, -h + .3 * c), (l, -h + c), (l, h - c), (l - .3 * c, h - .3 * c), (l - c, h)]


def contour_trou(j=0.0):
    """ouverture de la cuvette autour du levier : elle le suit de pres, sauf devant le bout avant, ou un croissant noir laisse le bout s'enfoncer quand on appuie sur PUSH [M] hf_pilote, planche 087"""
    h, l = LEV_H / 2 + .055 + j, LEV_L + .055 + j; r = lambda v: .735 + j + .13 * (1 - lisse_(abs(v - 180), 22, 46)); a0 = math.degrees(math.asin(h / (.735 + j))); c = .07 + j
    return [(r(v) * math.cos(v * RAD), r(v) * math.sin(v * RAD)) for v in np.r_[np.linspace(a0, 130, 6), np.linspace(134, 226, 13), np.linspace(230, 360 - a0, 6)]] + [(l - c, -h), (l - .3 * c, -h + .3 * c), (l, -h + c), (l, h - c), (l - .3 * c, h - .3 * c), (l - c, h)]


def poignee():
    L = []; M = M_POI; Z = rep_poignee(); st = stade(STADE[0] - .04, STADE[1] - .04, cx=CX_POI); tr = contour_trou()
    pla = T.tole("PP_POIGNEE_CUVETTE", K, plat(M, st), trous=[plat(M, tr)], d0=-.05, d1=-.006, maille=(1.0, 1.6), biseau=.012, fin="alu_poli_ext", fin_dos="alu_poli_ext", fin_chant="alu_poli_ext", bord=(.6, 1.2))
    L.append(dict(p=pla, nom="PP_POIGNEE_CUVETTE", os_=PP, atlas="D", densite=1.6, eclate=(17, 0, 0), ref="[O] planche 087 [M] hf_pilote", libelle="Cuvette polie de la poignée extérieure, découpée autour du levier"))
    # boite du mecanisme sous la platine : bride, parois, fond, palier de l'axe
    c2 = contour_trou(.02); c2 = c2[:25:2] + c2[25:]; b = extrusion(stade(STADE[0] + .30, STADE[1] + .30, cx=CX_POI, n=9), -.115, -.075, trous=[c2], fin="peinture_noire") + gobelet(c2, -.70, -.080, "noir_mat") + tige(-.69, -.52, .30, 14, "acier_phosphate", .03)
    # serrure : bague chromee, barillet de bronze, fente de la cle, couvercle de poussiere
    s = revolution([(-.09, .27), (-.004, .3025), (.012, .295), (.018, .275), (.012, .245), (-.012, .236)], 24, "chrome", ferme=True) + revolution([(-.012, .24), (.004, .222), (.004, .0)], 20, "bronze") + X.bloc(X.rect(.20, .046, .02), .0045, .010, .003, "fond_vis") + X.bloc(X.rect(.05, .10, .02, cx=-.065), .0045, .0095, .003, "fond_vis")
    L.append(dict(p=garde_sens((b + s.T(tra(CX_POI + STADE[0] / 2 - .94, 0, -.004) @ rot("Z", 90))).T(M)), nom="PP_POIGNEE_BOITE", os_=PP, atlas="D", densite=1.2, ouvert=1, eclate=(13, 0, 0), ref="[O] planche 087 [M]", libelle="Boîte du mécanisme de la poignée extérieure et serrure à clé"))
    # levier affleurant : plaque a bout rond, trait pres du bout, nervure dessous
    z0, z1 = -.245, -.008; xt = LEV_L - .38; a = X.bloc([p for p in contour_levier(0, xt - .012) if True], z0, z1, .022, "alu_poli_ext", bas=.03); e = X.bloc(X.rect(LEV_L - xt - .012, LEV_H, .05, cx=(LEV_L + xt + .012) / 2, pas=30), z0, z1, .022, "alu_poli_ext", bas=.03); n = X.bloc(X.rect(4.42, .66, .10, cx=3.19), -.345, -.20, .01, "alu_poli_ext", bas=.05)
    n = n + X.bloc(X.rect(.26, .90, .02, cx=xt), -.215, -.05, .005, "peinture_noire") + tige(-.40, -.22, .20, 16, "acier_poli", .02)
    L.append(dict(p=(a + e + n).T(Z), nom="PP_LEVIER_EXT", os_="PP_LEVIER_EXT", atlas="D", densite=1.6, eclate=(22, 0, 0), ref="[O] planche 087 [M] hf_pilote", libelle="Levier extérieur affleurant : on appuie sur PUSH, le bout sort, puis on le tourne vers le bas"))
    # reperes : PUSH se lit de bas en haut au bout avant ; fleche et lettres noires, sans fond, derriere la cuvette [M] hf_pilote
    o = (Z @ [-.10, 0, 0, 1])[:3]; DECORS.append(dict(nom="pp_push", sur="PP_LEVIER_EXT", o=tuple(o), n=tuple(Z[:3, 2]), x=tuple(-Z[:3, 1]), l=DE.TAILLES["pp_push"][0], h=DE.TAILLES["pp_push"][1], forme="rect", libelle="Marquage PUSH gravé sur le bout avant du levier", ref="[O] planche 087"))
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
    S_ = [(-.36, .575, 1.95, 0), (-.475, .60, 1.62, 0), (-.55, .635, 1.34, 0), (-.63, .685, 1.12, 0), (-.72, .75, .98, 0), (zm + .085, .82, .90, 1), (zm + .03, .885, .90, 1), (zm + .008, .94, .94, 1), (zm + .008, .53, .53, 1), (zm - .22, .53, .53, 0)]; t = np.arange(28) * 2 * math.pi / 28; pn = (x_fond(MV.INT[2] - .5) - x_fond(MV.INT[2] + .5))          # socle : (z, rayon, avancee sous la lame, suit la pente de la paroi) ; il s'evase et se pose sur elle, son axe y entre
    p = p + coque(np.array([np.stack([np.where(np.cos(t) > 0, xf, R_) * np.cos(t), R_ * np.sin(t), z + sp * pn * np.where(np.cos(t) > 0, xf, R_) * np.cos(t)], 1) for z, R_, xf, sp in S_]), "plastique_noir")
    L.append(dict(p=p.T(M @ rot("Z", MV.INT_REPOS)), nom="PP_LEVIER_INT", os_="PP_LEVIER_INT", atlas="C", densite=1.6, eclate=(-16, 0, 0), ref="[P] poignee_porte_pilote [M] t980_pilote_z, hls_vyb", libelle="Levier intérieur : lame chromée polie sur un corps noir ; on le tire et on le monte pour ouvrir la porte"))
    b = revolution([(-.115, 0), (-.115, .55), (-.10, .565), (-.03, .565), (-.008, .55), (0, .515), (-.012, .45), (-.03, .36), (-.03, 0)], 28, "plastique_noir")
    L.append(dict(p=b.T(rep_int(MV.BOUTON)), nom="PP_BOUTON", os_="PP_BOUTON", atlas="C", densite=1.4, eclate=(-18, 0, 0), ref="[M] hls_vyb, n330kt_ml_pil", libelle="Bouton de déverrouillage : on le tient enfoncé pour pouvoir bouger le levier"))
    zb = MV.BOUTON[0] - x_fond(MV.BOUTON[2]); q = revolution([(zb - .10, .60), (zb - .10, 1.075), (zb + .012, 1.075), (zb + .150, .8525), (zb + .168, .70), (zb + .150, .665), (zb + .11, .635), (zb + .07, .605)], 28, "garniture_noire", ferme=True, seuil=60)
    L.append(dict(p=q.T(rep_int(MV.BOUTON)), nom="PP_BAGUE_BOUTON", os_=PP, atlas="C", densite=1.2, eclate=(-14, 0, 0), ref="[P] poignee_porte_pilote [M] hls_vyb, n330kt_ml_pil", libelle="Cuvette moulée autour du bouton de déverrouillage"))
    return L

# ================================================================== phare de givre, encastre dans la porte, dirige vers l'arriere et l'aile [M] icelight, hf_pilote
def optique(r, n=14):
    """optique claire a facettes : bord rond, cuvette brillante, puits central cercle d'un anneau, pres de la glace [P] icelight"""
    a = np.arange(n) * 2 * PI_ / n; f = 1 + .035 * (-1.0) ** np.arange(n); g = lambda z, q, k=0: np.c_[q * (f if k else 1) * np.cos(a), q * (f if k else 1) * np.sin(a), np.full(n, z)]
    c = np.array([g(-.55, r * .92), g(-.19, r), g(-.155, r - .012), g(-.25, r * .80, 1), g(-.325, r * .58, 1), g(-.31, r * .50), g(-.25, r * .455), g(-.25, r * .375), g(-.45, r * .33)])
    p = coque(c, "phare_optique"); q = np.array([np.mean([p.v[i] for i in t], 0) for t in p.f]); d = np.hypot(q[:, 0], q[:, 1]); k = np.floor(np.arctan2(q[:, 1], q[:, 0]) / (2 * PI_ / n)).astype(int) % 2 == 0
    p.m = ["plastique_blanc" if b else m for b, m in zip(k & (d > .47 * r) & (d < .94 * r) & (q[:, 2] > -.33), p.m)]; return p          # facettes claires et brillantes en alternance


def phare():
    L = []; w, h = PHARE_L; ra = .30; ct = lambda j: X.rect(w + 2 * j, h + 2 * j, ra + j, pas=30)
    p = extrusion(ct(.16), -.115, -.072, trous=[ct(-.03)], fin="phare_fond") + gobelet(ct(-.03), -.56, -.08, "anodise_gris")          # bride sous la peau, parois, platine anodisee gris lavande ; l'eclat vient des optiques [P] icelight
    p = p + extrusion(ct(-.022), -.105, -.066, trous=[ct(-.055)], fin="cadre_porte_gris")                                                             # portee du verre : filet clair
    op = [((.417, .25), .34), ((.735, .593), .32), ((.265, .713), .32)]; di = []                                                                     # trois optiques : centre en fraction de la fenetre vue de dehors (nez a gauche, haut en haut), rayon [P] icelight
    for (fx, fy), r in op:
        T_ = tra((.5 - fx) * w, (fy - .5) * h, 0); p = p + optique(r).T(T_)
        di.append(revolution([(-.375, 0), (-.385, r * .16), (-.41, r * .28), (-.44, r * .28), (-.44, 0)], 12, "diode_blanche").T(T_))
    for fx, fy in ((.80, .28), (.09, .33), (.53, .90)): p = p + revolution([(-.55, .085), (-.36, .078), (-.345, .066), (-.36, .046), (-.52, .042), (-.52, 0)], 8, "phare_optique", seuil=40).T(tra((.5 - fx) * w, (fy - .5) * h, 0))          # trois petits plots creux, brillants, entre les optiques
    L.append(dict(p=garde_sens(p.T(M_PH)), nom="PP_PHARE", os_=PP, atlas="D", densite=1.4, ouvert=1, eclate=(14, 0, 0), ref="[P] icelight [M] kt_pilote, hf_pilote", libelle="Phare de givre de la porte : boîtier encastré, trois optiques claires à facettes dirigées vers l'aile"))
    L.append(dict(p=X.bloc(ct(-.018), -.062, -.004, .012, "verre_feu", bas=.008).T(M_PH), nom="PP_PHARE_VERRE", os_=PP, atlas="V", densite=1.0, eclate=(18, 0, 0), ref="[M] icelight", libelle="Glace affleurante du phare de givre"))
    L.append(dict(p=somme(di).T(M_PH), nom="PP_PHARE_DIODES", os_=PP, atlas="L", densite=1.0, eclate=(15, 0, 0), ref="[M] icelight", libelle="Diodes du phare de givre"))
    l, e = .064, .015; v = extrusion([(l, -e), (l, e), (e, e), (e, l), (-e, l), (-e, e), (-l, e), (-l, -e), (-e, -e), (-e, -l), (e, -l), (e, -e)], -.015, .003, fin="fond_vis"); q = [K.de_points((M_PH @ [sx * (w / 2 + .11), sy * (h / 2 + .085), 0, 1])[None, :3])[0] for sx in (-1, 1) for sy in (-1, 1)]          # tetes noyees et peintes : on n'en voit que la croix [P] icelight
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


# Face vue de la garniture. Le chant suit a peu pres la direction ou part la porte quand elle s'ouvre : horizontal en haut et en bas, penche vers l'avant en haut de l'arriere [M] cretes calees a la fois sur t980_pilote_z, hahf_pilote et n960dh_pilote (haut, pan oblique, coin avant), et sur n330kt_ml_pil (avant et bas)
FACE_S = [(39.5, -1.95, -3.35), (37.0, -1.87, -3.45), (34.4, -1.60, -3.72), (32.0, -1.35, -4.1), (30.0, -1.20, -4.5), (27.0, -.90, -4.95), (20.0, -.45, -5.1), (16.0, -.30, -5.2), (11.5, 0.0, -5.3), (42.8, -2.0, -3.3), (46.0, -2.05, -3.4), (50.0, -2.05, -3.4), (56.6, -2.0, -3.42), (59.0, -1.6, -3.34),
          (60.3, -1.1, -3.10), (61.2, -.1, -3.06), (62.2, 1.1, -3.28), (63.2, 1.35, -3.41), (64.5, 1.45, -3.43), (66.0, 1.5, -3.40), (67.6, 1.5, -3.42), (69.0, 1.40, -3.50), (70.2, 1.0, -3.56), (71.2, .65, -3.56), (72.6, .30, -3.46), (75.0, -.10, -3.44), (77.5, -.20, -3.43), (80.0, -.26, -3.36), (85.0, -.40, -3.27), (90.0, -.56, -3.24), (93.0, -.68, -3.02), (94.5, -.90, -2.97), (96.5, -1.20, -3.02), (98.8, -1.36, -3.20), (100.0, -1.28, -3.45), (101.4, -1.24, -3.72), (102.4, -1.18, -4.00), (103.2, -1.14, -4.25), (104.4, -1.10, -4.50),
          (106.2, -1.54, -5.01), (107.0, -1.52, -5.05), (108.0, -1.40, -4.99), (109.8, -1.35, -5.04), (110.8, -1.28, -5.05), (111.4, -1.32, -5.01)]      # crete : (s, e, d)
FACE_H = [(23.24, 10.5, -135.26), (20.95, -2.47, -135.9), (20.6, -4.5, -133.0), (20.45, -7.0, -130.0), (20.24, -10.27, -125.74), (20.5, -4.0, -127.0), (20.5, 0.0, -126.5), (20.9, 2.5, -131.0), (20.75, 1.0, -119.0), (20.6, -8.0, -119.0)]
FACE_D = [(-131.0, 9.9, -2.86), (-127.0, 9.1, -3.2), (-121.9, 8.45, -3.55), (-118.3, 8.0, -3.85), (-131.0, 11.8, -2.89), (-134.0, 12.2, -2.87), (-129.0, 11.45, -3.03), (-127.0, 11.08, -3.13), (-125.0, 10.71, -3.17), (-123.0, 10.34, -3.18), (-121.0, 9.98, -3.20), (-140.0, 11.0, -2.98), (-137.5, 13.2, -2.92), (-138.0, 26.4, -3.30), (-129.0, 21.9, -3.33), (-121.2, 16.33, -3.10), (-119.4, 14.6, -3.12)]                      # (a, y, d)
PLI_AR = [(-147.0, 0.0), (-144.2, -.02), (-143.35, -.06), (-143.0, -.035), (-142.5, .11), (-142.0, .18), (-141.3, .16), (-140.2, .10), (-138.9, .045), (-137.4, 0.0), (-110.0, 0.0)]                    # le montant arriere avance de .3 in sur la face : pli vertical a a -143,2, sous la glace [M] t980_pilote_z : pli et decrochement de la limite claire
BASE_C = [(0.0, -1.06), (36.0, -1.03), (41.0, -.80), (72.0, -.80), (76.0, -.80), (82.0, -.77), (88.2, -.77), (89.5, -.80), (91.4, -.83), (92.5, -.44), (93.7, -.42), (94.3, -.62), (95.0, -.94), (96.0, -1.13), (97.2, -1.23), (99.2, -1.28), (100.2, -1.38), (102.2, -1.53), (102.8, -1.51), (103.8, -1.24), (105.0, -.95), (106.2, -.88), (109.0, -.88), (TOUR, -1.06)]                    # retrait du chant de la partie claire, a .77 in sous la peau (1.82 derriere les charnieres)
BASE_F = [(0.0, -1.33), (.6, -1.32), (1.6, -1.18), (2.8, -.92), (3.7, -.74), (4.5, -.64), (7.0, -.60), (9.5, -.70), (11.3, -.83), (13.0, -.84), (16.0, -.80), (50.0, -.80), (100.0, -1.6), (106.0, -1.85), (112.0, -1.84), (114.0, -1.56), (116.0, -1.40), (117.5, -1.28), (119.0, -1.27), (TOUR, -1.33)]                          # partie foncee
PENTE_C = [(0.0, .25), (40.0, .43), (41.0, .45), (55.5, .45), (57.4, .37), (59.2, .26), (60.2, .0), (60.8, -.22), (61.4, -.54), (61.9, -.86), (62.5, -1.04), (63.2, -1.11), (64.2, -1.10), (66.0, -1.15), (68.2, -1.21), (69.4, -1.20), (70.0, -1.15), (70.7, -1.03), (71.7, -.80), (72.4, -.69), (73.0, -.59), (74.9, -.36), (76.0, -.28), (78.0, -.22), (80.0, -.19), (85.0, -.13), (91.0, -.06), (92.5, .02), (93.7, .05), (94.5, .06), (96.0, .06), (98.8, .08), (100.0, .0), (102.4, -.09), (103.8, -.055), (105.0, .03), (106.5, .08), (109.0, .08), (TOUR, .25)]      # retrait en plus par pouce de profondeur
PENTE_F = [(0.0, -.11), (1.5, -.08), (3.5, -.10), (5.0, -.16), (6.0, -.18), (8.5, -.11), (10.3, -.09), (12.0, -.10), (16.0, -.10), (20.0, -.08), (23.0, -.04), (27.0, .02), (30.0, .11), (32.0, .16), (34.4, .27), (37.0, .39), (40.0, .45), (45.0, .45), (50.0, .43), (100.0, -.05), (106.0, -.12), (108.0, -.15), (111.4, -.16), (113.5, -.12), (117.0, -.11), (TOUR, -.11)]
# paroi de l'embrasure de la glace : un pan le long de chaque cote de la glace, raccordes par cinq conges ; elle habille l'encadrement interieur de la glace et le recouvre partout.
# Un pan : retrait de la levre (vers la glace), puis (abscisse sur le contour de la glace, ecart w a 2,60 in sous la peau, ecart w a 3,30 in). En bas, l'appui est presque plat, puis un chanfrein ou se plie le placard des limites
# [M] arete de la paroi et de la face relevee sur t980_pilote_z et hahf_pilote, qui s'accordent a .2 in pres ; appui et chanfrein croises entre t980_pilote_z, n330kt_ml_pil et hls_vyb
CV0 = T.serre(V0, .15, .15); LV0 = T.longueur(CV0); TV0 = float(LV0[-1])
PANS = [(-.305, [(2.8, .04, .37), (6.0, .04, .38), (10.5, .03, .37), (18.2, .00, .35), (21.0, .00, .35)]), (-1.53, [(26.6, .0, .87), (32.0, .0, .87)]), (-.375, [(38.0, .44, 1.50), (40.4, .44, 1.60)]),
        (-.415, [(46.0, .46, 2.12), (47.0, .46, 2.05), (48.0, .465, 1.93), (49.0, .475, 1.79), (50.4, .485, 1.58), (51.8, .49, 1.38), (53.2, .485, 1.20), (54.6, .46, 1.02), (56.0, .412, .84), (57.4, .364, .74), (58.8, .32, .65), (60.2, .282, .58), (61.6, .253, .53), (62.8, .22, .48)]), (-1.10, [(66.6, -.12, .41), (67.2, -.12, .41)])]
RAYONS = [(1.475, 1.74, 2.15), (1.975, .60, .60), (3.40, 3.2, 2.8), (4.575, 5.3, 1.3), (1.575, 1.8, 2.1)]          # conges aux sommets : a la levre, a 2,60 in, a 3,30 in
LEVRE = [(0.0, -.97), (1.0, -.93), (2.0, -.84), (3.0, -.75), (21.0, -.75), (22.0, -.86), (22.8, -1.15), (23.5, -1.22), (36.0, -1.22), (37.2, -1.20), (38.0, -1.13), (39.0, -.90), (40.0, -.77), (41.0, -.75), (62.6, -.75), (63.3, -.88), (64.0, -1.15), (64.7, -1.24), (65.5, -1.25), (66.8, -1.20), (67.6, -1.06), (TV0, -.97)]          # profondeur du bord libre de la garniture, devant la levre de l'encadrement
FAC = .16                                                                            # petite facette droite au bord libre
S5 = K.flanc(np.array(F._PAN["vitre_pilote"][2], float))[[4, 3, 2, 1, 0]]; T5 = np.array([_n(S5[(i + 1) % 5] - S5[i]) for i in range(5)]); N5 = np.stack([T5[:, 1], -T5[:, 0]], 1); N5 *= np.sign(((S5 - S5.mean(0)) * N5).sum(1))[:, None]          # sommets de la glace dans le sens du contour, directions et normales sortantes des cotes
SA5 = np.arctan2(N5[:, 1], N5[:, 0]); DA5 = np.array([(SA5[j] - SA5[j - 1] + PI_) % (2 * PI_) - PI_ for j in range(5)]); MI5 = [np.linalg.inv(np.array([N5[j - 1], N5[j]])) for j in range(5)]


def _cv0(s): return np.stack([np.interp(s, LV0, np.r_[CV0[:, k], CV0[:1, k]]) for k in (0, 1)], -1)


TP = [np.array(sorted([(float((_cv0(s) - S5[i]) @ T5[i]), m, c) for s, m, c in L])) for i, (_, L) in enumerate(PANS)]; LP = np.array([p[0] for p in PANS]); RP = np.array(RAYONS)


def paroi_v(s):
    """paroi de l'embrasure a l'abscisse s du contour de la glace : ecart w a 2,6 in sous la peau, evasement par pouce de profondeur vers la peau, puis vers la cabine"""
    t = np.array([(s_, l, m, c) for l, L in PANS for s_, m, c in L]); l, m, c = (np.interp(s, t[:, 0], t[:, k], period=TV0) for k in (1, 2, 3)); return m, (m - l) / (pch(s, LEVRE) - FAC + 2.6), (c - m) / .70


def tranche5(q, E, EC, R):
    """distance dans le plan (u, a) a un polygone a coins ronds dont chaque cote est decale de E (n, 5), EC (2, n, 5) aux deux bouts, rayons R (n, 5) ; positive du cote de la glace ; et poids des cotes (n, 5)"""
    n = len(q); X_ = np.stack([(q - S5[i]) @ N5[i] for i in range(5)], 1); h = E - X_; i = h.argmin(1); k = np.arange(n); p = h[k, i]; W_ = np.zeros((n, 5)); W_[k, i] = 1
    for j in range(5):
        a, b = EC[1][:, j - 1] - R[:, j], EC[0][:, j] - R[:, j]; u = q - S5[j] - np.stack([a, b], 1) @ MI5[j].T; z = np.nonzero((u @ T5[j - 1] > 0) & (u @ T5[j] < 0))[0]
        if len(z): g = np.clip(((np.arctan2(u[z, 1], u[z, 0]) - SA5[j - 1] + PI_) % (2 * PI_) - PI_) / DA5[j], 0, 1); p[z] = R[z, j] - np.linalg.norm(u[z], axis=1); W_[z] = 0; W_[z, j - 1] = 1 - g; W_[z, j] = g
    return p, W_


def cotes5(d, dl, k):
    """decalages et rayons a la profondeur d : k = 0 facette du bord libre, 1 pan vers la peau, 2 pan vers la cabine ; rend f(t (n, 5)) -> (E, pentes), les bouts, les rayons"""
    h = -2.6 - d; d0 = dl - FAC; g = np.clip((d0 - d) / (d0 + 2.6), 0, 1.6)[:, None]

    def e(i, t):
        m, c = np.interp(t, TP[i][:, 0], TP[i][:, 1]), np.interp(t, TP[i][:, 0], TP[i][:, 2])
        return (np.full(len(d), LP[i]), 0 * d) if k == 0 else (m + (m - LP[i]) / (d0 + 2.6) * h, (m - LP[i]) / (d0 + 2.6)) if k == 1 else (m + (c - m) / .70 * h, (c - m) / .70)
    R = np.broadcast_to(RP[:, 0], (len(d), 5)) if k == 0 else RP[:, 0] + (RP[:, 1] - RP[:, 0]) * g if k == 1 else np.maximum(RP[:, 1] + (RP[:, 2] - RP[:, 1]) * np.clip(h / .70, -.6, 1.5)[:, None], .25); return e, R


R_CRETE = .20                                                                        # arrondi entre les deux pans


def paroi5(q, d, dl):
    """distance signee a la paroi, positive du cote de la glace : points (u, a) et profondeurs d"""
    n = len(d); t = np.stack([(q - S5[i]) @ T5[i] for i in range(5)], 1); P_, S_ = [], []
    for k in range(3):
        e, R = cotes5(d, dl, k); A = [e(i, t[:, i]) for i in range(5)]; E, G = np.stack([a[0] for a in A], 1), np.stack([a[1] for a in A], 1); EC = [np.stack([e(i, np.full(n, v))[0] for i, v in enumerate(w)], 1) for w in (np.full(5, -99.0), np.full(5, 99.0))]; p, W_ = tranche5(q, E, EC, R); s = (W_ * G).sum(1); P_.append(p / np.sqrt(1 + s * s)); S_.append(s)
    a, b = P_[1] + R_CRETE, P_[2] + R_CRETE; co = (1 + S_[1] * S_[2]) / np.sqrt((1 + S_[1] ** 2) * (1 + S_[2] ** 2)); si = np.maximum(1 - co * co, 1e-6); ar = np.where((a > b * co) & (b > a * co) & (si > 1e-3), np.sqrt(np.maximum(a * a + b * b - 2 * a * b * co, 0) / si) - R_CRETE, np.maximum(P_[1], P_[2]))
    ba = np.where(d > -2.6, P_[1], P_[2]); return np.maximum(P_[0], np.where(ba >= np.maximum(P_[1], P_[2]) - 1e-9, ar, ba))          # arete saillante arrondie ; pli rentrant laisse vif


def flou(g, k):
    """lissage d'une carte (n, m) : moyenne glissante passee trois fois sur 2 k + 1 points"""
    for _ in range(3):
        for ax in (0, 1): c = np.cumsum(np.pad(g, [(k + 1, k) if i == ax else (0, 0) for i in (0, 1)], mode="edge"), axis=ax); n = g.shape[ax]; g = (np.take(c, np.arange(n) + 2 * k + 1, ax) - np.take(c, np.arange(n), ax)) / (2 * k + 1)
    return g


class Relief:
    """Tables : 2D sur la peau au pas de .125 in, puis 3D dans H au pas de .25 in, lues par interpolation lineaire. Une lecture coute huit prises, quel que soit le champ."""
    CH = ("u", "a", "d", "e", "w", "ec", "ef", "pc", "pf", "pw", "D", "db", "dl", "li"); NC = 14

    def __init__(self):
        self.u = np.arange(-20.0, 28.01, .125); self.a = np.arange(-150.0, -111.4, .125); U_, A_ = np.meshgrid(self.u, self.a, indexing="ij"); G = np.stack([U_.ravel(), A_.ravel()], 1); f = U_.shape; self.f = f
        self.cle = np.concatenate([np.array(t, float).ravel() for t in (FACE_S, FACE_H, FACE_D, BASE_C, BASE_F, PENTE_C, PENTE_F, LEVRE, PLI_AR, TRANS, D_BRIDE, [v for p in PANS for v in p[1]])] + [K.point(C0).ravel(), V0.ravel(), [PROF, 21]])
        self.o = np.array([14.0, -15.0, -149.0]); self.n = np.array([55, 187, 147]); h = self.h = .25; cache = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(F.__file__))), "travail", "porte_pilote", "relief.npz")
        garde = os.environ.get("PP_CACHE") == "1"                                     # pour les essais seulement : table gardee dans le dossier de travail (70 Mo), refaite si une cote a change
        if garde and os.path.exists(cache):
            try:
                with np.load(cache) as z:
                    if len(z["cle"]) == len(self.cle) and np.abs(z["cle"] - self.cle).max() < 1e-9: self.t2, self.t2b, self.t3 = z["t2"], z["t2b"], z["t3"]; return
            except Exception: pass
        Xp = K.point(G).reshape(*f, 3); Eu, Ea = np.gradient(Xp, .125, axis=0), np.gradient(Xp, .125, axis=1); N = np.cross(Eu, Ea); N /= np.linalg.norm(N, axis=2, keepdims=True); N *= np.sign((N * (Xp - [0, 8, 0]) * [1, 1, 0]).sum(2, keepdims=True)); self.t2 = np.concatenate([Xp, N, Eu, Ea], 2).astype(np.float32)
        i = np.concatenate([((g[:, None] - CF) ** 2).sum(2).argmin(1) for g in np.array_split(G, 60)]); ve = epure(V0); e = T.distance(G, CE) * np.where(T.dedans(G, CE), -1, 1); w = T.distance(G, ve) * np.where(T.dedans(G, ve), -1, 1); s = LS[i]
        L = [e, w] + [flou(np.interp(s, *np.array(t).T).reshape(f), 4).ravel() for t in (BASE_C, BASE_F, PENTE_C, PENTE_F)]; r = flou((d_bride(s) + .75 + 1.05 * ch(s)).reshape(f), 4).ravel(); L[2:4] = [np.minimum(L[k] + L[k + 2] * r, -.42) for k in (2, 3)]; j = np.concatenate([((g[:, None] - CV0) ** 2).sum(2).argmin(1) for g in np.array_split(G, 40)]); dl, pw = (flou(v.reshape(f), 2).ravel() for v in (pch(LV0[j], LEVRE), paroi_v(LV0[j])[2])); L += [pw]
        q = self.inverse(np.array(FACE_H)); fs = np.array(FACE_S); qs = np.concatenate([au([v[0]], v[1])[0] for v in FACE_S]); D = tps(np.r_[qs, q[:, :2], ay([(p[0], p[1]) for p in FACE_D])], np.r_[fs[:, 2], q[:, 2], [p[2] for p in FACE_D]], G)
        D += pch(G[:, 1], PLI_AR) * lisse_(Xp[..., 1].ravel(), 7.2, 9.4) * (1 - lisse_(Xp[..., 1].ravel(), 15.5, 18.0))
        db = d_bride(s); k = lisse_(-e, 1.5, 3.5); db = db * (1 - k) + flou(db.reshape(f), 11).ravel() * k          # dos : loin du contour, une pente douce entre le chant avant, profond, et les autres
        self.t2b = np.stack(L + [D, db - .02, dl, np.interp(s, [60.3, 62.3, 71.0, 74.5], [0.0, 1.0, 1.0, 0.0])], 1).reshape(*f, self.NC - 3).astype(np.float32); g = [self.o[k] + np.arange(self.n[k]) * h for k in range(3)]; P = np.stack(np.meshgrid(*g, indexing="ij"), -1).reshape(-1, 3)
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


def c2(a, b, c):
    """intersection a chanfrein : c, retrait du chanfrein sur chaque face"""
    return np.maximum(np.maximum(a, b), (a + b + c) * .70710678)


Y_CH = {"av": 4.50, "ar": 9.40}; E_CH = {"av": -1.50, "ar": -1.98}                    # sur le chant, la partie claire descend plus bas que sur la face [M] n330kt_ml_pil, t980_pilote_z
_HA = np.array([(-d, e) for e, d in HA[:9]])
YT = [(-141.6, 3.08), (-140.66, 3.25), (-135.9, 4.12), (-133.9, 4.45), (-130.7, 5.0), (-129.5, 5.05), (-128.3, 4.88), (-127.1, 4.52), (-125.9, 4.06), (-124.9, 3.70), (-124.2, 3.60), (-123.2, 3.70), (-122.1, 3.74), (-121.0, 3.68), (-120.0, 3.64), (-119.2, 3.85), (-118.6, 4.3), (-115.0, 5.2)]                # dessus de l'accoudoir au bord (a, y) [O] figure du manuel [M] couture relevee sur t980_pilote_z et hls_vyb
YB = [(-141.6, 1.0), (-139.9, 1.26), (-134.6, 2.25), (-132.75, 2.70), (-131.4, 2.84), (-130.2, 2.74), (-129.2, 2.28), (-128.3, 1.66), (-127.3, 1.16), (-126.5, .90), (-125.7, .62), (-124.8, .35), (-122.1, .29), (-119.5, .33), (-116.6, .45), (-113.0, .5)]                                          # dessous de l'accoudoir
_AF = np.arange(-150.0, -110.0, .05); _YT, _YB = pch(_AF, YT), pch(_AF, YB)
CREUX = [(-142.9, 9.45), (-143.3, 13.0), (-113.5, 13.0), (-113.5, .78), (-125.4, .78), (-127.0, 1.42), (-129.4, 2.66), (-131.4, 3.12), (-133.0, 2.96), (-139.9, 1.55), (-140.6, 3.25)]                                  # creux ou se logent levier, bouton et accoudoir ; en haut il est ferme par un talus
POCHE = [(-139.95, 1.9), (-139.75, .6), (-139.2, -.33), (-138.2, -1.71), (-137.0, -2.5), (-135.7, -2.73), (-134.9, -2.73), (-133.9, -2.3), (-132.5, -.92), (-131.5, -.49), (-127.1, -.49), (-126.75, -.2), (-126.75, 1.28), (-129.3, 2.62), (-131.4, 3.12), (-133.0, 2.96)]
def chaikin(p, n=2):
    """arrondit les coins d'un polygone ferme"""
    p = np.asarray(p, float)
    for _ in range(n): q = np.roll(p, -1, 0); p = np.stack([.75 * p + .25 * q, .25 * p + .75 * q], 1).reshape(-1, 2)
    return p


_G = {"creux": C._polygone([tuple(v) for v in CREUX]), "poche": C._polygone([tuple(v) for v in chaikin(POCHE)]), "acc": C._polygone([(-142.9, 9.45), (-143.3, 13.0), (-113.5, 13.0), (-113.5, -.8), (-138.93, -.8), (-139.9, 1.55), (-140.6, 3.25)])}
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


R_LIN = .35                                                                          # arrondi du chant contre le passage du linteau


def tronc(r, clair):
    """chant et face de la garniture : (chant, face, dos), positifs dehors"""
    d, e, D, db = r[2], r[3], r[10], r[11]; eb, p = (r[5], r[7]) if clair else (r[6], r[8]); ch = (e - eb + p * (db - d)) / np.sqrt(1 + p * p)
    if clair: a = np.where(-d < 2.79, np.minimum(np.interp(-d, _HA[:, 0], _HA[:, 1]) - .16, np.maximum(-d - 2.26, -.2)), -d - 2.26); ch = i2(ch, e - (a * (1 - r[13]) + np.maximum(-.93 * d - 1.49, -.2) * r[13]), R_LIN)          # passe sous l'habillage du haut de la baie, et sous son linteau quand la porte s'ouvre
    return ch, D - d, d - db


TROUS_HAUT, TROUS_BAS, TROUS_ACC, BOSSE_BAS = [], [], [], []                          # evidements des trois garnitures et portee plane de l'anneau, remplis par trous_()


def fente_(M, l, h, prof, r=None):
    """evidement oblong ou rectangulaire (coins r) de l par h, d'axe Z du repere M, jusqu'a prof sous son origine"""
    r = h / 2 if r is None else r

    def g(P):
        q = (P - M[:3, 3]) @ M[:3, :3]; a, b = np.abs(q[:, 0]) - l / 2 + r, np.abs(q[:, 1]) - h / 2 + r; return np.maximum(np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r, -prof - q[:, 2])
    return g


# poignee de maintien, dans son repere : q le long du montant oblique, v en travers, d sous la peau [O] figure du manuel [M] t980_pilote_z, hahf_pilote, n960dh_pilote
D_HP = 1.86                                                                          # son bord libre, sous la peau : croise entre les trois photos (d -1,8 a -1,95)
R_HP = [(-1.86, .34), (-2.10, .25), (-2.35, .16), (-2.60, .085), (-2.85, .05), (-3.10, .03)]                    # relief sur la paroi, du bord libre a l'arete de la face
OUV_HP = np.array([(-.17, -1.93), (-.15, -1.83), (-.09, -1.70), (.05, -1.57), (.30, -1.45), (.70, -1.36), (1.2, -1.32), (1.8, -1.32), (2.3, -1.34), (2.65, -1.39), (2.87, -1.49), (2.97, -1.63), (3.0, -1.78), (3.0, -1.93)])          # bord (q, d) de l'ouverture en amande ou passent les doigts, du haut au bas [M] trois photos
V_HP = -3.5                                                                          # rien au-dela en travers du montant : c'est l'autre cote de la glace
_t = np.gradient(OUV_HP, axis=0); _t /= np.linalg.norm(_t, axis=1, keepdims=True); OUV_N = np.stack([-_t[:, 1], _t[:, 0]], 1); OUV_N *= np.sign(((OUV_HP - [1.4, -1.75]) * OUV_N).sum(1))[:, None]          # vers l'exterieur de l'ouverture
_OUV = C._polygone([tuple(p) for p in np.r_[OUV_HP + OUV_N * np.minimum(.045, .012 * np.arange(len(OUV_HP)))[:, None], [(3.0, -1.95), (-.17, -1.95)]]])


FENTE_AIR = np.array([(23.62, 13.13, -118.22), (23.72, 12.82, -118.19), (23.84, 12.37, -118.25), (23.92, 11.93, -118.42), (24.0, 11.52, -118.69), (24.08, 11.10, -119.01), (24.145, 10.76, -119.32), (24.17, 10.50, -119.62)])          # fente courbe du montant avant de l'embrasure [M] t980_pilote_z [P] poignee_porte_pilote, n964bl_46_pilote


def paroi(r):
    """distance signee a la paroi de l'embrasure, positive du cote de la glace"""
    p = -r[4]; i = np.nonzero((np.abs(r[4]) < 3.2) & (r[2] < -.4) & (r[2] > -5.0))[0]
    if len(i): p[i] = paroi5(r[:2, i].T, r[2, i], r[12, i])
    return p


_AIR = [None]


def ligne_air():
    """ligne de la fente courbe, posee exactement sur la paroi de l'embrasure, et normales de la paroi"""
    if _AIR[0] is None:
        A = FENTE_AIR.copy(); n = lambda A: _n2(np.stack([paroi(REL(A + v)) - paroi(REL(A - v)) for v in np.eye(3) * .05], 1))
        for _ in range(4): A = A - paroi(REL(A))[:, None] * n(A)
        _AIR[0] = (A, n(A))
    return _AIR[0]


def _n2(v): return v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-12)


def fente_air(P, q, l=.13, prof=.15):
    """logement de la fente courbe et de sa bague : largeur 2 l autour de sa ligne, prof sous la paroi"""
    f = np.full(len(P), 9.0); k = np.nonzero(np.abs(P - [24.0, 11.8, -118.6]).max(1) < 1.8)[0]
    if len(k):
        L = ligne_air()[0]; A, E = L[:-1], np.diff(L, axis=0); d2 = np.full(len(k), 99.0)
        for a, e in zip(A, E): t = np.clip(((P[k] - a) @ e) / (e @ e), 0, 1); d2 = np.minimum(d2, ((P[k] - a - t[:, None] * e) ** 2).sum(1))
        f[k] = np.maximum(np.sqrt(np.maximum(d2 - q[k] ** 2, 0)) - l, -prof - q[k])
    return f


def qv(P): a, y = P[:, 2] + 129.2, P[:, 1] - 22.2; return a * .809 - y * .588, a * .588 + y * .809          # repere de la poignee de maintien : q le long du montant oblique, v en travers


def f_ouv(P, r, p):
    """ouverture en amande sous le bord de la poignee de maintien ; p : distance a la paroi"""
    q, v = qv(P); return np.maximum(np.maximum(_OUV(np.stack([q, r[2]], 1)), V_HP - v), -p - .30)


def f_haut(P, nu=0):
    """garniture claire ; nu = 1 : sans ses fentes ; nu = 2 : sans la coupe de la limite clair / fonce non plus"""
    r = REL(P); d, w, pw, D = r[2], r[4], r[9], r[10]; ch, fa, dos = tronc(r, True); f = i2(ch, fa, np.interp(P[:, 2], [-143.2, -139.5], [.55, .32])); q = paroi(r)
    a = P[:, 2]; ap = lisse_(a, -142.0, -140.6) * (1 - lisse_(a, -120.4, -119.2)) * (1 - lisse_(np.abs(P[:, 1] - 9.98 - .184 * (-121.0 - a)), .8, 1.3)); h = f_ouv(P, r, q); f = i2(f, q, np.clip((-2.72 - D) * .8, .05, np.interp(a, [-142.6, -141.0], [.36, .20])) * (1 - ap) + .11 * ap)          # crete de l'appui plus vive que le reste du tour
    f = i2(f, np.minimum(np.minimum(2.39 - 4 * np.maximum(0, .35 - pw) - .573 * w + .819 * d, 1.22 - w), -q - .20), .03)                    # bord franc sur la collerette de l'encadrement ; au-dela, une peau de .2 in l'habille jusqu'a la glace
    f = i2(f, np.minimum(d - r[12], 1.22 - w), .02); f = f if nu else i2(i2(f, -h, .02), -fente_air(P, q), .02); f = np.maximum(f, dos); f = f if nu == 2 else i2(f, .0175 - vers_clair(P, r), .05)
    for g in (() if nu else TROUS_HAUT): f = i2(f, -g(P), .02)
    return f


def x_fond(a): return np.interp(a, [-141.0, -136.0, -132.4, -125.0, -116.0], [24.05, 23.92, 23.74, 23.66, 23.45])                     # paroi du creux [M] rosace et arcs rouges vus sur trois photos


def f_creux(P):
    """creux : paroi verticale, talus qui descend du bandeau vers elle [M] pli et arcs rouges croises entre t980_pilote_z, n330kt_ml_pil et hls_vyb"""
    x, y, a = P.T; xf, xh, yh = x_fond(a), np.interp(a, [-141.0, -132.0, -127.0, -122.0, -118.5], [23.0, 22.95, 22.87, 22.6, 22.3]), lim_face(a) + .05; h = xf - xh
    ta = ((y - yh) * h + (x - xh) * 1.20) / np.sqrt(h * h + 1.44); return i2(i2(np.maximum(_G["creux"](P[:, [2, 1]]) + .28 * (x - 21.0) - .25, ta), x - xf, .45), f_av(P) - .07, .05)


def f_poche(P): x, y, a = P.T; return i2(_G["poche"](P[:, [2, 1]]) + .05 * (x - 20.5), x - 24.35, .40)


def f_marche(P):
    """renfoncement ou se replie le marchepied, sous l'accoudoir, et cavite de la plaque argentee"""
    x, y, a = P.T; yb = np.interp(a, [-120.5, -119.7], [.62, .45]); g = i2(i2(A_MP - a, x - x_mp(y, a), .14), y - yb, .02); lv = -3.44 - .035 * (a + 125.0); c = i2(i2(i2(A_MP - a, y - yb, .05), i2(a + 119.1 + .173 * y, lv - y, .42), .02), x - 24.60, .15); return np.minimum(g, c)


def f_palette(P):
    """entaille sous le renfoncement : la palette du marchepied replie y passe"""
    x, y, a = P.T; return np.maximum(np.maximum(np.abs(a + 121.2) - 2.12, y + 9.84), 21.12 - x)


CH_BAS = .07                                                                         # chanfrein des evidements de la partie foncee


def f_bas(P, nu=0):
    """garniture foncee ; nu = 1 : sans les fentes ; 2 : sans la coupe de la limite non plus ; 3, 4, 5, 6 : arretee avant le creux, la poche, le renfoncement, les logements"""
    r = REL(P); ch, fa, dos = tronc(r, False); f = i2(ch, fa, np.interp(P[:, 2], [-126.0, -120.0], [.38, .22]))
    for g in BOSSE_BAS: f = u2(f, g(P), .25)
    f = np.maximum(f, dos); f = f if nu == 2 else i2(f, .0175 + vers_clair(P, r), .05)
    for k, g in ((3, f_creux), (4, f_poche), (5, f_marche)):
        if nu == k: return f
        f = c2(f, -g(P), CH_BAS)
    if nu == 6: return f
    for g in LOGE_BAS + [f_palette]: f = np.maximum(f, -g(P))
    for g in (() if nu else TROUS_BAS): f = i2(f, -g(P), .02)
    return f


def loge_(o, R_, x):
    """logement rond d'une commande : axe x, centre o, rayon R_, fond a x"""
    return lambda P: np.maximum(np.hypot(P[:, 1] - o[1], P[:, 2] - o[2]) - R_, P[:, 0] - x)


LOGE_BAS = [loge_(MV.BOUTON, .62, 24.05), loge_(MV.INT, .64, x_fond(MV.INT[2]) + .28)]                    # logements du bouton et de l'axe du levier


_NZ = C._polygone([(1.42 * math.cos(v * RAD), 1.42 * math.sin(v * RAD)) for v in range(0, 181, 15)] + [(-1.50, -4.0), (2.0, -4.0)])


def AV_ACC(a): return np.interp(a, [-131.0, -125.0, -121.0, -119.8], [.10, .24, .24, .34])          # avancee de la joue de l'accoudoir sur la face


def bout_acc(P): return _G["acc"](P[:, [2, 1]]) + .28 * np.minimum(P[:, 0] - 21.0, 1.6) - .45          # bout arriere, contre la paroi du creux


def f_acc(P, nu=0):
    """accoudoir ; nu = 1 : sans les logements ; 2, 3, 4, 5 : arrete avant la joue, le dessous, le bout avant, le bout arriere"""
    r = REL(P); d, D = r[2], r[10]; x, y, a = P.T; q = (P - NEZ_P) @ M_NEZ[:3, :3]; nez = i2(_NZ(q[:, :2]), q[:, 2], .16); t = np.interp(a, [-128.5, -124.5], [.02, .20])
    f = u2((y - np.interp(a, _AF, _YT) - t * np.clip(x - 20.9, 0, 3.0)) * .97, nez, 1.15); 
    if nu == 2: return f
    f = c2(f, D - AV_ACC(a) - d, .13)
    if nu == 3: return f
    f = c2(f, np.interp(a, _AF, _YB) - y, .07)
    if nu == 4: return f
    f = c2(f, f_av(P), .06); f = np.maximum(f, x - x_fond(a) - .14)
    if nu == 5: return f
    f = c2(f, bout_acc(P), .05)
    for g in (() if nu else TROUS_ACC): f = i2(f, -g(P), .02)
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
ENF_AN = .16                                                                         # l'anneau est enfonce dans la garniture : porte fermee, il vient au contact de l'anneau de l'encadrement
AN_R, AN_T = 1.375, .92                                                              # anneau blanc du bas : rayon exterieur, rayon du trou [M] n960dh_pilote, hahf_pilote, t980_pilote_z
_REP = {}


def trous_():
    """remplit une fois les listes d'evidements : fentes des penes, bouche d'air, tirette, anneau"""
    if _REP: return _REP
    M = sur_porte(f_bas, 27.45, -3.40); M = X.repere(M[:3, 3], sur_porte(f_bas, 29.0, -3.40)[:3, 2], M[:3, 0])          # l'anneau est dans le plan du pan arriere, au-dessus du coin
    c = [(k * AN_R * math.cos(v * RAD), k * AN_R * math.sin(v * RAD)) for k in (.55, .95) for v in range(0, 360, 20)]; z = np.arange(-.8, 1.2, .02); h = [z[(f_bas((M @ [x, y, 0, 1])[:3] + z[:, None] * M[:3, 2]) > -.02).argmax()] for x, y in c]; M[:3, 3] += M[:3, 2] * (float(np.percentile(h, 88)) - ENF_AN); _REP["anneau"] = M
    BOSSE_BAS.append(lambda P: (lambda q: i2(np.hypot(q[:, 0], q[:, 1]) - AN_R - .07, q[:, 2], .06))((P - M[:3, 3]) @ M[:3, :3])); TROUS_BAS.append(fente_(M, 2 * AN_T + .10, 2 * AN_T + .10, .20)); TROUS_BAS.append(fente_(M, 2 * AN_R + .06, 2 * AN_R + .06, 0.0))
    for n, L in FENTES.items():
        _REP[n] = rep_pene(n)
        for l, h, p, r, y in L: (TROUS_BAS if n.endswith("BAS") else TROUS_HAUT).append(fente_(_REP[n] @ tra(0, y, 0), l, h, p, r))
    _REP["tirette"] = rep_sur(f_acc, (22.05, 6.0, -122.30), (0, -1.0, 0), (.115, 0, 1.0)); TROUS_ACC.append(fente_(M_NEZ, 1.60, 1.60, .46)); TROUS_ACC.append(fente_(M_NEZ, 2.16, 2.16, .025)); TROUS_ACC.append(fente_(_REP["tirette"], TIR_L - .44, TIR_H - .30, .42, .05)); return _REP


def normale_paroi(P):
    """normale d'une paroi droite, du bord libre a l'arete de la face, en haut et le long du pan oblique ; et part de ces deux cotes en chaque point"""
    r = REL(P); q, d = r[:2].T, r[2]; n = len(d); t = np.stack([(q - S5[i]) @ T5[i] for i in range(5)], 1); dl = r[12]; p, W_ = tranche5(q, *(lambda e, R: (np.stack([e(i, t[:, i])[0] for i in range(5)], 1), [np.stack([e(i, np.full(n, v))[0] for i in range(5)], 1) for v in (-99.0, 99.0)], R))(*cotes5(d, dl, 2)))
    s = sum(W_[:, i] * (np.interp(t[:, i], TP[i][:, 0], TP[i][:, 2]) - LP[i]) / (3.30 + dl - FAC) for i in range(5)); b = _REL[0].lit2(_REL[0].t2, q).astype(float); m = W_ @ N5; return _n2(-m[:, :1] * b[:, 6:9] - m[:, 1:] * b[:, 9:12] - s[:, None] * b[:, 3:6]), W_[:, 2] + W_[:, 3]


def redresse(o, N_):
    """remplace, sur la paroi du haut et du pan oblique, les normales N_ (une par coin de face) par celles d'une paroi droite"""
    me = o.data; m = len(me.loops); F_ = np.empty(m, np.int32); me.loops.foreach_get("vertex_index", F_); F_ = F_.reshape(-1, 3); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); R = VERS_BLENDER[:3, :3]; V = (V.reshape(-1, 3) / IN) @ R; N_ = (N_ @ R).reshape(-1, 3, 3)
    r = REL(V); sur = np.abs(paroi(r)) < .02; I = np.full(len(V), -1); I[sur] = np.arange(sur.sum()); A, z = normale_paroi(V[sur]); z = z * (r[2] < r[12] - .02)[sur]; f = np.abs(paroi(REL(V[F_].mean(1)))) < .08
    for c in range(3): j = I[F_[:, c]]; u = np.nonzero(f & (j >= 0))[0]; j = j[u]; u, j = (lambda g: (u[g], j[g]))((N_[u, c] * A[j]).sum(1) > .70); N_[u, c] = _n2(N_[u, c] * (1 - z[j, None]) + A[j] * z[j, None])
    return N_.reshape(-1, 3) @ R.T


def normales_(o, angle=34.0, apres=None):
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
    S_ = np.zeros((m, 3)); np.add.at(S_, L, (G[:, None] * W_[:, :, None]).reshape(-1, 3)); N_ = S_[L]; N_ = N_ / np.maximum(np.linalg.norm(N_, axis=1, keepdims=True), 1e-30); N_ = apres(o, N_) if apres else N_; me.normals_split_custom_set(N_.tolist()); me.update(); return o


def creux_de(P, L):
    """distance aux parois des evidements de la liste L"""
    m = np.full(len(P), 9.0)
    for g in L: m = np.minimum(m, np.abs(g(P)))
    return m


def cache_haut(P):
    """points des faces cachees de la garniture claire : dos contre le caisson, dessous de la peau d'embrasure et collerette, tranche contre la partie foncee, fond des fentes des penes, qui est double"""
    r = REL(P); d, w = r[2], r[4]; ch, fa, dos = tronc(r, True); q = paroi(r); g = np.minimum(np.minimum(2.39 - 4 * np.maximum(0, .35 - r[9]) - .573 * w + .819 * d, 1.22 - w), -q - .20); l = .0175 - vers_clair(P, r)
    return (((np.abs(dos) < .05) | (np.abs(g) < .05) | (np.abs(l) < .05)) & (np.minimum(np.minimum(np.abs(ch), np.abs(fa)), np.abs(q)) > .05)) | ((creux_de(P, TROUS_HAUT) < .05) & (f_haut(P, 1) < -.07))


def cache_bas(P):
    r = REL(P); ch, fa, dos = tronc(r, False); x, y, a = P.T; b = np.zeros(len(P), bool)
    for o, R_ in ((MV.BOUTON, .62), (MV.INT, .64)): b |= (np.hypot(y - o[1], a - o[2]) < R_ + .04) & (x > x_fond(a) + .05)
    return b | (f_acc(P) < -.14) | (((np.abs(dos) < .05) | (np.abs(.0175 + vers_clair(P, r)) < .05)) & (np.minimum(np.abs(ch), np.abs(fa)) > .05)) | ((creux_de(P, TROUS_BAS) < .05) & (f_bas(P, 1) < -.07))


def cache_acc(P): return (f_bas(P) < -.14) | (np.abs(P[:, 0] - x_fond(P[:, 2]) - .14) < .04) | ((creux_de(P, TROUS_ACC) < .05) & (f_acc(P, 1) < -.07))


def vives(f, clair=0):
    """aretes vives d'une garniture : (surface, coupe, chanfrein), pour la limite clair / fonce, les creux et chaque evidement"""
    L = [(lambda P: f(P, 2), lambda P: .0175 - clair * vers_clair(P, REL(P)), 0), (lambda P: tronc(REL(P), clair > 0)[0], lambda P: tronc(REL(P), clair > 0)[2], 0)] if clair else []; nu = lambda P: f(P, 1)          # la seconde : arete du chant sur le cadre de la porte
    if f is f_haut: L += [(nu, lambda P: (lambda r: f_ouv(P, r, paroi(r)))(REL(P)), 0), (lambda P: paroi(REL(P)), lambda P: (lambda r: r[2] - r[12])(REL(P)), 0), (nu, lambda P: fente_air(P, paroi(REL(P))), 0), (lambda P: paroi(REL(P)), lambda P: np.where((P[:, 1] > 17.0) & (P[:, 2] > -141.5), REL(P)[2] + 2.6, 9.0), 0)]
    if f is f_bas: L += [(lambda P: f(P, 3), lambda P: -f_creux(P), CH_BAS), (lambda P: f(P, 4), lambda P: -f_poche(P), CH_BAS), (lambda P: f(P, 5), lambda P: -f_marche(P), CH_BAS)] + [(lambda P: f(P, 6), LOGE_BAS[0], 0), (lambda P: f(P, 6), f_palette, 0)]
    if f is f_acc: L += [(lambda P: f(P, 2), lambda P: (lambda r: r[10] - AV_ACC(P[:, 2]) - r[2])(REL(P)), .13), (lambda P: f(P, 5), bout_acc, .05), (lambda P: f(P, 3), lambda P: np.interp(P[:, 2], _AF, _YB) - P[:, 1], .07), (lambda P: f(P, 4), f_av, .06)]
    return L + [(nu, g, 0) for g in {f_haut: TROUS_HAUT, f_bas: TROUS_BAS, f_acc: TROUS_ACC}[f]]


def accroche(V, L, t):
    """amene sur l'arete exacte, ou sur le bord du chanfrein le plus proche, les sommets qui en sont a moins de t : le maillage de la grille y fait des dents ; rend les sommets et leur marque"""
    V = V.copy(); m = np.zeros(len(V), bool)
    for f, g, c in L:
        k = np.nonzero(np.abs(C._par_paquets(g, V)) < 1.3 * t + c)[0]; k = k[np.abs(C._par_paquets(f, V[k])) < 1.3 * t + c] if len(k) else k
        if not len(k): continue
        best, B_ = np.full(len(k), 9.0), V[k].copy()
        for f0, g0 in (((0, -c), (-c, 0)) if c else ((0, 0),)):
            Q = V[k].copy()
            for _ in range(6):
                a, b, A, B = f(Q) - f0, g(Q) - g0, C.gradient(f, Q), C.gradient(g, Q); aa, bb, ab = (A * A).sum(1), (B * B).sum(1), (A * B).sum(1); D = np.maximum(aa * bb - ab * ab, 1e-2 * aa * bb + 1e-12)
                Q -= np.clip(((a * bb - b * ab) / D)[:, None] * A + ((b * aa - a * ab) / D)[:, None] * B, -.04, .04)
            e = np.where((np.abs(f(Q) - f0) < .006) & (np.abs(g(Q) - g0) < .006), np.linalg.norm(Q - V[k], axis=1), 9.0); w = e < best; best[w] = e[w]; B_[w] = Q[w]
        ok = best < t; V[k[ok]] = B_[ok]; m[k[ok]] = True
    return V, m


def repare(me):
    """ferme et nettoie un maillage reduit (pouces) : triangles nuls, faces doubles, petits trous"""
    bm = bmesh.new(); bm.from_mesh(me)
    for _ in range(6):
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=2e-3); bmesh.ops.triangulate(bm, faces=bm.faces); bm.faces.index_update(); vu, tue = {}, set()
        for f in bm.faces:
            c = frozenset(v.index for v in f.verts)
            if c in vu: tue |= {vu.pop(c), f}
            else: vu[c] = f
        for e in bm.edges:
            if len(e.link_faces) > 2: tue.add(min(e.link_faces, key=lambda f: f.calc_area()))
        if tue: bmesh.ops.delete(bm, geom=list(tue), context="FACES")
        b = [e for e in bm.edges if len(e.link_faces) == 1]
        if b: bmesh.ops.holes_fill(bm, edges=b, sides=8)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        if not tue and not b and all(f.calc_area() > 2e-6 for f in bm.faces): break
    bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()


def cale(f, V, F_, L, t):
    """derniere mise au point : sommets poses sur la surface, puis sur les aretes ; annulee la ou un triangle s'ecraserait ou se retournerait"""
    def nor(V): a, b, c = V[F_[:, 0]], V[F_[:, 1]], V[F_[:, 2]]; n = np.cross(b - a, c - a); s = np.linalg.norm(n, axis=1); return n / np.maximum(s, 1e-12)[:, None], s / 2
    n0, _ = nor(V); V1 = C._projette(f, V, 2, .02); V2, m = accroche(V1, L, t)
    for W_ in (V1, V):
        for _ in range(12):
            n, s = nor(V2); bad = (s < 5e-5) | ((n * n0).sum(1) < .35)
            if not bad.any(): return V2, m
            i = np.unique(F_[bad]); V2[i] = W_[i]; m[i] = False
    return V2, m


def bascule(f, V, F_, tours=10):
    """retourne les diagonales qui coupent une crete ou un creux : entre deux triangles voisins, garde celle qui reste le plus pres de la surface f = 0, jugee en trois points : au milieu seul, une diagonale qui traverse la peau de .2 in autour de la glace tombe juste sur l'autre face et passe pour bonne (encoche au bord haut de la glace)"""
    F_ = F_.copy(); tot = 0; ec = lambda p, q: np.max([np.abs(f(V[p] * (1 - s) + V[q] * s)) for s in (.25, .5, .75)], 0)
    for _ in range(tours):
        E = np.concatenate([F_[:, [0, 1]], F_[:, [1, 2]], F_[:, [2, 0]]]); O_ = np.concatenate([F_[:, 2], F_[:, 0], F_[:, 1]]); T_ = np.tile(np.arange(len(F_)), 3); k = E.min(1).astype(np.int64) * len(V) + E.max(1); i = np.argsort(k, kind="stable"); s = k[i]; j = np.nonzero(s[1:] == s[:-1])[0]; a, b = i[j], i[j + 1]          # a : premier triangle, arete dans son sens
        A, B_, C_, D_ = E[a, 0], E[a, 1], O_[a], O_[b]; exi = np.isin(np.minimum(C_, D_).astype(np.int64) * len(V) + np.maximum(C_, D_), k); g = np.nonzero(~exi & (C_ != D_) & (E[b, 0] == B_))[0]; A, B_, C_, D_, t0, t1 = A[g], B_[g], C_[g], D_[g], T_[a[g]], T_[b[g]]
        no = lambda p, q, r: np.cross(V[q] - V[p], V[r] - V[p]); n0, n1, m0, m1 = no(A, B_, C_), no(B_, A, D_), no(C_, A, D_), no(D_, B_, C_); l = lambda v: np.maximum(np.linalg.norm(v, axis=1), 1e-12); co = lambda p, q: (p * q).sum(1) / l(p) / l(q)
        e0, e1 = ec(A, B_), ec(C_, D_); mo = n0 / l(n0)[:, None] + n1 / l(n1)[:, None]; ha = lambda n, *p: l(n) / np.max([l(V[x] - V[y]) for x, y in ((p[0], p[1]), (p[1], p[2]), (p[2], p[0]))], 0)
        ok = (e0 - e1 > .003) & (co(m0, mo) > .25) & (co(m1, mo) > .25) & (ha(m0, C_, A, D_) > .006) & (ha(m1, D_, B_, C_) > .006); w = np.nonzero(ok)[0]; w = w[np.argsort(-(e0 - e1)[w])]; pris, neuf, n = set(), set(), 0
        for x in w:
            c = (min(C_[x], D_[x]), max(C_[x], D_[x]))
            if t0[x] in pris or t1[x] in pris or c in neuf: continue
            pris |= {t0[x], t1[x]}; neuf.add(c); F_[t0[x]] = (C_[x], A[x], D_[x]); F_[t1[x]] = (D_[x], B_[x], C_[x]); n += 1
        tot += n
        if not n: break
    return F_, tot


def conge_paroi(P):
    """points de la paroi dans les conges serres de l'embrasure, que la reduction doit moins toucher"""
    r = REL(P); k = np.nonzero((r[2] > -2.7) & (np.abs(r[4]) < 2.2))[0]; m = np.zeros(len(P), bool); k = k[np.abs(paroi(r[:, k])) < .04] if len(k) else k
    if len(k): s = np.concatenate([LV0[((g[:, None] - CV0) ** 2).sum(2).argmin(1)] for g in np.array_split(r[:2, k].T, 1 + len(k) // 4000)]); m[k] = ((s > 21.8) & (s < 26.4)) | (s > 62.8) | (s < 3.2)
    return m


def coule_(f, lo, hi, nom, tri, fin, cachee, L, pas=.075, part=.09, soin=None):
    """Comme C.coule, avec les aretes vives calees sur leur ligne exacte et une reduction en deux passes : d'abord les faces cachees, a qui reste la part donnee du budget, puis le tout."""
    t0 = time.time(); V, F_ = C.maille(f, lo, hi, pas); n0 = len(F_); V, m = accroche(V, L, .9 * pas); me = bpy.data.meshes.new(nom); me.from_pydata(V.tolist(), [], F_.tolist()); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o)

    def lit():
        me = o.data; V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); F_ = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", F_); return V.reshape(-1, 3), F_.reshape(-1, 3)

    def passe(libre, but, soin=None):
        n = len(o.data.polygons); d = o.modifiers.new("d", "DECIMATE"); d.ratio = min(but / n, 1.0); d.use_collapse_triangulate = True
        if libre is not None: o.vertex_groups.clear(); o.vertex_groups.new(name="w").add(np.nonzero(libre)[0].tolist(), 1.0, "REPLACE"); d.vertex_group = "w"; d.vertex_group_factor = 1.0
        if soin is not None: g = o.vertex_groups.new(name="w"); g.add(np.nonzero(~soin)[0].tolist(), 1.0, "REPLACE"); g.add(np.nonzero(soin)[0].tolist(), .5, "REPLACE"); d.vertex_group = "w"; d.vertex_group_factor = .03
        dg = bpy.context.evaluated_depsgraph_get(); dg.update(); m2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); v = o.data; o.data = m2; bpy.data.meshes.remove(v); o.vertex_groups.clear()
    k = C._par_paquets(cachee, V) & ~m; h = k[F_].all(1).sum(); passe(k, n0 - h + part * tri); n1 = len(o.data.polygons); passe(None, tri, soin(lit()[0]) if soin else None); me = o.data; me.name = nom
    repare(me); V, F_ = lit(); V, m2 = cale(f, V, F_, L, .05); F_, nb = bascule(f, V, F_); V, m2 = cale(f, V, F_, L, .05); F_, nc = bascule(f, V, F_); v = bpy.data.meshes.new(nom); v.from_pydata(V.tolist(), [], F_.tolist()); a = o.data; o.data = v; bpy.data.meshes.remove(a); me = o.data; me.name = nom; k = cachee(V)
    W_ = np.diag([IN, IN, IN, 1.0]) @ VERS_BLENDER; me.vertices.foreach_set("co", (V @ W_[:3, :3].T + W_[:3, 3]).ravel()); me.materials.clear(); me.materials.append(matiere(fin)); me.polygons.foreach_set("material_index", [0] * len(F_)); me.polygons.foreach_set("use_smooth", [True] * len(F_)); me.update()
    D = (C.DIRECTIONS / np.linalg.norm(C.DIRECTIONS, axis=1, keepdims=True)) @ (W_[:3, :3] / IN).T; ni = C._depliage(o, D); o["normales"] = "champ"; o.name = nom
    print("   coule %-22s %d -> %d -> %d triangles, dont %d caches, %d sommets cales sur les aretes puis %d, %d diagonales retournees, %d ilots, %.1f s" % (nom, n0, n1, len(F_), k[F_].all(1).sum(), m.sum(), m2.sum(), nb + nc, ni, time.time() - t0), flush=True); return o


def garnitures(quoi=("haut", "bas", "acc"), tri=(4060, 4120, 1580)):
    L = []; trous_()
    if "haut" in quoi: L.append(dict(p=normales_(coule_(f_haut, (15.2, 3.9, -146.6), (25.9, 28.8, -113.4), "PP_GARNITURE_HAUT", tri[0], "garniture_claire", cache_haut, vives(f_haut, 1), soin=conge_paroi), 50.0, redresse), nom="PP_GARNITURE_HAUT", os_=PP, atlas="C", densite=1.0, eclate=(-8, 0, 0), ref="[M] t980_pilote_z, n330kt_ml_pil, hls_vyb [O] figure du manuel", libelle="Garniture claire du haut de la porte, moulée autour de la glace"))
    if "bas" in quoi: L.append(dict(p=normales_(coule_(f_bas, (19.6, -11.4, -145.6), (25.9, 11.2, -113.0), "PP_GARNITURE_BAS", tri[1], "garniture_noire", cache_bas, vives(f_bas, -1)), 50.0), nom="PP_GARNITURE_BAS", os_=PP, atlas="C", densite=1.0, eclate=(-8, 0, 0), ref="[M] t980_pilote_z, n330kt_ml_pil, hls_vyb [O] figure du manuel", libelle="Garniture foncée du bas de la porte : creux du levier, poche et renfoncement où se replie le marchepied"))
    if "acc" in quoi: L.append(dict(p=normales_(coule_(f_acc, (19.4, .4, -142.2), (24.9, 7.8, -115.8), "PP_ACCOUDOIR", tri[2], "cuir_noir", cache_acc, vives(f_acc), .07, .08), 50.0), nom="PP_ACCOUDOIR", os_=PP, atlas="C", densite=1.1, eclate=(-12, 0, 0), ref="[M] hls_vyb, n330kt_ml_pil [O] figure du manuel", libelle="Accoudoir gainé de cuir, qui remonte à l'avant pour porter la bouche d'air"))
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


def anneau_(M, h=.19):
    """anneau d'air : joint blanc epais autour d'un trou ferme par un tamis [M] n960dh_pilote, hahf_pilote, t980_pilote_z"""
    r, t = AN_R, AN_T; return revolution([(-.08, r - .03), (h * .47, r - .01), (h * .9, r - .08), (h, r - .18), (h * .95, t + .14), (h * .53, t + .015), (-.12, t), (-.12, 0)], 28, "joint_blanc", seuil=42, fins=["joint_blanc"] * 6 + ["grille"]).T(M)


def cuvette(l, h, prof, r, fond=None):
    """doublure noire d'une fente de pene ; fond : ouverture (l, h, y) laissee dans son fond"""
    r = h / 2 - .036 if r is None else r - .02; return gobelet(X.rect(l - .07, h - .07, max(r, .02), pas=36), -prof + .03, -.012, "noir_mat", X.rect(fond[0], fond[1], .04, cy=fond[2], pas=90) if fond else None)


def doigt(v):
    """doigt basculant d'un pene, dans son repere : lame coudee autour de son axe"""
    a, c, b = v["pivot"], v["coude"], v["bout"]; k = lambda p, q, r, s, e, ch: X.bloc(X.enveloppe([(*p, r), (*q, s)], 10), -e, e, ch, "acier_poli")
    return (k(a, c, .125, .115, .066, .018) + k(c, (b[0], b[1] - .075), .112, .075, .082, .022) + X.bloc(cercle(*a, .15, 12), -.092, .092, .015, "acier_poli") + tige(-v["axe"], v["axe"], .06, 6, "visserie", .01).T(tra(*a, 0))).T(rot("X", 90))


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
    fe = fe + revolution([(.07, .345), (.105, .335), (.112, .30), (.09, .255), (.09, .13), (.15, .12), (.19, .075), (.20, 0)], 14, "inox_poli", seuil=40, fins=["inox_poli"] * 3 + ["noir_mat"] + ["inox_poli"] * 3).T(M) + anneau_(R["anneau"], .12)
    fe = fe + T.seme(T.vis_fraisee(d=.40, fin="visserie", empreinte="croix", h=.012, prof=.06, n=10), [sur_porte(f_haut, 60.35, -.84), sur_porte(f_haut, 47.1, -.89), sur_porte(f_bas, 18.5, -1.02)]) + tetes(sur_porte(f_bas, 34.4, -.72), [(0, 0)], .18, "visserie", 12)
    pb = lambda s, e: rep_peau(au([s], e)[0], float(d_bride(s)), dedans=True)[0]; fe = fe + X.bloc(X.enveloppe([(0, -.075, .15), (0, .075, .15)], 14), -.02, .12, .04, "visserie").T(pb(110.62, -1.66)) + revolution([(-.02, .17), (.04, .17), (.07, .13), (.07, 0)], 12, "visserie", seuil=40).T(pb(110.42, -1.05)) + X.bloc(X.rect(.50, .42, .10, pas=45), -.02, .10, .03, "plastique_blanc").T(pb(4.87, -.61))
    L.append(dict(p=garde_sens(fe), nom="PP_FERRURES_PORTE", os_=PP, atlas="D", densite=1.1, ouvert=1, eclate=(6, 0, 0), ref="[M] t980_pilote_z, hahf_pilote, n960dh_pilote, n330kt_ml_pil", libelle="Ferrures du chant de la porte : fentes des pênes, ferrure noire à quatre vis, plaque en D et son plot, anneau d'air et son tamis, vis, fixations dorées"))
    # voyants de verrouillage : godet noir, repere vert ; vis de la garniture
    vo = Piece(); g = revolution([(-.04, .22), (.022, .22), (.036, .20), (.030, .168), (.006, .152), (.006, 0)], 12, "plastique_noir", seuil=40) + X.bloc(X.rect(.08, .20, .035, pas=45), .003, .013, .003, "vert_vif")
    n = _n([.77, .62, .16])
    for M in (rep_sur(f_haut, (18.85, 22.75, -146.435), (.64, .34, .69)), rep_sur(f_haut, (17.0, 16.2, -121.2), (1.0, 0, 0)), rep_sur(f_haut, np.array([18.29, 24.49, -131.85]) - 3 * n, n)): vo = vo + g.T(M)
    M = rep_sur(f_bas, (20.0, 5.0, -136.1), (1.0, 0, 0)); vo = vo + (revolution([(-.04, .50), (.035, .50), (.065, .45), (.06, .42), (.012, .40), (.012, 0)], 20, "plastique_noir", seuil=40) + X.bloc(X.rect(.46, .72, .22, pas=30), .006, .035, .012, "plastique_blanc") + X.bloc(X.rect(.15, .46, .06, pas=45), .03, .042, .004, "vert_vif")).T(M)
    n = _n([.15, .97, .1]); vo = vo + T.vis_fraisee(d=.36, fin="garniture_grise", h=.02, prof=.05, n=10).T(rep_sur(f_haut, np.array([18.92, 25.1, -135.5]) - 4 * n, n)) + T.vis_fraisee(d=.46, fin="visserie", h=.03, prof=.06, n=10).T(rep_sur(f_bas, (18.5, -1.68, -118.22), (1.0, 0, 0)))
    vo = vo + somme([tetes(rep_sur(f_bas, (18.5, y, a), (1.0, 0, 0)), [(0, 0)], .21, "plastique_noir", 12) for y, a in ((-8.40, -123.40), (-8.37, -119.70))])
    L.append(dict(p=vo, nom="PP_VOYANTS", os_=PP, atlas="C", densite=1.6, ouvert=1, eclate=(-13, 0, 0), ref="[O] figure du manuel [M] t980_pilote_z, n330kt_ml_pil", libelle="Voyants de verrouillage des pênes, à repère vert, et vis des garnitures"))
    # bouche d'air orientable au bout de l'accoudoir
    bo = revolution([(-.44, 0), (-.44, .775), (-.012, .775), (-.012, 1.04), (.03, 1.04), (.05, .99), (.045, .84), (.01, .79), (-.10, .765), (-.40, .74), (-.40, 0)], 28, "plastique_noir", seuil=40)
    a = [22, 40, 58, 72, 84]; bu = revolution([(-.40, .30), (-.40, .60)] + [(-.42 + .60 * math.sin(v * RAD) * .72, .10 + .62 * math.cos(v * RAD) * .95) for v in a[:4]] + [(-.06, .30), (-.20, .27)], 20, "noir_mat", ferme=True, seuil=60)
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
    return dict(p=garde_sens(m), nom="PP_COUTURES", os_=PP, atlas="C", densite=1.6, niv=1, ouvert=1, eclate=(-15, 0, 0), ref="[M] t980_pilote_z, hls_vyb", libelle="Couture contrastée de l'accoudoir et rainure du panneau avant")


def pt_qvd(q, v, d):
    """point du montant oblique : q le long du montant, v en travers (repere de la poignee de maintien), d sous la peau"""
    a, y = -129.2 + .809 * q + .588 * v, 22.2 - .588 * q + .809 * v; x = np.linspace(17.0, 26.0, 451); r = REL(np.stack([x, np.full(451, y), np.full(451, a)], 1))[2] - d; i = max(int((r > 0).argmax()), 1); return np.array([x[i - 1] + (x[i] - x[i - 1]) * r[i - 1] / (r[i - 1] - r[i]), y, a])


def bord5(L, d, dl, c):
    """points (u, a) de la paroi pres du bord libre, a la profondeur d, decales de c vers la glace ; L : (coin, part de l'angle), ou (coin, 1 + part du cote qui le suit)"""
    k = np.where(d > dl - FAC, 0, 1); O_ = np.zeros((len(L), 2)); n = len(L)
    for z in (0, 1):
        e, R = cotes5(d, dl, z); a, b = [np.stack([e(i, np.full(n, v))[0] for i in range(5)], 1) for v in (99.0, -99.0)]; s = [np.stack([e(i, np.full(n, v))[1] * np.ones(n) for i in range(5)], 1) for v in (99.0, -99.0)]

        def coin(m, j, g):
            o = S5[j] + MI5[j] @ [a[m, j - 1] - R[m, j], b[m, j] - R[m, j]]; f = SA5[j - 1] + g * DA5[j]; h = (1 - g) * s[0][m, j - 1] + g * s[1][m, j]; return o + (R[m, j] - c * math.sqrt(1 + h * h)) * np.array([math.cos(f), math.sin(f)])
        for m, (j, g) in enumerate(L):
            if k[m] == z: O_[m] = coin(m, j, g) if g <= 1 else coin(m, j, 1.0) * (2 - g) + coin(m, (j + 1) % 5, 0.0) * (g - 1)
    return O_


def bords_embrasure():
    """bord net de l'embrasure tout autour de la glace, bague et fond noir de la fente d'air courbe, doublure noire de la fente de la poignee de maintien"""
    def tour(C_):
        dl = np.full(len(C_), -1.0)
        for _ in range(3): dl = REL(K.point(bord5(C_, dl, dl, 0.0), dl - .1))[12]
        return K.point(bord5(C_, dl, dl, 0.0), dl), dl
    fi = [(j, g) for j in range(5) for g in np.linspace(0, 2, 61)[:-1]]; A = tour(fi)[0]; m = len(fi); A = np.r_[A, A[:1]]; I = [30 * i for i in range(11)]          # tour du bord libre : conges et cotes, en prenant des points jusqu'a suivre la ligne exacte a .014 in pres
    while True:
        t = np.interp(np.arange(m + 1), I, np.arange(len(I))); i = np.minimum(t.astype(int), len(I) - 2); a, b = A[np.array(I)[i]], A[np.array(I)[i + 1]]; e = b - a; g = np.clip(((A - a) * e).sum(1) / np.maximum((e * e).sum(1), 1e-9), 0, 1); r = np.linalg.norm(A - a - g[:, None] * e, axis=1); k = int(r.argmax())
        if r[k] < .014: break
        I = sorted(I + [k])
    G = []; C_ = [fi[i] for i in I[:-1]]; dl = tour(C_)[1]
    for u, c in ((-.42, -.07), (-.17, .007), (-.03, .017), (.025, .011), (.045, -.02), (.045, -.12), (-.10, -.16)): G.append(K.point(bord5(C_, dl + u, dl, c), dl + u))
    p = coque(np.stack(G, 1), "garniture_claire", True); A, N = ligne_air(); t = np.gradient(A, axis=0); t -= (t * N).sum(1, keepdims=True) * N; t /= np.linalg.norm(t, axis=1, keepdims=True); b = np.cross(N, t); f = np.arange(36, 145, 36) * RAD
    P, U_, Z_ = [list(x) for x in (A, b, N)]; e = lambda i, sg: [(A[i], sg * (math.cos(v) * b[i] + math.sin(v) * t[i]), N[i]) for v in f]; R = list(zip(A, b, N)) + e(-1, 1) + list(zip(A[::-1], -b[::-1], N[::-1])) + e(0, -1)          # tour de la fente : (ligne, direction, normale)
    p = p + coque(np.array([[c + x * u + z * v for x, z in ((.092, -.125), (.092, .008), (.101, .024), (.118, .030), (.150, .024), (.180, -.016), (.125, -.125))] for c, u, v in R]), "garniture_claire", ferme=True)
    B_ = A.copy(); B_[0] -= .07 * t[0]; B_[-1] += .07 * t[-1]; p = p + coque(np.stack([B_ + x * b + z * N for x, z in ((-.105, -.105), (.105, -.105), (.105, -.085), (-.105, -.085))], 1), "noir_mat")

    p = p + poignee_maintien()
    return dict(p=X.lisse(p, 55), nom="PP_BORDS_EMBRASURE", os_=PP, atlas="C", densite=1.2, eclate=(-9, 1, 0), ref="[M] t980_pilote_z, hahf_pilote, n960dh_pilote [P] poignee_porte_pilote, n964bl_46_pilote", libelle="Bord de l'embrasure de la glace, fente d'air courbe du montant avant, poignée de maintien du montant oblique et son ouverture")


def poignee_maintien():
    """poignee de maintien : le montant oblique s'epaissit devant la paroi, avec une rampe en haut, un bord libre rond et un bout franc en bas ; sous le bord, bague et fond noir de l'ouverture en amande"""
    def hp(q, d, c):
        """point a la profondeur d, decale de c de la paroi vers la glace ; q : abscisse, ou fonction de v"""
        f = q if callable(q) else lambda v: q + 0 * v; v = np.arange(-1.9, 1.5, .05); X_ = np.array([pt_qvd(float(a), b, d) for a, b in zip(f(v), v)]); g = paroi(REL(X_)) - c; i = max(int((g <= 0).argmax()), 1); s = float(v[i - 1] + .05 * g[i - 1] / (g[i - 1] - g[i])); return pt_qvd(float(f(s)), s, d)
    G = []; rr = np.array(R_HP)[::-1]; dl = -D_HP
    for q0, c in ((-.432, None), (-.42, 0), (.0, 0), (.45, 0), (.78, -.004), (.95, 0), (1.5, 0), (2.1, 0), (2.7, 0), (3.3, 0), (3.9, 0), (4.40, 0), (4.50, -.014), (4.54, -.05), (4.55, None)):          # stations : les lignes du haut et du bas sont penchees en travers du montant
        w = float(lisse_(q0, 1.2, 3.8)); f = lambda v: q0 + np.clip(v + 1.1, 0, 1.2) * (1 - w) + .777 * (v + .85) * w; m = float(np.clip(.15 + .654 * (q0 + .42), .15, 1.0)); da = float(REL(hp(f, -3.05, 0.0)[None])[10, 0]) + .12; S_ = [(da - .02, -.06)]
        for d, e in [(da + (dl - .08 - da) * u, 0.0) for u in (0, .20, .41, .62, .82, 1.0)] + [(dl - .040, -.0107), (dl - .011, -.04), (dl, -.08)]: k = float(np.interp(d, rr[:, 0], rr[:, 1])); S_.append((d, -.06 if c is None else max(m * k, min(.045, k)) + e + c))
        G.append([hp(f, d, e) for d, e in S_ + [(dl, -.066), (-2.3, -.075)]])
    p = coque(np.array(G), "garniture_claire"); k = np.interp(np.arange(len(OUV_HP)), [0, 1, 3, 5], [.0, .3, .8, 1.0]); G = []
    for (q, d), n, a in zip(OUV_HP, OUV_N, k): G.append([hp(q + x * n[0], d + x * n[1], z) for x, z in ((0, -.066), (0, .030 * a - .022), (.014 * a, .042 * a - .022), (.05 * a, .040 * a - .022), (.10 * a + .004, -.022), (.05, -.066))])
    p = p + coque(np.array(G)[::-1], "garniture_claire"); i = OUV_HP[:, 0]; h = [(q, float(np.interp(q, i[:11], OUV_HP[:11, 1])) + .06) for q in np.linspace(-.12, 3.02, 8)]; return p + coque(np.array([[hp(q, d, c) for d, c in ((e, -.050), (-1.99, -.050), (-1.99, -.070), (e, -.070))] for q, e in h]), "noir_mat")


PLAC = (-129.76, -120.34)                                                             # placard 1 : ses deux bouts (a) [M] trois cameras


def placard_limites():
    """plaque des limites d'emploi : feuille mince a coins ronds, collee sur l'appui sous la glace et pliee sur l'arete du chanfrein, jusqu'a la crete [O] manuel, plaquette n° 1 : sous la glace avant gauche [M] t980_pilote_z, n330kt_ml_pil, hls_vyb [P] poignee_porte_pilote, n964bl_46_pilote"""
    A0, A1 = PLAC; k = np.nonzero((LV0[:-1] > 4) & (LV0[:-1] < 19))[0]; g, u0 = np.polyfit(CV0[k, 1], CV0[k, 0], 1); H0, H1, _ = DE.PLI; R_ = .20; lg = (A1 - A0) * math.sqrt(1 + g * g); w = _n([-1.0, g])                         # la plaque suit le bord bas de la glace, droit
    ts = np.r_[0, .05, R_ * .55, R_, np.linspace(R_, lg - R_, 9)[1:-1], lg - R_, lg - R_ * .55, lg - .05, lg]; k = np.minimum(ts, lg - ts); re = np.where(k < R_, R_ - np.sqrt(np.maximum(R_ ** 2 - (R_ - np.minimum(k, R_)) ** 2, 0)), 0.0); S_, B_ = [], []
    for t, c in zip(ts, re):
        a_ = A0 + (A1 - A0) * t / lg; q = np.array([g * a_ + u0, a_]); s = max(float(LV0[((CV0 - q) ** 2).sum(1).argmin()]), 2.8); wi, pv, pw = (float(x) for x in paroi_v(s)); n0, n1 = np.array([-1, -pv]) / math.hypot(1, pv), np.array([-1, -pw]) / math.hypot(1, pw); nm = _n(n0 + n1); nm = nm / (nm @ n0)
        e0, e1 = np.array([-pv, 1]) / math.hypot(1, pv), np.array([pw, -1]) / math.hypot(1, pw); O_ = np.array([wi, -2.6]); L_ = [(O_ + e0 * (H0 - c), n0), (O_, nm), (O_ + e1 * (H1 - c), n1)]; f = lambda p: K.point(np.array([q + p[0] * w]), np.array([p[1]]))[0]
        S_.append([f(p + .004 * n) for p, n in L_] + [f(p + .024 * n) for p, n in L_[::-1]]); B_.append([f(p + .024 * n) for p, n in L_])
    p = coque(np.array(S_), "plaque_alu"); B_ = np.array(B_); x = _n(B_[-4, 1] - B_[3, 1])
    for nom, k0, k1 in (("pp_limites_h", 0, 1), ("pp_limites_b", 1, 2)):
        l, h = DE.TAILLES[nom]; y = _n(B_[6:9, k0].mean(0) - B_[6:9, k1].mean(0)); m = (B_[3, 1] + B_[-4, 1]) / 2 + y * (.005 + h / 2) * (1 if k0 == 0 else -1); n = _n(np.cross(x, y)); n = n if n[0] < 0 else -n
        DECORS.append(dict(nom=nom, sur="PP_PLACARD", o=tuple(m + .4 * n), n=tuple(n), x=tuple(_n(x - (x @ n) * n)), l=l, h=h, forme="rect", libelle="Placard des limites d'emploi : vitesses, masses, centrage, facteurs de charge", ref="[O] manuel, section 2.9, plaquette n° 1"))
    return dict(p=p, nom="PP_PLACARD", os_=PP, atlas="C", densite=1.0, eclate=(-10, 3, 0), ref="[O] manuel, plaquette n° 1 [M] t980_pilote_z, n330kt_ml_pil, hls_vyb [P] poignee_porte_pilote", libelle="Plaque des limites d'emploi, sur l'appui sous la glace du pilote")


def gache(xt, yt):
    """Gache d'un pene, dans son repere (X le long du contour, Y vers la cabine, Z vers la baie), pour un bout de pene en (xt, yt). Tole doree satinee : une moitie a plat sur la bande rivetee, l'autre pliee vers le bas en deux ailes ;
    entre elles une langue, dans le plan de la premiere moitie, qui se retrecit vers la cabine et que portent deux equerres triangulaires ; fente ou entre le pene, avec son axe d'acier et sa rondelle [P] n330kt_XF."""
    fi = "cadmium_jaune"; y0, yp, y1, y2 = -1.28, -.46, .12, yt + .42; z1, e, an = .185, .075, 21.0; l0, l2 = .42, .23          # y : bord exterieur, pli, bout des ailes, bout de la langue ; z1 : face vue ; an : pliage des ailes ; l0, l2 : demi-largeurs de la langue
    lt = lambda y: l0 + (l2 - l0) * (y - yp) / (y2 - yp); zt = lambda y: z1 - .045 * max(y - yp, 0) / (y2 - yp); zw = lambda y: z1 - math.tan(an * RAD) * (y - yp); r = .30
    co = [(.98 - r + r * math.sin(a * RAD), y0 + r - r * math.cos(a * RAD)) for a in (0, 22.5, 45, 67.5, 90)] + [(.98, yp), (lt(yp), yp), (lt(y2 - .06), y2 - .06), (l2 - .06, y2)]; co = co + [(-x, y) for x, y in co[::-1]]
    fe = [(.17, -.60), (.135, y2 - .30), (.09, y2 - .24), (-.09, y2 - .24), (-.135, y2 - .30), (-.17, -.60)] + [(.17 * math.cos(a * RAD), -.60 + .17 * math.sin(a * RAD)) for a in (216, 252, 288, 324)]
    p = X.bloc(co, z1 - e, z1, .014, fi, trous=[fe]); k = p.v[:, 1] > yp; p.v[k, 2] -= .045 * (p.v[k, 1] - yp) / (y2 - yp)                                                                     # moitie a plat et langue, percees de la fente
    for sg in (-1, 1):                                                                # ailes pliees, coin arrondi ; equerres : du bord de la langue a l'aile, puis jusqu'au bout de la langue
        l = (y1 - yp) / math.cos(an * RAD); p = p + X.bloc([(sg * .98, 0), (sg * .98, l - .24), (sg * .91, l - .08), (sg * .76, l), (sg * (lt(y1) + .005), l), (sg * (lt(yp) + .005), 0)], -e, 0, .012, fi).T(tra(0, yp, z1) @ rot("X", -an))
        p = p + coque(np.array([[(sg * (lt(y) - .003), y, zt(y) - .012), (sg * (lt(y) - .003), y, b), (sg * (lt(y) - .06), y, b), (sg * (lt(y) - .06), y, zt(y) - .012)] for y, b in ((yp - .02, z1 - .05), (y1, zw(y1) - .05), (y2 - .02, zt(y2) - e - .01))]), fi)
    p = p + coque(np.array([[(-(lt(max(y, yp)) - .05), y, z), (lt(max(y, yp)) - .05, y, z), (lt(max(y, yp)) - .05, y, z - .04), (-(lt(max(y, yp)) - .05), y, z - .04)] for y, z in ((-.80, .045), (-.45, .03), (.05, -.05), (.35, .0), (y2 - .10, .06))]), fi)          # fond de la fente
    ax = y2 - .25; p = p + (tige(0, .62, .06, 12, "acier_poli", .015) + tige(.53, .61, .086, 12, "joint_blanc", .01)).T(tra(0, ax - .62, .065) @ rot("X", -90)) + X.bloc(cercle(0, y2 - .12, .045, 8), zt(y2) - .01, zt(y2) + .02, .01, "visserie")          # axe, rondelle claire, petit rivet du bout
    v = T.vis_fraisee(.38, "visserie", n=10, h=.075, prof=.05); A = tra(0, yp, z1) @ rot("X", -an); return (p + somme([v.T(M) for M in (tra(-.66, -.93, z1) @ rot("Z", 20), tra(.66, -.93, z1) @ rot("Z", 65), A @ tra(-.69, .33, 0) @ rot("Z", 15), A @ tra(.69, .33, 0) @ rot("Z", 50))])).T(tra(xt, 0, 0))


def details_cadre():
    L = []; fe = Piece(); go = Piece()
    for n, s in zip(("PP_PENE_HAUT", "PP_PENE_AV"), S_RECEPT):                       # gaches dorees [P] n330kt_XF
        v = MV.PENES[n]; M = rep_chant(s, -1.92, .10) @ RX; t = np.linalg.inv(M) @ rep_pene(n) @ [v["bout"][0], v["y"], v["bout"][1], 1]; go = go + gache(float(t[0]), float(t[1])).T(M)
    L.append(dict(p=X.propre(go), nom="PP_GACHES", os_=FU, atlas="D", densite=1.2, ouvert=1, eclate=(4, 2, 0), ref="[P] n330kt_XF [M] ho_pilote, dh_pilote", libelle="Gâches dorées des deux pênes du pan oblique : platine à quatre vis, langue fendue portée par deux équerres, axe d'acier où se pose le pêne"))
    for n, (l, h, z, x, y) in (("PP_PENE_AR", (1.24, .66, .27, -.04, -.09)), ("PP_PENE_BAS", (1.35, .90, .24, 0, 0))):    # fentes des penes arriere et bas : boitier noir en saillie sur l'habillage, ou entre le bout du pene ; x, y : decalage pour rester sur le plat de l'habillage
        v = MV.PENES[n]; t = (rep_pene(n) @ [.06, v["y"], v["bout"][1], 1])[:3]; M = sur_cadre(abs_ex(t), float(REL(t[None])[2][0])) @ tra(x, y, 0); fe = fe + X.bloc(X.rect(l, h, .15, pas=30), -.10, z, .03, "plastique_noir", trous=[X.rect(l - .32, h - .28, .08, pas=45)]).T(M) + X.bloc(X.rect(l - .24, h - .20, .08, pas=45), -.05, .012, 0, "noir_mat").T(M)
    M = sur_cadre(44.65, -1.62); fe = fe + X.bloc(X.rect(1.72, 1.02, .30, pas=30), -.05, .09, .03, "peinture_noire").T(M) + tetes(M, [(sx * .62, sy * .30, .085) for sx in (-1, 1) for sy in (-1, 1)], .11) + revolution([(.07, 0), (.07, .21), (.17, .15), (.20, .08), (.20, 0)], 12, "acier_poli", seuil=40).T(M)          # ferrure noire a quatre vis, et son plot clair [P] fhahf (ho_pilote)
    M = sur_cadre(s_y(14.7, True), -2.12); fe = fe + revolution([(-.03, 0), (-.03, .19), (.035, .19), (.05, .165), (.03, .135), (.03, 0)], 14, "chrome", seuil=40).T(M) + revolution([(.02, 0), (.02, .13), (.055, .11), (.085, .06), (.09, 0)], 12, "vert_vif", seuil=60).T(M)          # petit voyant vert
    fe = fe + anneau_(sur_cadre(26.74, -3.08), .10)
    M = rep_chant(S_CORDON, -1.96, -.004) @ RX; fe = fe + X.bloc(X.rect(1.62, .44, .17, cy=-.02, pas=30), -.014, .034, .010, "alu_brosse").T(M) + X.bloc(X.rect(.33, .20, .02, cy=.18, pas=90), -.075, -.040, .005, "alu_brosse").T(M) + tetes(M, [(-.46, .05, .02), (.46, .05, .02)], .065, "cadmium_jaune", 10)          # equerre claire du cordon, glissee sous le bord de l'habillage, et ses deux rivets [P] n330kt_XF
    M = sur_cadre(s_y(2.35, False), -2.90); fe = fe + revolution([(-.02, .41), (-.02, .845), (.41, .845), (.46, .79), (.46, .47), (.40, .41)], 20, "caoutchouc_noir", ferme=True, seuil=40).T(M) + revolution([(-.02, .345), (-.02, .42), (.52, .42), (.535, .36)], 16, "alu_brosse", ferme=True, seuil=40).T(M)          # bague de mousse et son tube
    M = sur_cadre(s_y(-2.05, False), -2.42); fe = fe + X.bloc(X.rect(.95, .56, .16, pas=30), -.04, .30, .07, "plastique_noir").T(M) + tetes(M, [(.22, 0, .29)], .10)
    L.append(dict(p=fe, nom="PP_FERRURES_CADRE", os_=FU, atlas="D", densite=1.0, ouvert=1, eclate=(-3, 0, 0), ref="[M] n330kt_XF, ho_pilote, dh_pilote", libelle="Ferrures de l'encadrement : fentes des pênes, ferrure noire à quatre vis, voyant vert, anneau et sa grille, équerre du cordon, bague de mousse"))
    # cordon : trace porte ouverte, en (d, e) devant le montant : il sort de l'echancrure, passe sur l'equerre et sur le joint, contourne l'arete de la baie, puis file vers la porte ; ramene porte fermee par l'inverse de sa pose
    P1 = F.matrice(*F.AXES["PORTE_PILOTE"]); Mo = MV.pose_cordon(P1, 1.0); b = F.applique(P1, MV.CORDON[1][None])[0]; q, w, _ = au(S_CORDON); l = [K.point(q + e * w, d)[0] for d, e in ((-2.44, .20), (-2.38, .06), (-2.22, -.12), (-1.98, -.175), (-1.45, -.225), (-.70, -.165), (-.10, -.15), (.18, -.10))]
    p = X.cable(l + [l[-1] + .43 * (b - l[-1]) + np.array([.04, 0, -.11]), b], .11, 8, "gaine_verte", pas=.36); p.v = F.applique(np.linalg.inv(Mo), p.v)
    L.append(dict(p=X.lisse(p, 150), nom="PP_CORDON", os_="PP_CORDON", atlas="D", densite=1.2, eclate=(2, 0, 3), ref="[P] n330kt_XF [M] n330kt_ml_pil", libelle="Cordon vert tressé qui retient la porte ouverte ; il sort d'une échancrure de l'habillage")); return L


# ================================================================== etiquettes rouges et blanches de l'interieur [O] planche 088 [M] position croisee sur trois photos
def etiquettes():
    for A, lib in ((DE.ARC_PULL, "Étiquette PULL & TURN : sens du levier intérieur"), (DE.ARC_HOLD, "Étiquette HOLD TO UNLOCK, autour du bouton")):
        t = A["haut"] * RAD; x0, x1, y0, y1 = A["boite"]; Y_ = np.array([math.cos(t), math.sin(t)]); X_ = np.array([math.sin(t), -math.cos(t)]); o = np.array(A["c"]) + X_ * (x0 + x1) / 2 + Y_ * (y0 + y1) / 2          # plan (a, y)
        DECORS.append(dict(nom=A["nom"], sur="PP_GARNITURE_BAS", o=(float(x_fond(o[0])) - .25, float(o[1]), float(o[0])), n=(-1.0, 0, 0), x=(0, float(X_[1]), float(X_[0])), l=x1 - x0, h=y1 - y0, forme="rect", libelle=lib, ref="[O] planche 088 [M]"))
    for n, c in (("pp_hold_pointe_g", -.5), ("pp_hold_pointe_d", .5)):                  # en deux moities, pour suivre l'arrondi de la bague
        l, h = DE.TAILLES[n]; DECORS.append(dict(nom=n, sur="PP_BAGUE_BOUTON", o=(MV.BOUTON[0] - .6, MV.BOUTON[1] + 1.015 - h / 2, MV.BOUTON[2] + c * (l - .012)), n=(-1.0, 0, 0), x=(0, 0, 1.0), l=l, h=h, forme="rect", libelle="Pointe rouge de l'étiquette HOLD TO UNLOCK, vers le bouton", ref="[O] planche 088 [P] poignee_porte_pilote"))
    return []

# ================================================================== assemblage
def pieces():
    L = []; q = os.environ.get("PP"); q = q.split(",") if q else None; DECORS[:], LIGNES[:], FEUX[:] = [], [], []
    for nom, f in (("tole", porte_tole), ("tole", caisson), ("cadre", cadre), ("cadre", habillage), ("cadre", seuil), ("charnieres", charnieres), ("poignee", poignee), ("phare", phare), ("leviers", levier_int),
                   ("haut", lambda: garnitures(("haut",))), ("bas", lambda: garnitures(("bas",))), ("acc", lambda: garnitures(("acc",))), ("details", details_porte), ("cadre", details_cadre), ("bas", etiquettes)):
        if q is None or nom in q: L += f()
    return L
