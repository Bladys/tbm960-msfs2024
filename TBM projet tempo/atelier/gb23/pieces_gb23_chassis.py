# -*- coding: utf-8 -*-
"""Châssis du groupe de parc Guinault GB2/3 : cadre en tube soudé, arceaux, plateau, batterie, essieu, trois roues, chape, fourche et timon en tôle pliée.

Longueurs en MILLIMÈTRES dans les fonctions, dans l'ordre (x gauche, h hauteur, a avant) ; converties en pouces à la sortie. Cotes communes : cotes_gb23 (G) ; relevés propres au châssis ci-dessous (plan du constructeur à 1,43 mm par pixel, photo redressée).
Les tôles pliées percées (fourche, timon) sont dessinées à plat puis portées sur leur forme pliée par feuille() : normales exactes, épaisseur constante, bords tombés des trous d'un seul tenant."""
import math
import numpy as np
import cotes_gb23 as G
import tolerie as T
from geo import Piece, somme, revolution, lisse, six_pans
from formes import repere, balaye, bloc, adouci, norme

m = 1 / 25.4
JAUNE, GRIS, BLEU, PNEU, JANTE, ZINC, CADM, INOX, POLI, GOMME, PLAST, VIS = "gb_jaune", "gb_gris", "gb_bleu", "gb_pneu", "gb_jante", "gb_zingue", "cadmium_jaune", "inox", "inox_poli", "caoutchouc_noir", "plastique_noir", "visserie"
MIR = np.diag([-1.0, 1, 1, 1])
# repères des profils extrudés : (u, v) du contour et direction de l'extrusion, écrits dans (x, h, a)
R_A = np.eye(4); R_X = np.array([[0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]]); R_H = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])      # R_A : contour (x, h) le long de a ; R_X : contour (a, h) le long de x ; R_H : contour (x, a) le long de h

# ================================================================== relevés du châssis (mm)
RT = G.TUBE / 2; XL = G.LONGERON["x"]                                            # rayon des tubes, écart des longerons
H_U, H_L, H_N = 121.0, 147.0, 255.0                                              # axe du tube : pare-chocs arrière (plan : bords à 108 et 134), longeron avant (plan : 129 et 164 ; photo : 142 et 167), nez sous le capot
OBL = (381.6, .3103)                                                             # remontée oblique : a de l'axe à la hauteur H_L et pente da/dh, à 18,6 mm du bord bas avant du capot (joint juste pincé)
FIN_NEZ = (60.8, H_N, 515.0)                                                     # bout des tubes, noyé dans les flasques de la chape
X_M = 203.0                                                                      # montants des deux arceaux
H_AV, H_AR = 597.0 - G.ARCEAU_AV["d"] / 2, 579.0                                 # axes des traverses hautes ; arceau avant : son dessus est au niveau du dessus du capot
A_S, H_S, X_S, R_S = -299.0, G.SUPPORT_BAC["h"], G.SUPPORT_BAC["x"], 65.0         # tubes sous le grand bac : partie verticale, axe horizontal, écart, cintrage
X_CH = (58.3, 63.3)                                                              # flasques de la chape
BOULON = (487.0, 139.0)                                                          # boulon de chape (a, h) : plan (487, 138) et photo (490, 130) ; G.FOURCHE donnait (500, 170)


# ================================================================== outils
def V3(*q): return np.array(q, float)
def unit(v): return np.asarray(v, float) / np.linalg.norm(v)
def bl(C, z0, z1, c=.6, fin=JAUNE, M=R_A, bas=None, trous=(), haut=None):
    """prisme à arêtes chanfreinées ; c = 0 : arêtes vives"""
    if not c and not trous: return pr(C, z0, z1, fin, M)
    return bloc([(x * m, y * m) for x, y in C], z0 * m, z1 * m, c * m, fin, (c if bas is None else bas) * m, [[(x * m, y * m) for x, y in t] for t in trous], haut).T(M)
def rv(P, n, fin, o, z, x=None, **k): return revolution([(a * m, r * m) for a, r in P], n, fin, **k).T(repere(np.asarray(o, float) * m, z, x))      # révolution [(z, r)] posée en o le long de z
def rond(P, r, pas=30.0): return adouci([tuple(q) for q in P], r, pas)
def carre(x0, x1, y0, y1, r=0.0, pas=30.0): return rond([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], r, pas)
def deux(p): return p + p.T(MIR)
def seme(p, L): return somme([p.T(repere(np.asarray(q[0], float) * m, *q[1:])) for q in L])
def disque(r, n, cx=0.0, cy=0.0, a0=0.0): return [(cx + r * math.cos(a0 + 2 * math.pi * i / n), cy + r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]


def chemin(P, R=0.0, pas=22.5):
    """polyligne dont chaque coin est arrondi au rayon R (ou un rayon par coin) ; rayon 0 : le coin reste, en onglet"""
    P = [np.asarray(q, float) for q in P]; out = [P[0]]
    for i in range(1, len(P) - 1):
        r = R[i - 1] if hasattr(R, "__len__") else R; b = P[i]; u, v = P[i - 1] - b, P[i + 1] - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); u, v = u / lu, v / lv; ang = math.acos(np.clip(u @ v, -1, 1))
        if r <= 0 or ang > math.pi - .02: out.append(b); continue
        d = min(r / math.tan(ang / 2), .49 * lu, .49 * lv); r = d * math.tan(ang / 2); o = b + unit(u + v) * r / math.sin(ang / 2); e0, e1 = (b + u * d - o) / r, (b + v * d - o) / r; tot = math.pi - ang; n = max(1, math.ceil(math.degrees(tot) / pas - .01))
        out += [o + r * (math.sin(tot * (1 - k / n)) * e0 + math.sin(tot * k / n) * e1) / math.sin(tot) for k in range(n + 1)]
    return np.array(out + [P[-1]])


def tub(P, r=RT, R=0.0, n=16, fin=JAUNE, pas=22.5, coupes=(None, None), aplat=None, bouts=True):
    """tube cintré d'axe P (mm) ; coupes : (point, normale) du plan où chaque bout est tranché"""
    Q = chemin(P, R, pas); p = balaye(Q * m, r * m, n, fin, bouts, aplat=aplat)
    for i0, t, c in ((0, Q[1] - Q[0], coupes[0]), (n * (len(Q) - 1), Q[-1] - Q[-2], coupes[1])):
        if c is not None: o, N, t = np.asarray(c[0], float) * m, np.asarray(c[1], float), unit(t); v = p.v[i0:i0 + n]; p.v[i0:i0 + n] = v + (((o - v) @ N) / (t @ N))[:, None] * t
    return p


def cordon(P, r=3.2, fin=JAUNE, n=3):
    """cordon de soudure fermé, en écailles : bourrelet de rayon r le long de la boucle P (mm) ; la section enfle et maigrit d'un anneau sur l'autre"""
    P = np.asarray(P, float); k = len(P); c = P.mean(0); t = np.roll(P, -1, 0) - np.roll(P, 1, 0); t /= np.linalg.norm(t, axis=1, keepdims=True); u = P - c; u -= (u * t).sum(1, keepdims=True) * t; u /= np.linalg.norm(u, axis=1, keepdims=True); w = np.cross(t, u); V, F, UV = [], [], []; l = np.r_[0, np.cumsum(np.linalg.norm(np.roll(P, -1, 0) - P, axis=1))]; c = 2 * math.pi * r / n
    for i in range(k):
        s = r * (1.0 if i % 2 else .74); V += [P[i] + s * (math.cos(g) * u[i] + math.sin(g) * w[i]) for g in (2 * math.pi * (q + .5) / n for q in range(n))]
    for i in range(k):
        j = (i + 1) % k
        for q in range(n): z = (q + 1) % n; F.append((i * n + q, i * n + z, j * n + z, j * n + q)); UV.append([(l[i] * m, q * c * m), (l[i] * m, (q + 1) * c * m), (l[i + 1] * m, (q + 1) * c * m), (l[i + 1] * m, q * c * m)])
    return Piece().ajoute(np.array(V) * m, F, UV, fin)


def selle(o, r, cible, k=12):
    """boucle où un montant vertical de rayon r, d'axe (x, a) = o, touche un tube horizontal cible = (x, h, rayon) couché le long de a"""
    x0, a0 = o; xt, ht, rt = cible; g = np.linspace(0, 2 * math.pi, k, endpoint=False); x = x0 + r * np.cos(g); a = a0 + r * np.sin(g); d = np.clip(x - xt, -rt * .97, rt * .97); return np.stack([x, ht + np.sqrt(rt ** 2 - d ** 2), a], 1)


def feuille(nom, point, normale, C, trous=(), ep=3.0, b=0.0, fin=JAUNE, aretes=(), dos=None, creux=None):
    """tôle pliée d'épaisseur ep dessinée à plat (mm) et portée sur sa forme par point(P) et normale(P) ; C : contour ; aretes : lignes de pli à respecter ; b : chanfrein du pourtour (0 : arête vive, l'arrondi vient de la texture).
    trous : (u, v, rayon, segments, profondeur du bord tombé, arrondi) ; le bord tombé vers l'intérieur est d'un seul tenant avec la tôle ; creux(P) : la tôle fait un caisson fermé, l'envers n'est construit que là où creux est vrai. Rend un objet aux normales exactes."""
    C = T.direct(np.asarray(C, float)) * m; lig = [np.asarray(l, float) * m for l in aretes]; C = T._accroche(C, lig, .06); Ci = T.decale(C, -b * m) if b else C; lig = [T._bouts(l, [Ci], (b * 1.6 + .5) * m) for l in lig]; cer = []
    for u, v, r, n, prof, a in trous: g = 2 * math.pi * np.arange(n) / n; cer.append((np.array([u, v]), np.stack([np.cos(g), np.sin(g)], 1), r, prof, a))
    P, tr, bo, _ = T.triangule(Ci, [(c + (r + a) * e) * m for c, e, r, pr, a in cer], (90.0, 90.0), lig); P = P / m; X, N = point(P), normale(P); k = len(P); V = [X, X - ep * N]; te = [t for t in tr if creux is None or creux(P[list(t)].mean(0))]; F = [tuple(t) for t in tr] + [tuple(t[::-1] + k) for t in te]; NN = [N[i] for t in tr for i in t] + [-N[i] for t in te for i in t[::-1]]
    UV = [tuple(P[i] * m) for t in tr for i in t] + [(-P[i][0] * m + 60, P[i][1] * m) for t in te for i in t[::-1]]; M = [fin] * len(tr) + [dos or fin] * len(te); nv = 2 * k; ou = 200.0

    def bande(I0, N0, I1, N1, larg, L, y, fi=fin):
        q = len(I0)
        for i in range(q): j = (i + 1) % q; F.append((I0[i], I1[i], I1[j], I0[j])); NN.extend([N0[i], N1[i], N1[j], N0[j]]); UV.extend([(ou + L[i], -y), (ou + L[i], -y - larg), (ou + L[i + 1], -y - larg), (ou + L[i + 1], -y)]); M.append(fi)
    # chant du pourtour : biseau, champ, biseau
    Cm = C / m; de = T._dehors(C); Xc, Nc = point(Cm), normale(Cm); D = point(Cm + de * .4) - Xc; D -= (D * Nc).sum(1, keepdims=True) * Nc; D /= np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-9); q = len(C); L = T.longueur(C); av = np.array(bo[0]); y = 0.0
    if b: i0 = np.arange(q) + nv; V.append(Xc - b * Nc); i1 = i0 + q; V.append(Xc - (ep - b) * Nc); nv += 2 * q; S = ((av, Nc, i0, D, b), (i0, D, i1, D, ep - 2 * b), (i1, D, av + k, -Nc, b))
    else: S = ((av, D, av + k, D, ep),)
    for A, NA, B, NB, l in S: bande(A, NA, B, NB, l * m, L, y * m); y += l
    for (c, e, r, prof, a), bi in zip(cer, bo[1:]):
        ou += 40.0; e = e[::-1]; bi = np.array(bi); q = len(e); O = point(np.repeat(c[None], q, 0)); Nf = normale(np.repeat(c[None], q, 0)); E = point(c + e) - O; E /= np.linalg.norm(E, axis=1, keepdims=True); P0 = c + e * r; X0 = point(P0); X1 = point(c + e * (r + ep * .82)); L = np.r_[0, np.cumsum(np.full(q, 2 * r * math.sin(math.pi / q)))] * m
        idx = [np.arange(q) + nv + z * q for z in range(2 if creux else 3)]; V += [X0 - a * .8 * Nf, X0 - prof * Nf] + ([] if creux else [X1 - prof * Nf]); nv += len(idx) * q; y = 0.0; S = [(bi, Nf, idx[0], -E, 1.4 * a), (idx[0], -E, idx[1], -E, prof - .8 * a)] + ([] if creux else [(idx[1], -Nf, idx[2], -Nf, ep), (idx[2], E, bi + k, E, prof - ep)])
        for A, NA, B, NB, l in S: bande(A, NA, B, NB, l * m, L, y * m); y += l
    V = np.concatenate(V); u, inv = np.unique(np.concatenate([np.asarray(f) for f in F]), return_inverse=True); i = np.cumsum([0] + [len(f) for f in F]); F = [tuple(int(z) for z in inv[i[j]:i[j + 1]]) for j in range(len(F))]; return T._objet(nom, V[u] * m, F, np.array(NN), np.array(UV, float), M)      # sommets inutiles retirés


# ------------------------------------------------------------------ visserie
def boulon(d=8.0, n=10, fin=VIS, rondelle=True, tete=None):
    """tête six pans et sa rondelle, base en z = 0, ouverte dessous"""
    e = .20 * d if rondelle else 0.0; h = tete or .64 * d; R = .94 * d; p = revolution([((e - .3) * m, R * m), ((e + h * .82) * m, R * m), ((e + h) * m, .84 * R * m), ((e + h) * m, 0)], 6, fin, seuil=15)
    return p + revolution([(-.3 * m, 1.08 * d * m), (e * m, 1.08 * d * m), (e * m, .7 * d * m)], n, fin, seuil=20) if rondelle else p


def ecrou(d=8.0, n=10, sort=2.5, fin=VIS, rondelle=True):
    """écrou six pans, rondelle, bout de tige"""
    p = boulon(d, n, fin, rondelle, .72 * d); h = (.2 * d if rondelle else 0) + .72 * d; return p + revolution([((h - .3) * m, .48 * d * m), ((h + sort) * m, .44 * d * m), ((h + sort) * m, 0)], 7, fin, seuil=30)


# ================================================================== cadre
def a_obl(h): return OBL[0] + OBL[1] * (h - H_L)


def cadre():
    """un seul tube cintré : nez gauche, longeron, pare-chocs arrière en U, longeron droit, nez droit"""
    g = [FIN_NEZ, (XL, H_N, a_obl(H_N)), (XL, H_L, a_obl(H_L)), (XL, H_L, -222), (XL, H_U, -292), (XL, H_U, G.LONGERON["a_ar"])]; R = [50.0, 31.0, 0, 0, G.LONGERON["r_ar"]]; d = [(-x, h, a) for x, h, a in g[::-1]]
    return tub(g + d, RT, R + R[::-1], 16, pas=20.3, coupes=(((FIN_NEZ[0], 0, 0), (1, 0, 0)), ((-FIN_NEZ[0], 0, 0), (1, 0, 0))))


def traverses():
    """trois traverses en plat de 40 x 6 relevé aux deux bouts, soudées contre les longerons ; elles portent la platine du moteur"""
    x, h = XL - RT + .5, G.PLATINE["h"][0]; C = rond([(-x, 152), (-x, h - 6), (x, h - 6), (x, 152), (x - 6, 152), (x - 6, h), (-x + 6, h), (-x + 6, 152)], [0, 9, 9, 0, 0, 3, 3, 0], 90.0); return somme([bl(C, a - 20, a + 20, 0) for a in (105.0, 220.0, 340.0)])


def equerres():
    """protège-roue : plat de 28 x 6 soudé au pied de l'arceau avant, qui s'écarte jusqu'au droit du pneu puis revient sur le longeron"""
    L = np.array(adouci([(XL + 6, 74.0), (293.0, -104.0), (XL + 8, -104.0)], [0, 12.0, 0], 40.0)); return deux(bl(T.bande(L, 6.0), H_L - 14, H_L + 14, .8, JAUNE, R_H))


def gousset():
    """patte pliée sous l'avant du pupitre, côté droit : âme triangulaire soudée à l'arceau avant, bord arrière et dessus pliés, tampon de caoutchouc sous le caisson (plan : a 4 à 62, h 345 à 443)"""
    p = bl([(4.6, 351), (10.5, 351), (70, 404), (70, 429.4), (4.6, 429.4)], 200.5, 203.5, .6, JAUNE, R_X) + bl(carre(184, 202.9, 356, 428.6, 3.0, 45.0), 4.0, 7.0, .6, JAUNE)
    p = p + bl(carre(134, 202.9, 4.3, 60, 4.0, 45.0), 427.0, 430.0, .6, JAUNE, R_H) + bl(carre(142, 196, 14, 50, 3.0, 45.0), 429.6, 435.4, .8, GOMME, R_H); return (p + ligne([(204.4, 407.0, 66.6), (204.4, 417.0, 66.6), (204.4, 427.0, 66.6)])).T(MIR)


def semelles():
    """platines soudées sur le cadre : appui des grenouillères du capot, assise des charnières"""
    a = G.VERROU_CAPOT["a"]; p = deux(bl(rond([(a - 21, 113), (a + 21, 113), (a + 21, 165), (a - 21, 165)], 5.0, 90.0), XL + 8, XL + RT, .8, JAUNE, R_X, bas=0)); return p + deux(bl(carre(97, 127, 72.5, 94.5, 3.0, 90.0), H_AV + 5, H_AV + 15.4, .8, JAUNE, R_H, bas=0))


def arceau(a, r, h, lie, n):
    """montants à x 203, pans à 45 degrés, traverse haute ; les pieds s'écartent pour tomber sur les longerons"""
    k = (r - 15) * math.tan(math.radians(22.3)); g = [(XL, lie, a), (X_M, 186, a), (X_M, h - 80.3 + k, a), (121.8 - 1.7 * (r - 15), h, a)]; d = [(-x, q, a) for x, q, a in g[::-1]]; return tub(g + d, r, [0, 45.0, 45.0, 45.0, 45.0, 0], n, pas=23.0)


def supports_bac():
    """deux tubes cintrés sous le grand bac : horizontaux, puis coudés vers le bas jusqu'à leur semelle boulonnée au plateau"""
    p = tub([(X_S, H_S, -629.5), (X_S, H_S, A_S), (X_S, 137.0, A_S)], RT, R_S, 16); q = tub([(X_S + 8, H_S, -531), (257, H_S, -531), (257, H_S, -405), (X_S + 8, H_S, -405)], 6.5, 24.0, 8, pas=45.0); return lisse(deux(p + q), 60)


def brides():
    """liaison boulonnée entre les deux moitiés du chariot : un plat soudé au tube du bac, un autre au montant de l'arceau (le constructeur donne le chariot séparable en deux modules)"""
    C = rond([(163, 408), (229.5, 408), (229.5, 442), (163, 442)], 5.0, 90.0); p = bl(C[::-1], A_S + RT - 1.5, -281.0, 0) + bl(C, -280.6, G.ARCEAU_AR["a"] - RT + 1.5, .6, bas=0); s = rond([(159, -326), (208, -326), (208, -291), (159, -291)], 5.0, 90.0); return deux(p + bl(s, 133.2, 139.0, .7, JAUNE, R_H, bas=0))


def boulons_brides():
    p = boulon(6.0, rondelle=False, tete=4.6); return seme(p, [((s * x, 425, A_S + RT - 1.5), (0, 0, -1)) for s in (1, -1) for x in (171.5, 221.5)] + [((s * x, 425, G.ARCEAU_AR["a"] - RT + 1.5), (0, 0, 1)) for s in (1, -1) for x in (171.5, 221.5)]) + seme(boulon(8.0, 8), [((s * 168.5, 139.0, -308.5), (0, 1, 0)) for s in (1, -1)])


def soudures():
    """cordons visibles : pieds de l'arceau avant, bouts du protège-roue, nez sur la chape, fourche sur chape, poignées sur les tubes du bac"""
    L = [selle((XL, G.ARCEAU_AV["a"]), 15.6, (XL, H_L, RT + .4), 14)]; g = np.linspace(0, 2 * math.pi, 14, endpoint=False); t = unit(V3(FIN_NEZ[0] - XL, 0, FIN_NEZ[2] - a_obl(H_N))); s = RT / abs(t[0]); L.append(np.stack([np.full(14, X_CH[1] + .6), H_N + np.minimum(RT * np.sin(g), 11.6), FIN_NEZ[2] - (X_CH[1] - FIN_NEZ[0]) * t[2] / abs(t[0]) + s * np.cos(g)], 1))      # ellipse du tube sur le flasque
    p = somme([cordon(q, 3.2) for q in L]); y = np.linspace(H_L - 12.5, H_L + 12.5, 5); e = unit(V3(293 - XL - 6, 0, -178)); n = V3(-e[2], 0, e[0]); o = V3(XL + 6, 0, 74) + e * 15; g = np.linspace(0, 2 * math.pi, 6, endpoint=False)
    for f in (1, -1): p = p + ligne([o + n * f * 3.6 + V3(0, h, 0) for h in y], 2.8)      # plat du protège-roue sur le tube
    for a in (-531.0, -405.0): h = H_S + 7.4 * np.sin(g); p = p + cordon(np.stack([X_S + np.sqrt(RT ** 2 - (h - H_S) ** 2), h, a + 7.4 * np.cos(g)], 1), 2.4)      # poignées
    return deux(sans(p + ligne([(X_CH[1] - .2, h, 530.6) for h in np.linspace(134, 190, 8)], 2.8), NOYEES, 171))


def sans(p, L, n):
    """la même pièce sans les faces de la liste L (n : nombre de faces attendu, garde-fou si le tracé change)"""
    if len(p.f) != n: raise SystemExit("soudures : %d faces au lieu de %d, refaire la liste NOYEES (outils/noyees.py)" % (len(p.f), n))
    g = [i for i in range(n) if i not in L]; q = Piece(); u = sorted({k for i in g for k in p.f[i]}); r = {k: j for j, k in enumerate(u)}; q.v = p.v[u]; q.f = [tuple(r[k] for k in p.f[i]) for i in g]; q.uv = [p.uv[i] for i in g]; q.m = [p.m[i] for i in g]; return q


NOYEES = frozenset((4, 7, 10, 13, 16, 25, 28, 31, 34, 37, 43, 46, 49, 51, 52, 53, 55, 58, 60, 61, 63, 64, 67, 70, 73, 76, 79, 82, 101, 102, 103, 104, 105, 106, 113, 116, 119, 122, 125, 128, 131, 134, 137, 140, 143, 146))      # dessous des cordons, noyés dans les tubes : aucun point de vue ne les atteint (outils/noyees.py)


def ligne(P, r=3.0, fin=JAUNE, n=3):
    """cordon droit ou ouvert, en écailles"""
    P = np.asarray(P, float); q = r * np.where(np.arange(len(P)) % 2, 1.0, .74); q[[0, -1]] *= .6; return balaye(P * m, q * m, n, fin)


# ------------------------------------------------------------------ plateau
def plateau():
    """tôle de 4 mm bordée par le tube du pare-chocs, bord avant tombé, deux nervures en oméga dessous"""
    x, y0, y1 = 203.5, G.LONGERON["a_ar"] + 9.5, G.PLATEAU["a"][1]; C = rond([(-x, y0), (x, y0), (x, y1), (-x, y1)], [49.0, 49.0, 0, 0], 18.0); p = bl(C, 129.0, 133.0, .6, GRIS, R_H) + pr([(y1 - 3.0, 129.6), (y1 - 3.0, 110), (y1, 110), (y1, 129.6)], -x + 6, x - 6, GRIS, R_X)
    o = [(-18, 129.3), (-18, 126.4), (-10, 126.4), (-6, 113), (6, 113), (10, 126.4), (18, 126.4), (18, 129.3)]; return p + somme([pr([(a + u, h) for u, h in o], -199, 199, GRIS, R_X) for a in (-520.0, -420.0)])


def visserie_plateau(): return seme(boulon(8.0, 9), [((s * 150, 133.0, a), (0, 1, 0)) for s in (1, -1) for a in (-585.0, -338.0)]) + seme(boulon(6.0, rondelle=False, tete=4.4), [((x, 136.1, -373.0), (0, 1, 0)) for x in (-120, 0, 120)])


def butees():
    """butée arrière et cornière avant de la batterie, en tôle zinguée"""
    p = bl(rond([(-203, 132.6), (203, 132.6), (203, 186), (-203, 186)], [0, 0, 36.0, 36.0], 22.5), -561.5, -557.5, .7, ZINC, bas=0).T(np.eye(4))
    for s in (1, -1): p = p + bl(carre(*sorted((s * 180.2, s * 183.0)), -558.0, -512.0, 0), 132.6, 170.0, 0, ZINC, R_H)
    U = [(-183, -418), (-183, -380.6), (183, -380.6), (183, -418), (180.2, -418), (180.2, -383.4), (-180.2, -383.4), (-180.2, -418)]; return p + bl(U, 132.6, 166.0, 0, ZINC, R_H) + bl(carre(-150, 150, -381.0, -362.0, 3.0, 90.0), 132.7, 136.1, 0, ZINC, R_H)


# ================================================================== batterie
B = G.BATTERIE; BX, (BA, BV), (BH, BT), BL = B["x"][1], B["a"], B["h"], B["h_couvercle"]


def batterie():
    """caisse de polyéthylène : nervures verticales douces à l'arrière, à l'avant et à gauche ; la face droite, qui porte l'étiquette, reste plane entre ses deux nervures ; dessus et dessous, cachés, non construits"""
    def cote(p0, p1, U, s=2.2, l=11.0, f=4.0):                                    # de p0 à p1, nervures aux abscisses U, en saillie vers la droite du parcours
        p0, p1 = np.array(p0, float), np.array(p1, float); e = unit(p1 - p0); n = np.array([e[1], -e[0]]); return [tuple(p0 + e * (u + q) + n * d) for u in U for q, d in ((-l / 2 - f, 0), (-l / 2, s), (l / 2, s), (l / 2 + f, 0))]
    r = 9.0; q = lambda cx, cy, a0: [(cx + r * math.cos(math.radians(a0 + i * 30)), cy + r * math.sin(math.radians(a0 + i * 30))) for i in range(4)]; X, A0, A1 = BX - 2.2, BA + 2.2, BV - 2.2; lx, la = 2 * (X - r), A1 - A0 - 2 * r
    C = q(-X + r, A0 + r, 180) + cote((-X + r, A0), (X - r, A0), [lx * k / 5 for k in (.5, 1.5, 2.5, 3.5, 4.5)]) + q(X - r, A0 + r, 270) + cote((X, A0 + r), (X, A1 - r), [la * k / 3 for k in (.5, 1.5, 2.5)]) + q(X - r, A1 - r, 0) + cote((X - r, A1), (-X + r, A1), [lx * k / 5 for k in (.5, 1.5, 2.5, 3.5, 4.5)]) + q(-X + r, A1 - r, 90) + cote((-X, A1 - r), (-X, A0 + r), [9.0, la - 9.0]); return pr(C, BH + .2, BL + 2, BLEU, R_H, bouts=False)


def couvercle():
    """couvercle débordant de 4 mm, rebord en bas, arêtes douces"""
    o = lambda d: rond([(-BX - d, BA - d), (BX + d, BA - d), (BX + d, BV + d), (-BX - d, BV + d)], 11.0 + d, 45.0); N = [(BL - 4, 4.6), (BL - 3, 6.4), (BL + 6, 6.4), (BL + 7.2, 4.0), (BT - 9, 3.2), (BT - 2.5, .8), (BT, -4.5)]; C = [np.array(o(d)) for h, d in N]; k = len(C[0]); V = [(x, h, a) for (h, d), c in zip(N, C) for x, a in c]; F, UV = [], []; L = np.r_[0, np.cumsum([math.dist(C[1][i], C[1][(i + 1) % k]) for i in range(k)])]; y = 0.0
    for z in range(len(N) - 1):
        l = math.hypot(N[z + 1][0] - N[z][0], N[z + 1][1] - N[z][1])
        for i in range(k): j = (i + 1) % k; F.append((z * k + i, z * k + k + i, z * k + k + j, z * k + j)); UV.append([(L[i] * m, y * m), (L[i] * m, (y + l) * m), (L[i + 1] * m, (y + l) * m), (L[i + 1] * m, y * m)])
        y += l
    t = (len(N) - 1) * k; F += [tuple(range(k)), tuple(range(t, t + k))[::-1]]; UV += [[(80 + V[i][0] * m, V[i][2] * m) for i in range(k)], [(120 + V[i][0] * m, V[i][2] * m) for i in range(t, t + k)][::-1]]; return lisse(Piece().ajoute(np.array(V) * m, F, UV, BLEU), 48)


def _face(s, a, h):
    """repère d'une grenouillère : u vers l'avant (côté droit) ou l'arrière (gauche), v vers le haut, z hors de la batterie"""
    return repere(V3(s * BX, h, a) * m, (s, 0, 0), (0, 0, -s))


def grenouilleres():
    """platine, deux oreilles, levier à bec, étrier de fil, crochet sur le couvercle, axe et rivets"""
    ex = np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])      # contour (v, z) extrudé le long de u
    lev = [(23, 5.0), (21.5, 10.5), (17, 12.2), (0, 11.4), (-6, 13.2), (-10.5, 17.4), (-12, 16.0), (-7.5, 11.0), (-1, 9.0), (16, 8.6)]; cro = [(47, 4.2), (66, 4.2), (66, 6.0), (56, 6.2), (54, 8.4), (53.6, 13.4), (52, 13.4), (50.5, 6.4)]
    pl = pr(rond([(-18, -13), (18, -13), (18, 27), (-18, 27)], 4.0, 90.0), .2, 2.0, INOX); cr = pr(cro, -10, 10, INOX, ex); L = pr(lev, -13.6, 13.6, POLI, ex); rivet = revolution([(1.7 * m, 3.2 * m), (3.2 * m, 2.2 * m), (3.4 * m, 0)], 6, INOX, seuil=70); axe = revolution([(-17.2 * m, 0), (-17.2 * m, 2.1 * m), (17.2 * m, 2.1 * m), (17.2 * m, 0)], 6, INOX).T(repere((0, 18 * m, 8.0 * m), (1, 0, 0)))
    or_ = somme([pr([(11, 1.6), (25, 1.6), (21.5, 9.5), (15.5, 9.5)], u - .9, u + .9, INOX, ex) for u in (-15.6, 15.6)]); fil = balaye(chemin([(-11.5, 18.5, 9.2), (-11.5, 54.8, 11.6), (11.5, 54.8, 11.6), (11.5, 18.5, 9.2)], 4.0, 90.0) * m, 1.7 * m, 5, POLI); un = pl + cr + L + or_ + fil + axe + somme([rivet.T(repere((u * m, -8 * m, 0), (0, 0, 1))) for u in (-13, 13)])
    return lisse(somme([un.T(_face(-1, a, 336)) for a in A_GREN] + [un.T(_face(1, a, 336)) for a in A_GREN]), 74)


def sangle():
    """sangle jaune de 16 mm tendue par-dessus le couvercle, ancrée au plateau des deux côtés ; brin libre sous la boucle"""
    g = [(-193.5, 139.0), (-187.2, 405.4), (-184.1, 414.0), (-169.5, 415.35), (178.5, BT + .3), (184.4, 409.0), (187.0, 374.0), (193.5, 139.0)]; return bl([tuple(q) for q in T.bande(np.array(g), 1.7)], *A_SAN, 0, "jaune_vif") + bl([(-190.4, 384), (-188.8, 384), (-190.6, 330), (-192.2, 330)], A_SAN[0] + 1, A_SAN[1] - 1, 0, "jaune_vif")


def ferrures_sangle():
    """boucle à barrette, cornière qui protège l'arête du couvercle (barre claire de la photo), deux ancrages boulonnés au plateau"""
    M = repere(V3(-187.2, 396, -474) * m, unit((-1, .10, 0)), (0, 0, 1)); p = bl(carre(-13, 13, -12, 12, 3.0, 90.0), .4, 3.6, 0, INOX, trous=[carre(-9, 9, 1.7, 8.7), carre(-9, 9, -8.7, -1.7)]).T(M)
    p = p + bl([(-186.3, 405), (-184.9, 404.6), (-182.0, 411.4), (-170, 412.9), (-170, 414.3), (-183.4, 413.0)], -514.0, -438.0, 0, INOX)
    for s in (1, -1): p = p + bl([(s * 199, 133.2), (s * 199, 135.6), (s * 195, 136.0), (s * 194.4, 147), (s * 192, 147), (s * 192.4, 135.6), (s * 186, 135.6), (s * 186, 133.2)], A_SAN[0] - 3, A_SAN[1] + 3, 0, INOX)
    return p


def presse_etoupes():
    """deux presse-étoupes en haut de la face avant : les câbles du démarreur (module moteur) en sortent"""
    P = [(-1.0, 11.0), (7.0, 11.0), (13.5, 8.2), (13.5, 5.6), (3.0, 5.6)]; return lisse(somme([rv(P, 9, PLAST, (x, 392, BV + 3.4), (0, 0, 1), seuil=40) for x in (-60, 60)]) + rv([(-.4, 8.5), (2.6, 8.5), (4.2, 6.8), (4.2, 0)], 10, PLAST, (-BX + 2.0, 330, -460), (-1, 0, 0)), 42)


# ================================================================== essieu et roues
WA, WH, WX = G.ROUE_AR["a"], G.H_AR, G.ROUE_AR["x"]
Z_MOY = (-29.0, 17.5)                                                             # faces du moyeu, de part et d'autre du plan de la roue (vers le châssis, vers l'extérieur)


def essieu():
    """tube traversant soudé aux longerons, une fusée de 20 mm par côté, rondelles"""
    p = rv([(-226.0, 15.6), (226.0, 15.6)], 14, JAUNE, (0, WH, WA), (1, 0, 0)); x0 = WX + Z_MOY[0]; x1 = WX + Z_MOY[1]
    for s in (1, -1): p = p + rv([(x0 - 12.0, 14.4), (x0 - 9.0, 18), (x0 - 1.0, 18), (x0 - 1.0, 10.0), (298 - 1.6, 10.0), (298, 8.4), (298, 0)], 14, "acier_usine", (0, WH, WA), (s, 0, 0), seuil=30) + rv([(x1 + .3, 17.0), (x1 + 3.4, 17.0), (x1 + 3.4, 9.0)], 18, CADM, (0, WH, WA), (s, 0, 0), seuil=20)
    return p


def goupilles():
    """goupille à anneau (épingle bêta) au bout de chaque fusée : jambe droite dans la fusée, boucle au-dessus, seconde jambe qui serre la fusée par-dessous"""
    P = [(0, 17), (-1.8, 32), (5.5, 44), (18.0, 45.8), (27.5, 35.5), (23.5, 21.5), (14.6, 11.0), (13.2, -3.0), (21.5, -17.5)]; x = WX + Z_MOY[1] + 3.4 + 4.6; L = lissage([(0, q[1], q[0]) for q in P], 3)
    return lisse(somme([balaye(np.array([(s * x, WH - 18.0, WA)] + [(s * (x + 2.8 * float(np.clip((i - 15) / 6, 0, 1))), WH + h, WA + u) for i, (_, h, u) in enumerate(L)]) * m, 1.75 * m, 5, CADM) for s in (1, -1)]), 80)


def lissage(P, k):
    """courbe lisse par les points P : k segments par intervalle"""
    P = np.asarray(P, float); E = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(1, len(E) - 2):
        a, b, c, d = E[i - 1:i + 3]
        for t in (np.arange(k) / k): out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [P[-1]])


def _roue(s): return repere(G.pt(s * WX, WH, WA), (s, 0, 0), (0, 0, 1))          # z vers l'extérieur
def _axe(P, n, fin, M, **k): return revolution([(a * m, r * m) for a, r in P], n, fin, **k).T(M)


def pneu_ar(s):
    """bandage à épaules rondes : deux gorges circonférentielles, filet en relief sur le flanc (photo : r 110)"""
    R = WH; P = [(-24.0, 93.5), (-31.0, 116.0), (-22.0, 144.5), (-10.6, R), (-8.6, R - 3.4), (-6.6, R), (6.6, R), (8.6, R - 3.4), (10.6, R), (21.0, 145.0), (28.4, 136.0), (31.0, 123.0), (30.6, 108.8), (28.2, 107.4), (26.2, 95.0)]; return lisse(_axe(P, 64, PNEU, _roue(s), seuil=50), 57)


def jante_ar(s):
    """roue moulée : bourrelet, cuvette profonde, voile à huit bras en relief sur ses deux faces, moyeu ; les faces cachées sous le pneu et dans le moyeu n'existent pas"""
    from geo import rot
    M = _roue(s); p = _axe([(23.0, 97.0), (27.6, 94.4), (26.8, 90.2), (8.0, 81.0), (3.0, 75.0), (3.0, 24.0)], 48, JANTE, M, seuil=40) + _axe([(-4.0, 24.0), (-4.0, 74.0), (-23.5, 95.0)], 40, JANTE, M, seuil=40)
    p = p + _axe([(2.0, 26.5), (14.8, 24.0), (Z_MOY[1], 21.0), (Z_MOY[1], 9.5)], 16, JANTE, M, seuil=30, fins=[JANTE, JANTE, "acier_poli"]) + _axe([(Z_MOY[0], 9.5), (Z_MOY[0], 20.0), (-3.0, 25.0)], 16, JANTE, M, seuil=30)

    def bras(Y, w0=3.4, w1=2.2):                                                  # Y : (r, z) de l'arête ; dessus en pente, dépouille des flancs, dessous ouvert
        V = [(r, g * w, z) for g in (1, -1) for r, zt in Y for z, w in ((2.0, w0), (zt, w1))]; k = 2 * len(Y); q = lambda r, z, o=0: (r * m + o, z * m); F, U = [], []
        for i in range(0, k - 2, 2):
            (r0, z0), (r1, z1) = Y[i // 2:i // 2 + 2]; F += [(i + 1, i + 3, i + 2, i), (k + i, k + i + 2, k + i + 3, k + i + 1), (k + i + 1, k + i + 3, i + 3, i + 1)]; U += [[q(r0, z0), q(r1, z1), q(r1, 2), q(r0, 2)], [q(r0, 2, 10), q(r1, 2, 10), q(r1, z1, 10), q(r0, z0, 10)], [q(r0, -2, 20), q(r1, -2, 20), q(r1, 2, 20), q(r0, 2, 20)]]
        return Piece().ajoute(np.array(V) * m, F, U, JANTE)
    b, d = bras([(20.0, 14.5), (68.0, 10.0), (90.5, 23.5)]), bras([(20.0, 13.0), (78.0, 8.0)]).T(np.diag([1.0, 1, -1, 1])); return p + somme([z.T(M @ rot("Z", 22.5 + 45 * i)) for i in range(8) for z in (b, d)])


def moyeu_ar(s):
    """graisseur du moyeu, valve et son capuchon"""
    M = _roue(s); g = revolution([(0, 3.4 * m), (3.0 * m, 3.4 * m), (3.0 * m, 1.9 * m), (6.6 * m, 2.4 * m), (8.8 * m, 0)], 6, "bronze", seuil=20).T(M @ repere((23.0 * m, 0, 7.5 * m), unit((.8, 0, .6))))
    v = revolution([(0, 4.4 * m), (16 * m, 3.0 * m), (16 * m, 3.9 * m), (24.5 * m, 3.4 * m), (25 * m, 0)], 7, GOMME, fins=[GOMME, PLAST, PLAST, PLAST], seuil=30).T(M @ repere((0, -79 * m, 9.0 * m), unit((0, .42, 1.0)))); return lisse(g + v, 55)


AV_A, AV_H = G.ROUE_AV["a"], G.H_AV


def _roue_av(): return repere(G.pt(0, AV_H, AV_A), (1, 0, 0), (0, 0, 1))


def pneu_av():
    R = AV_H; P = [(24.0, 62.0), (31.0, 74.0), (33.0, 84.0), (29.5, 92.0), (20.0, 96.8), (10.0, R), (8.2, R - 2.8), (6.4, R)]; return lisse(_axe([(-z, r) for z, r in P] + P[::-1], 52, PNEU, _roue_av(), seuil=50), 45)


def jante_av():
    """voile creux et moyeu ; les faces cachées n'existent pas"""
    M = _roue_av(); P = [(24.0, 65.0), (28.4, 63.0), (27.4, 59.5), (11.0, 50.0), (9.0, 19.0)]; q = [(8.0, 23.0), (31.0, 18.5), (33.2, 17.0), (33.2, 8.0)]; p = _axe(P, 36, JANTE, M, seuil=40) + _axe(q, 16, JANTE, M, seuil=30); return p + p.T(np.diag([-1.0, 1, 1, 1]))


def valve_av(): return lisse(revolution([(0, 4.0 * m), (14 * m, 3.0 * m), (14 * m, 3.8 * m), (22 * m, 3.4 * m), (22 * m, 0)], 7, GOMME, fins=[GOMME, PLAST, PLAST, PLAST], seuil=30).T(_roue_av() @ repere((0, 50 * m, 11 * m), unit((0, -.35, 1.0)))), 55)


# ================================================================== chape, fourche
def chape():
    """boîte de tôle de 5 mm au bout des tubes : deux flasques, dessus, raidisseur arrière (la roue passe dessous) ; et la tôle soudée entre les joues de la fourche, qui ferme son dos"""
    C = rond([(448, 268), (448, 142), (469, 113), (515, 113), (530, 128), (530, 232), (534.5, 240), (534.5, 268)], [0, 8, 8, 10, 10, 0, 0, 0], 50.0); p = deux(bl(C, *X_CH, .8, JAUNE, R_X, bas=0)); p = p + bl(carre(449.5, 533.5, 263.2, 267.6, 0), -X_CH[0] - .4, X_CH[0] + .4, 0, JAUNE, R_X) + bl(carre(-X_CH[0] - .4, X_CH[0] + .4, 173, 263.6, 0), 452, 457, 0, JAUNE)
    return p + pr([(545.0, 236.0), (549.0, 236.0), (549.0, 268.0), (571.5, 304.0), (568.0, 306.4), (545.0, 269.2)], -49.0, 49.0, JAUNE, R_X)


F_W, F_R, F_A = 57.8, 6.0, 595.5; F_U0, F_U1 = F_W - F_R, F_W - F_R + F_R * math.pi / 2; F_H = (202.0, 295.0)      # fourche : demi-largeur extérieure, rayon du pli, face avant ; bords du pli dans le développé ; bas et haut de l'âme


def _fourche(P):
    u, h = P[:, 0], P[:, 1]; s = np.where(u < 0, -1.0, 1.0); u = np.abs(u); pli = (h > F_H[0] - 1.0) & (h < F_H[1] + .8); t = np.clip((u - F_U0) / F_R, 0, math.pi / 2); w = pli & (u < F_U1)
    x = np.where(w, np.minimum(u, F_U0) + F_R * np.sin(t), F_W); a = np.where(w, F_A - F_R + F_R * np.cos(t), F_A - F_R - (u - F_U1)); n = np.stack([np.where(w, np.sin(t), 1.0) * s, 0 * u, np.where(w, np.cos(t), 0.0)], 1); return np.stack([x * s, h, a], 1), n


def fourche():
    """une seule tôle de 5 mm pliée : deux joues, âme avant percée ; l'arrière des joues reste hors du cercle balayé par le nez du capot quand il s'ouvre (rayon 556 mm autour de sa charnière), avec un jour devant la chape comme sur la photo"""
    U = lambda a: F_U1 + F_A - F_R - a; lug = [(AV_A + 20 * math.cos(math.radians(g)), AV_H + 20 * math.sin(math.radians(g))) for g in np.arange(-30, -135, -25.0)]; bo = [(BOULON[0] + 16 * math.cos(math.radians(g)), BOULON[1] + 16 * math.sin(math.radians(g))) for g in np.arange(-132, -276, -36.0)]
    ar = [(500, 172), (527, 193), (540, 208), (543, 220), (543, 268), (546.5, 278), (555.5, 291), (564.5, 305), (571, 316)]; o = [(590 + 13 * math.cos(math.radians(g)), 306 + 13 * math.sin(math.radians(g))) for g in np.arange(104, -30, -26.0)]
    c = [(589.5, 202.0), (589.5, 168.0), (587.0, 157.5)] + lug + bo + ar + o + [(601.0, 297.6), (588.6, 296.4)]; D = [(U(a), h) for a, h in c] + [(F_U1 - .2, F_H[1])]; G_ = [(-u, h) for u, h in D[::-1]]; plis = [[(s * u, F_H[0]), (s * u, F_H[1])] for s in (1, -1) for u in (F_U0, (F_U0 + F_U1) / 2)]
    return feuille("x", lambda P: _fourche(P)[0], lambda P: _fourche(P)[1], D + G_, [(0, 256.5, 34.0, 28, 10.0, 1.6)], 5.0, 0.0, JAUNE, plis)


def visserie_fourche():
    """axe de roue de 16 mm, entretoises, grandes rondelles, écrous, goupille fendue ; deux boulons de chape courts, écrous à l'intérieur : la roue tourne entre eux"""
    o = (0, AV_H, AV_A); p = Piece()
    for s in (1, -1):
        M = repere(V3(0, AV_H, AV_A) * m, (s, 0, 0), (0, .3, 1)); p = p + rv([(33.4, 12.0), (52.8, 12.0)], 12, ZINC, o, (s, 0, 0)) + rv([(57.6, 20.4), (60.8, 20.4), (60.8, 9.0)], 20, VIS, o, (s, 0, 0), seuil=30) + revolution([(60.6 * m, 13.8 * m), (68.6 * m, 13.8 * m), (70.2 * m, 11.8 * m), (70.2 * m, 7.0 * m)], 6, VIS, seuil=15).T(M) + rv([(69.8, 7.4), (73.4, 7.0), (73.4, 0)], 10, VIS, o, (s, 0, 0), seuil=30)
        p = p + boulon(12.0, 12).T(repere(V3(s * (X_CH[1] - .1), BOULON[1], BOULON[0]) * m, (s, 0, 0), (0, .2, 1))) + boulon(12.0, rondelle=False, tete=9.0).T(repere(V3(s * 52.9, BOULON[1], BOULON[0]) * m, (-s, 0, 0), (0, .5, 1)))
    e, t = np.array([-.38, .925]), np.array([.925, .38]); L = [(31, -3.6, 0), (14, -1.5, 0), (-9, -1.3, 0), (-12, -3.0, 0), (-16, -2.4, 0), (-17.4, 0, 0), (-16, 2.4, 0), (-12, 3.0, 0), (-9, 1.3, 0), (14, 1.5, 0), (27, 5.6, 1.6)]      # goupille fendue : œil, puis deux jambes écartées, vers l'avant et vers le bas (photo)
    return p + balaye(np.array([(-72.0 - x, *(np.array([AV_H, AV_A]) + e * u + t * v)) for u, v, x in L]) * m, 1.15 * m, 4, CADM)


# ================================================================== timon
T_B = math.atan(.4685); T_C = math.cos(T_B); T_R, T_R2, T_L, T_EP = 5.0, 4.0, 11.0, 3.0                          # pente de la face avant ; rayons des plis avant et arrière, retour arrière, épaisseur
T_BAS, T_HAUT = 322.0, 817.0                                                                                  # bas de la face avant, bout du timon
def t_av(h): return 587.0 - .4685 * (h - 340.0)                                                                 # face avant et bord arrière relevés sur le plan (vue de droite)
def t_ar(h): return 529.5 - .3848 * (h - 340.0)
def t_w(h): return 52.4 - .0635 * np.maximum(np.asarray(h, float) - T_BAS, 0)                                     # demi-largeur (plan, vue de l'avant)
def t_v(h): return (np.asarray(h, float) - 318.0) / T_C                                                         # abscisse du développé : longueur vraie le long de la face avant
def t_u(h): u0 = t_w(h) - T_R; u1 = u0 + T_R * math.pi / 2; u2 = u1 + t_av(h) - T_R - t_ar(h) - T_R2; u3 = u2 + T_R2 * math.pi / 2; return u0, u1, u2, u3, u3 + T_L


_NF, _NC, _NR = unit((0, .4685, 1.0)), unit((1.0, .0635, 0)), unit((0, -.3848, -1.0))


def _timon(P):
    """développé (u, v) -> point et normale : face avant, pli, flanc, pli, retour arrière ; sous T_BAS le flanc se prolonge à plat autour du pivot"""
    u, h = P[:, 0], 318.0 + P[:, 1] * T_C; s = np.where(u < 0, -1.0, 1.0); u = np.abs(u); u0, u1, u2, u3, _ = t_u(h); w, av, ar = t_w(h), t_av(h), t_ar(h); bas = h < T_BAS - .05; t = np.clip((u - u0) / T_R, 0, math.pi / 2); q = np.clip((u - u2) / T_R2, 0, math.pi / 2)
    x = np.where(u < u1, np.minimum(u, u0) + T_R * np.sin(t), w); a = np.where(u < u1, av - T_R + T_R * np.cos(t), av - T_R - (u - u1)); ap = u > u2; x = np.where(ap, w - T_R2 + T_R2 * np.cos(q) - np.maximum(u - u3, 0), x); a = np.where(ap, ar + T_R2 - T_R2 * np.sin(q), a)
    f = bas & (u < u1); x = np.where(f, w, x); a = np.where(f, av - T_R - (u - u1), a); N = np.where((u < u1)[:, None], np.cos(t)[:, None] * _NF + np.sin(t)[:, None] * _NC, _NC); N = np.where(ap[:, None], np.cos(q)[:, None] * _NC + np.sin(q)[:, None] * _NR, N); N = np.where(f[:, None], _NC, N); N = N / np.linalg.norm(N, axis=1, keepdims=True); N[:, 0] *= s
    return np.stack([x * s, h, a], 1), N


TROUS_T = ((365.0, 35.0, 28), (437.6, 31.0, 26), (500.0, 26.5, 22), (559.5, 21.5, 18), (609.0, 15.0, 16))


def timon():
    """caisson de tôle pliée de 3 mm : face avant à cinq trous, flancs, retours arrière ; les flancs descendent autour du pivot en jupe, et cette jupe reste hors du cercle balayé par le nez du capot quand le timon est baissé ; l'envers n'existe que sur les flancs, seuls visibles par les trous et sous le caisson"""
    aP, hP = 590.0, 306.0; U = lambda a, h: t_u(h)[1] + t_av(h) - T_R - a; o = [(aP + 10 * math.cos(math.radians(g)), hP + 10 * math.sin(math.radians(g))) for g in (62, 34, 6, -22, -57, -92)] + [(586.6, 291.0), (575.0, 293.2), (560.0, 300.0), (546.5, 309.0)]
    D = [(t_u(T_BAS)[1], t_v(T_BAS))] + [(U(a, h), t_v(h)) for a, h in o] + [(t_u(318.6)[2], t_v(318.6)), (t_u(324)[3], t_v(324)), (t_u(331)[4], t_v(331)), (t_u(T_HAUT)[4], t_v(T_HAUT))]; D = [(float(u), float(v)) for u, v in D]; E = D + [(-u, v) for u, v in D[::-1]]
    l = lambda k, h0, z=0.0: [[(s * float(t_u(h)[k] + z), float(t_v(h))) for h in (h0, T_HAUT)] for s in (1, -1)]; plis = l(0, T_BAS) + l(0, T_BAS, T_R * math.pi / 4) + l(1, T_BAS) + l(2, 318.6) + l(2, 321.4, T_R2 * math.pi / 4) + l(3, 324) + [[(s * float(t_u(T_BAS)[1]), float(t_v(T_BAS))), (s * float(t_u(T_BAS)[2]), float(t_v(T_BAS)))] for s in (1, -1)]
    def flanc(c): h = 318.0 + c[1] * T_C; u = t_u(h); return h < T_BAS or u[1] - .1 < abs(c[0]) < u[2] + .1
    return feuille("x", lambda P: _timon(P)[0], lambda P: _timon(P)[1], E, [(0, float(t_v(h)), r, n, 9.0, 2.4) for h, r, n in TROUS_T], T_EP, 0.0, JAUNE, plis, "gb_jaune_int", flanc)


def fond_timon():
    """tôle qui ferme le dos du caisson, entre les retours, et cloison du bas (faces intérieures sombres, comme le fond des trous sur la photo) ; bouchon du haut"""
    h0, h1 = 323.0, 812.0; w = lambda h: float(t_w(h)) - 2.6; o = V3(0, h0, t_ar(h0)); v = unit(V3(0, h1 - h0, t_ar(h1) - t_ar(h0))); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = (-1, 0, 0), v, np.cross((-1.0, 0, 0), v), o * m; L = (h1 - h0) / v[1]
    p = pr([(-w(h0), 0), (w(h0), 0), (w(h1), L), (-w(h1), L)], -5.6, -3.1, "gb_sombre", M); p.m[-1] = JAUNE; q = pr(carre(-49.7, 49.7, 540.5, 591.6), 322.3, 324.6, "gb_sombre", R_H); q.m[-2] = JAUNE; a0, a1, x = t_ar(T_HAUT) + .6, t_av(T_HAUT) - .6, float(t_w(T_HAUT)) - .6
    return p + q + bl(carre(-x, x, a0, a1, 3.5, 90.0), T_HAUT - 4.0, T_HAUT + .9, .8, JAUNE, R_H, bas=0)


def poignee():
    """poignée en D : plat gainé de caoutchouc noir, le bras du haut au ras du bout du timon"""
    a = lambda h: float(t_av(h)); Q = chemin([(a(811.6) - 1.5, 811.6, 0), (405.5, 813.6, 0), (448.5, 715.0, 0), (a(702.0) - 1.5, 702.0, 0)], [8.0, 8.0], 24.0)[:, :2]; K = T.CartePlane((0, 0, 0), (0, 0, 1.0), (0, 1.0, 0)); e, w, c = 5.0, 13.0, 3.0
    return lisse(T.moulure(K, Q * m, [(x * m, y * m) for x, y in ((e, -w + c), (e, w - c), (e - c, w), (-e + c, w), (-e, w - c), (-e, -w + c), (-e + c, -w), (e - c, -w))], GOMME, ferme=False), 50)


def vis_poignee(): return seme(boulon(6.0, rondelle=False, tete=4.0), [((0, h, float(t_ar(h)) + 3.0), tuple(_NR), (1, 0, 0)) for h in (802.0, 703.0)])


def pivot():
    """broche de 10 mm : tête et rondelle à gauche, rondelle et anneau brisé à droite"""
    A = G.AXE_TIMON[0] * 25.4; o = (0, A[1], A[2]); p = rv([(-71, 0), (-71, 4.0), (-70, 5.0), (59, 5.0), (59, 8.6), (65, 8.6), (66, 7.6), (66, 0)], 12, CADM, o, (1, 0, 0), seuil=30)
    for s in (1, -1): p = p + rv([(57.7, 10.5), (59.1, 10.5), (59.1, 4.5)], 12, VIS, o, (s, 0, 0), seuil=30)
    g = np.linspace(math.radians(100), math.radians(440), 12); R = 11.0; return lisse(p + balaye(np.array([(-65.0, A[1] - 9.0 + R * math.sin(t), A[2] + R * math.cos(t)) for t in g]) * m, 1.3 * m, 5, CADM), 80)


# ================================================================== petits détails
def bouchons():
    """bouchons de plastique dans les bouts ouverts des tubes du bac"""
    return deux(rv([(-1.0, 13.6), (2.2, 13.6), (3.6, 11.6), (3.6, 0)], 12, PLAST, (X_S, H_S, -629.6), (0, 0, -1), seuil=50))


def masse():
    """borne de masse sur le longeron droit et tresse de cuivre jusqu'à la platine du moteur"""
    a, x = 150.0, -(XL - RT); p = rv([(-3.0, 6.0), (4.5, 6.0), (4.5, 0)], 8, "bronze", (x + .5, H_L, a), (1, 0, 0)) + ecrou(5.0, 8, 1.5, "bronze", False).T(repere(V3(x + 6.0, H_L, a) * m, (1, 0, 0)))
    P = [(x + 5.6, H_L - 3, a), (x + 6.6, H_L - 13, a + 5), (x + 14, H_L - 12.0, a + 14), (x + 27, H_L - 14.8, a + 23), (x + 40, H_L - 15.4, a + 26)]; return p + balaye(np.array(P) * m, 1.0 * m, 6, "tresse_metal", aplat=(1.2, 4.0, (0, 1.0, 0))) + boulon(6.0, rondelle=False).T(repere(V3(x + 38, G.PLATINE["h"][1] + 2.4, a + 25.6) * m, (0, 1, 0)))


def anneaux():
    """deux anneaux d'arrimage soudés sous le pare-chocs arrière"""
    p = Piece(); C = rond([(-9, 0), (9, 0), (9, 15), (-9, 15)], [8, 8, 0, 0], 90.0)
    for x in (150.0, -150.0): o = V3(x, H_U - RT - 11.5, G.LONGERON["a_ar"]); p = p + bl(C, -3, 3, 0, JAUNE).T(repere(o * m, (1, 0, 0), (0, 0, -1))) + revolution([(3.0 * math.sin(2 * math.pi * i / 5) * m, (17 + 3.0 * math.cos(2 * math.pi * i / 5)) * m) for i in range(5)], 12, ZINC, ferme=True, seuil=80).T(repere((o + V3(0, -9.0, 0)) * m, unit((0, .18, 1.0)), (1, 0, 0)))
    return lisse(p, 80)


def pr(C, z0, z1, fin=JAUNE, M=R_A, bouts=True):
    """prisme droit à arêtes vives (petites tôles, plats) : bouts d'un seul polygone ; l'arrondi des arêtes vient de la texture"""
    C = [tuple(float(v) for v in q) for q in C]; C = C if T.aire(C) > 0 else C[::-1]; k = len(C); L = np.r_[0, np.cumsum([math.dist(C[i], C[(i + 1) % k]) for i in range(k)])] * m; h = (z1 - z0) * m; V = [(x * m, y * m, z * m) for z in (z0, z1) for x, y in C]; F, U, d, o, y0 = [], [], 0.0, 20.0, 0.0
    for i in range(k):
        j = (i + 1) % k
        if L[i + 1] - y0 > 9.0 and i: y0 = L[i]; o += h + 1.0      # îlots de 9 pouces au plus
        F.append((i, j, k + j, k + i)); U.append([(o, L[i] - y0), (o, L[i + 1] - y0), (o + h, L[i + 1] - y0), (o + h, L[i] - y0)])
    if bouts: F += [tuple(range(k))[::-1], tuple(range(k, 2 * k))]; U += [[(200 - C[i][0] * m, C[i][1] * m) for i in range(k)][::-1], [(300 + C[i][0] * m, C[i][1] * m) for i in range(k)]]
    return Piece().ajoute(V, F, U, fin).T(M)


A_GREN = (-531.0, -418.0)


A_SAN = (-482.0, -466.0)


# ================================================================== assemblage
def pieces():
    L = []

    def a(nom, p, libelle, ref, ecl=(0, 0, 0), os_="CHARIOT", **k):
        if k.get("ouvert") and not hasattr(p, "data"): p.sens = True                # coques ouvertes : le sens des faces est celui de la construction
        L.append(dict(p=p, nom=nom, os_=os_, libelle=libelle, ref=ref, eclate=ecl, atlas="N", **k))
    O = dict(ouvert=1)
    a("CHA_CADRE", cadre(), "Cadre en tube d'acier de 28 mm : pare-chocs arrière, longerons, remontée avant", "[P] plan, [V] photo ; tracé caché par les roues [E]", (0, -4, 0))
    a("CHA_TRAVERSES", traverses(), "Trois traverses en plat, sous la platine du moteur", "[M] G.PLATINE ; section et places [E]", (0, -7, 0)); a("CHA_EQUERRES", equerres(), "Protège-roue en plat soudé, devant chaque roue arrière", "[P] plan, [V] photo", (0, -5, 0)); a("CHA_GOUSSET", gousset(), "Patte sous l'avant du pupitre, soudée à l'arceau : tampon qui l'empêche de basculer quand on appuie sur les boutons", "[V] photo, [P] plan, [M] modèle fourni ; pliage et rôle [E]", (0, -3, 0)); a("CHA_SEMELLES", semelles(), "Platines soudées : grenouillères et charnières du capot", "[E]", (0, -3, 0))
    a("CHA_ARCEAU_AV", arceau(G.ARCEAU_AV["a"], G.ARCEAU_AV["d"] / 2, H_AV, H_L, 16), "Arceau avant, au contour du capot", "[P] plan, [V] photo", (0, 6, 4)); a("CHA_ARCEAU_AR", arceau(G.ARCEAU_AR["a"], G.ARCEAU_AR["d"] / 2, H_AR, H_L - 8, 14), "Arceau arrière : il porte le pupitre et le bac gauche", "[P] plan (dessus à 591) ; pans [E]", (0, 6, -2))
    a("CHA_SUPPORTS_BAC", supports_bac(), "Tubes cintrés qui portent le grand bac, avec leurs poignées de levage", "[P] plan, [V] photo", (0, 5, -7)); a("CHA_BRIDES", brides(), "Brides boulonnées entre les deux moitiés du chariot", "[P] plan ; détail [E]", (0, 3, -5)); a("CHA_BRIDES_BOULONS", boulons_brides(), "Boulons des brides et des semelles", "[P] plan ; [E]", (0, 3, -8), niv=1, **O)
    a("CHA_SOUDURES", lisse(soudures(), 125), "Cordons de soudure en écailles", "[V] nœuds visibles ; [E]", (0, -4, 0), **O); a("CHA_PLATEAU", plateau(), "Plateau arrière en tôle grise et ses deux nervures", "[P] G.PLATEAU, [M] ; nervures [E]", (0, -6, -6)); a("CHA_PLATEAU_VISSERIE", visserie_plateau(), "Boulons du plateau et de la cornière de batterie", "[M] places déplacées hors de la batterie [E]", (0, 1, -6), niv=1, **O)
    a("CHA_BUTEE_BATTERIE", butees(), "Butée et cornières qui calent la batterie", "[P] plan, [V] liseré clair de la photo", (0, -2, -7)); a("CHA_BATTERIE", batterie(), "Caisse de la batterie de démarrage, polyéthylène bleu", "[P] plan, [V] photo ; nervures [E]", (0, 4, -14), **O); a("CHA_BATTERIE_COUVERCLE", couvercle(), "Couvercle de la batterie", "[P] plan, [V] photo", (0, 9, -14))
    a("CHA_BATTERIE_GRENOUILLERES", grenouilleres(), "Grenouillères inox du couvercle", "[V] photo, [M] modèle fourni ; mécanisme [E]", (0, 7, -18), **O); a("CHA_BATTERIE_SANGLE", sangle(), "Sangle jaune qui tient la batterie", "[V] photo, [M] modèle fourni", (0, 12, -14)); a("CHA_BATTERIE_FERRURES", ferrures_sangle(), "Boucle, protège-arête et ancrages de la sangle", "[V] barre claire de la photo ; [E]", (0, 13, -16)); a("CHA_BATTERIE_PRESSE_ETOUPES", presse_etoupes(), "Presse-étoupes des câbles de démarrage", "[E]", (0, 6, -10), **O)
    a("CHA_ESSIEU", essieu(), "Essieu arrière : tube et deux fusées de 20 mm", "[P] plan, [V] photo ; détail [E]", (0, -9, 0), **O); a("CHA_GOUPILLES", goupilles(), "Goupilles à anneau des fusées", "[V] photo", (0, -9, 3))
    for n, s in (("G", 1), ("D", -1)):
        c = "gauche" if s > 0 else "droite"; w = dict(os_="ROUE_AR_" + n, ouvert=1); a("ROUE_AR_%s_PNEU" % n, pneu_ar(s), "Pneu arrière %s, 300 mm" % c.replace("droite", "droit"), "[P] plan, [V] photo", (7 * s, -6, 0), **w); a("ROUE_AR_%s_JANTE" % n, jante_ar(s), "Roue arrière %s moulée, huit bras" % c, "[P] plan, [V] photo", (11 * s, -6, 0), **w); a("ROUE_AR_%s_MOYEU" % n, moyeu_ar(s), "Graisseur et valve de la roue arrière %s" % c, "[E]", (14 * s, -6, 0), **w)
    w = dict(os_="ROUE_AV", ouvert=1); a("ROUE_AV_PNEU", pneu_av(), "Pneu avant, 200 mm", "[P] plan, [V] photo", (0, -9, 10), **w); a("ROUE_AV_JANTE", jante_av(), "Roue avant moulée", "[P] plan ; creux [E]", (0, -9, 10), **w); a("ROUE_AV_VALVE", valve_av(), "Valve de la roue avant", "[E]", (3, -9, 10), **w)
    a("CHA_CHAPE", chape(), "Chape au bout du cadre, qui porte la fourche", "[P] plan, [V] photo", (0, -1, 7)); a("CHA_FOURCHE", fourche(), "Fourche de la roue avant, tôle de 5 mm pliée", "[P] plan, [V] photo ; dégagement du capot [E]", (0, -4, 12)); a("CHA_FOURCHE_VISSERIE", visserie_fourche(), "Axe de la roue avant, entretoises et boulon de chape", "[P] plan, [V] photo", (0, -6, 14), **O)
    w = dict(os_="TIMON"); a("CHA_TIMON", timon(), "Timon : caisson de tôle pliée, cinq trous à bord tombé", "[P] plan, [V] photo", (0, 3, 16), **w, **O); a("CHA_TIMON_FOND", fond_timon(), "Dos du timon et bouchon du haut", "[V] trous sombres sur la photo ; [E]", (0, 3, 12), **w); a("CHA_TIMON_POIGNEE", poignee(), "Poignée en D gainée de caoutchouc", "[P] plan, [V] photo", (0, 5, 21), **w); a("CHA_TIMON_POIGNEE_VIS", vis_poignee(), "Vis de la poignée", "[E]", (0, 5, 10), niv=1, **w, **O)
    a("CHA_TIMON_PIVOT", pivot(), "Broche du pivot du timon et son anneau", "[E]", (0, 0, 17), **O); a("CHA_BOUCHONS", bouchons(), "Bouchons des tubes du bac", "[V] bouts de tube de la photo ; [E]", (0, 5, -11), **O); a("CHA_MASSE", masse(), "Borne et tresse de masse entre le cadre et la platine du moteur", "[E]", (0, 0, 0), **O); a("CHA_ANNEAUX", anneaux(), "Anneaux d'arrimage", "[E]", (0, -7, -4))
    return L
