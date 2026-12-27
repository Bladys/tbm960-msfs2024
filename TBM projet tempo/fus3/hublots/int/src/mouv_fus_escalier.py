# -*- coding: utf-8 -*-
"""Cinematique de l'escalier de cabine, de la main courante et du marchepied du pilote (TBM 960). numpy seul.

Escalier. Repere local, escalier DEPLOYE : u vers l'exterieur, v vers le haut, f le long de la charniere vers l'avant (w = -f vers l'arriere).
  H = RE @ (u, v, f) + OE. Les cotes (u, v) sont relevees sur N2PD (meme mecanisme), F-HAHF et N960DH par cameras calees.
  D(groupe, e) : place dans H une piece dessinee deployee dans ce repere ; la piece livree est D(groupe, 0) @ piece, et la matrice du groupe D(e) @ D(0)^-1.
  Axe un peu different de F.AXES["ESCALIER"] (meme charniere a 0,2 in pres devant, 0,9 derriere) : lacet mesure 5,4 deg au lieu de 8, et 138,5 deg de course au lieu de 135.
Main courante. Le tube tourne autour de P, dans un plan un peu lace vers le nez ; la biellette S-K et la barre K-I, presque alignees quand le tube est sorti, se plient genou en haut, vers la cabine, quand il descend.
Marchepied. La section haute bascule de 185 deg par-dessus le seuil autour de MP_A, puis les jambes se deplient de 121 deg vers le dehors autour de MP_P1, jusqu'a buter sur l'axe du bout des montants.
  Porte fermee, la plaque argentee de la porte le repousse de 2 deg vers la cabine ; il reprend sa place pendant les premiers 13 % de l'ouverture de la porte."""
import math
import numpy as np
import cotes_fuselage as F

RAD = math.pi / 180


def _rx(axe, deg):
    c, s = math.cos(deg * RAD), math.sin(deg * RAD); M = np.eye(3); i, j = {"x": (1, 2), "z": (0, 1)}[axe]; M[i, i] = M[j, j] = c; M[i, j], M[j, i] = -s, s; return M


def _h(R=np.eye(3), o=(0, 0, 0)):
    M = np.eye(4); M[:3, :3] = R; M[:3, 3] = o; return M


def tourne(p, deg):
    """rotation de deg dans le plan (u, v) autour du point p, positive de u vers v."""
    p = np.r_[np.asarray(p, float)[:2], 0]; R = _rx("z", deg); return _h(R, p - R @ p)


# ------------------------------------------------------------------ escalier : cotes maitresses, repere local deploye
LACET, TANGAGE, DEVERS = 5.4, -.8, 0.
OE = np.array([21.95, -16.80, -208.71])
_d = LACET * RAD; RE = np.stack([[math.cos(_d), 0, -math.sin(_d)], [0, 1, 0], [math.sin(_d), 0, math.cos(_d)]], 1) @ _rx("x", TANGAGE) @ _rx("z", DEVERS)
E0 = _h(RE, OE)
AXE_AV, AXE_AR, F_AXE = np.array([-1.01, .72]), np.array([-1.29, .72]), 7.75      # charniere sur le seuil : les deux tourillons (u, v) a f = +-7,75 ; axe de 1 deg plus en biais que les limons, pour suivre la porte une fois releve
ANGLE = 138.5                                                    # de releve a deploye
P1, P2 = np.array([7.27, -8.53]), np.array([13.55, -17.24])      # axes de la marche du milieu et de la marche basse sur les limons
B1, B2 = np.array([12.99, -9.27]), np.array([18.48, -19.28])     # axes des barres polies, pres du nez des marches
PLI_BAS = 128.0                                                  # repli de la marche basse ; celui de l'autre s'en deduit


def _angles(t2):
    """repli de la marche du milieu quand la marche basse est repliee de t2 degres : quadrilatere P1 B1 B2 P2."""
    a, b = np.hypot(*(B1 - P1)), np.hypot(*(B1 - B2)); r = B2 - P2; t = t2 * RAD; Q = P2 + np.array([math.cos(t) * r[0] - math.sin(t) * r[1], math.sin(t) * r[0] + math.cos(t) * r[1]])
    d = Q - P1; D = np.hypot(*d); g = math.acos(min(1, max(-1, (a * a + D * D - b * b) / (2 * a * D)))); a0 = math.atan2(*(B1 - P1)[::-1]); x = math.atan2(d[1], d[0]) + _SG * g - a0
    return math.degrees((x + math.pi) % (2 * math.pi) - math.pi)


_SG = 1; _SG = 1 if abs(_angles(0.0)) < 1e-6 else -1
PLI_MI = _angles(PLI_BAS)


def _avance(c):
    """c = 0 releve, 1 deploye -> replis (marche du milieu, marche basse) en degres."""
    t2 = PLI_BAS * (1 - c); return _angles(t2), t2


AXE = [F.applique(E0, np.r_[AXE_AV, F_AXE]), F.applique(E0, np.r_[AXE_AR, -F_AXE])]      # le meme axe dans H : bouts avant et arriere


def place(groupe, esc=1.0, marches=1.0):
    """4x4 qui amene dans H une piece dessinee deployee dans le repere local ; esc, marches : avancements 0 (releve) a 1 (deploye)."""
    M = F.matrice(AXE[1], AXE[0], ANGLE * (1 - esc)) @ E0; t1, t2 = _avance(marches)
    if groupe == "ESC_MARCHE_MI": return M @ tourne(P1, t1)
    if groupe == "ESC_MARCHE_BAS": return M @ tourne(P2, t2)
    if groupe == "ESC_BARRES":
        q1 = F.applique(tourne(P1, t1), np.r_[B1, 0]); q2 = F.applique(tourne(P2, t2), np.r_[B2, 0]); t = math.degrees(math.atan2(*(q2 - q1)[1::-1]) - math.atan2(*(B2 - B1)[::-1])); R = _rx("z", t); return M @ _h(R, q1 - R @ np.r_[B1, 0])
    return M


ESC = ("ESCALIER", "ESC_MARCHE_MI", "ESC_MARCHE_BAS", "ESC_BARRES")
FERME = {g: place(g, 0, 0) for g in ESC}                         # place de chaque groupe dans l'etat livre (releve)


# ------------------------------------------------------------------ main courante
# Le tube sorti est de biais : son bout va vers le nez de 3,64 deg (axe mesure en trois dimensions sur F-HAHF, N960DH et N2PD). Le mecanisme tourne donc dans un plan lace, qui passe par (x, a) = (X_R, A_R).
# Coordonnees de ce plan : s, horizontale, comptee comme x ; y ; z, distance au plan vers l'arriere. R_T passe de (s, y, z) a H.
# Compromis : sortie, la genouillere est a 0,3 in pres celle de N2PD et de N330KT ; rangee, le tube passe juste entre la porte fermee (x 24,1) et le pivot de la barre. Le vrai pivot du tube est plus dehors, de 0,1 a 1 in selon la profondeur qu'on lui donne (N2PD croisee avec N330KT) : la vraie porte laisse sans doute plus de place.
PSI_R, X_R, A_R = 3.64, 24.2, -197.06
_c, _s = math.cos(PSI_R * RAD), math.sin(PSI_R * RAD); R_T = np.array([[_c, 0, _s, X_R * (1 - _c)], [0, 1, 0, 0], [_s, 0, -_c, A_R - X_R * _s], [0, 0, 0, 1.0]])
A_F = -196.68                                                    # plan de reference des pieces fixes, contre le montant avant (a = constante)
R_PENTE = 33.9; _d = np.array([math.cos(R_PENTE * RAD), -math.sin(R_PENTE * RAD)])
R_P, R_RAC = np.array([22.52, 9.16]), np.array([25.65, 8.74])    # pivot ; centre du bord du tube, contre le col
R_BOUT, R_S = R_RAC + 19.75 * _d, R_RAC + 6.33 * _d              # centre de la boule du bout ; vis de la biellette
R_K, R_I = np.array([26.87, 2.27]), np.array([21.95, -1.02])     # genou, casse de 2 deg sous l'alignement : verrouille par son propre poids ; pivot fixe de la barre, au bout de la potence
ANGLE_R = 62.0                                                   # course du tube
L_BIEL, L_BAR = float(np.hypot(*(R_K - R_S))), float(np.hypot(*(R_I - R_K)))
R_K2 = R_K + (R_I - R_K) / L_BAR * 2.53                          # second axe laiton, au milieu de la barre


def _tour2(p, c, deg):
    p, c = np.asarray(p, float), np.asarray(c, float); d = p - c; k, s = math.cos(deg * RAD), math.sin(deg * RAD); return c + np.array([k * d[0] - s * d[1], s * d[0] + k * d[1]])


def _genou(q):
    """q = (tube, barre) en radians : S, K, defaut de longueur de la biellette et son gradient."""
    S = _tour2(R_S, R_P, q[0] / RAD); e = np.array([math.cos(q[1]), math.sin(q[1])]); K = R_I + L_BAR * e; d = S - K; p = S - R_P
    return S, K, d @ d - L_BIEL ** 2, np.array([2 * (d[1] * p[0] - d[0] * p[1]), -2 * L_BAR * (d[1] * e[0] - d[0] * e[1])])


def _ferme_boucle(q):
    for _ in range(12):
        *_x, g, G = _genou(q); q = q - g * G / (G @ G)
        if abs(g) < 1e-13: break
    return q


def _chemin(n=600):
    """Suite des positions (tube, barre), de rangee a sortie. Ni l'un ni l'autre ne convient seul comme parametre : la barre est presque au bout de sa course quand le tube est range, et le tube repart de 0,1 deg en arriere quand le genou passe l'alignement."""
    S = _tour2(R_S, R_P, -ANGLE_R); d = R_I - S; D = float(np.hypot(*d)); x = (L_BIEL ** 2 + D * D - L_BAR ** 2) / (2 * D); u = d / D; K = S + u * x + np.array([u[1], -u[0]]) * math.sqrt(L_BIEL ** 2 - x * x)
    q = _ferme_boucle(np.array([-ANGLE_R * RAD, math.atan2(*(K - R_I)[::-1])])); fin = np.array([0.0, math.atan2(*(R_K - R_I)[::-1])]); T = [q]; v = np.array([1.0, 0.0]); h = 1.6 / n
    while len(T) < 4 * n:
        G = _genou(q)[3]; t = np.array([G[1], -G[0]]) / np.hypot(*G); t = t if t @ v > 0 else -t; r = _ferme_boucle(q + h * t)
        if (fin - r) @ t <= 0: break
        T.append(r); q, v = r, t
    return np.array(T + [fin])


_CH = _chemin(); _LCH = np.r_[0, np.cumsum(np.hypot(*np.diff(_CH, axis=0).T))]; _LCH /= _LCH[-1]


def angles_rampe(c):
    """angles (tube, barre) en radians quand la rampe est sortie de la fraction c ; tube : 0 sorti."""
    if c <= 0: return _CH[0]
    if c >= 1: return _CH[-1]
    return _ferme_boucle(np.array([np.interp(c, _LCH, _CH[:, 0]), np.interp(c, _LCH, _CH[:, 1])]))


def genou(c):
    """positions (vis S, genou K) dans le plan de la rampe quand elle est sortie de la fraction c."""
    return _genou(angles_rampe(c))[:2]


def _plan(p0, q0, p1, q1):
    """4x4, dans le plan (s, y) : deplacement qui amene le segment p0 q0 sur p1 q1."""
    t = math.degrees(math.atan2(*(q1 - p1)[::-1]) - math.atan2(*(q0 - p0)[::-1])); R = _rx("z", t); return _h(R, np.r_[p1, 0] - R @ np.r_[p0, 0])


_RTi = np.linalg.inv(R_T)


def place_rampe(groupe, c):
    """4x4 (H) qui amene une piece dessinee SORTIE a la position de l'avancement c."""
    S, K = genou(c); return R_T @ (_plan(R_P, R_S, R_P, S) if groupe == "RAMPE" else _plan(R_S, R_K, S, K) if groupe == "RAMPE_BIELLE" else _plan(R_I, R_K, R_I, K)) @ _RTi


RAMPE = ("RAMPE", "RAMPE_BIELLE", "RAMPE_BARRE")
FERME.update({g: place_rampe(g, 0) for g in RAMPE})
_or = lambda g, p: tuple(round(float(v), 4) for v in F.applique(FERME[g], F.applique(R_T, np.r_[np.asarray(p, float)[:2], 0])))

# ------------------------------------------------------------------ marchepied du pilote
# Deux etats cales ensemble : releve (F-HAHF, photo 651) et deploye (N960DH), cameras calees dans H ; bout des montants sur F-HAHF vu de pres (EBACE 2023, camera calee) ; forme des jambes sur un TBM 900.
# Plan du marchepied : (x, y) de l'avion, z = distance au milieu, vers l'avant ; il suit la pente du seuil (l'axe monte de 1,15 deg vers l'avant) : MP_T passe de ce plan a H.
# Repere des montants : origine sur l'axe du bout (tetes dorees), X du cote du pivot des jambes (vers le dehors une fois releve), Y le long des montants, vers le bout. Repere des jambes : meme sens, origine sur leur pivot.
A_M, MP_TAU, MP_YA = -121.20, 1.15, -10.46
_c, _s = math.cos(MP_TAU * RAD), math.sin(MP_TAU * RAD); MP_T = np.array([[1, 0, 0, 0], [0, _c, _s, MP_YA * (1 - _c)], [0, -_s, _c, A_M + MP_YA * _s], [0, 0, 0, 1.0]])
MP_REL, MP_LS = np.array([21.80, .03]), -7.4                     # releve : place de l'axe du bout ; les montants penchent, haut vers le dehors
MP_DEP, MP_LD = np.array([24.03, -21.02]), 11.7                  # deploye : place de cet axe ; les montants rentrent vers le bas
MP_P = np.array([.60, -1.525])                                   # pivot des jambes, repere des montants
MP_R = 46.5                                                      # rotation du repere des jambes, deployees
_p2 = lambda deg, o: _h(_rx("z", deg), (*o, 0))
MP_HD = _p2(180 - MP_LD, MP_DEP); MP_P1 = F.applique(MP_HD, np.r_[MP_P, 0])[:2]; MP_BD = _p2(MP_R, MP_P1)      # repere des montants, repere des jambes -> plan, deploye
MP_BASCULE = 180 + MP_LS + MP_LD                                 # course de la section haute, par-dessus le seuil
_m = tourne((0, 0), MP_BASCULE)[:2, :2]; MP_A = np.linalg.solve(np.eye(2) - _m, MP_REL - _m @ MP_DEP)      # son axe, sur la platine : seul point fixe entre les deux etats
MP_DEPLI = 180 - MP_LD - MP_R - .9                               # deploiement des jambes ; repliees, elles rentrent de 0,9 deg vers la cabine pour ne pas toucher la levre du seuil
MP_SERRE, MP_LACHE = (2.0, -1.0), .13                            # porte fermee, sa plaque argentee repousse le marchepied vers la cabine : degres en plus pour la section haute, pour les jambes ; fraction de l'ouverture de la porte qui le relache
_Ti = np.linalg.inv(MP_T)


def place_mp(groupe, haut=1.0, bas=1.0, serre=0.0):
    """4x4 (H) : deplacement depuis l'etat deploye. haut, bas : avancements 0 (releve, replie) a 1 (deploye). serre : 1 porte fermee, 0 des qu'elle ne le touche plus (l'etat releve cale sur F-HAHF)."""
    M = tourne(MP_A, MP_BASCULE * (1 - haut) + MP_SERRE[0] * serre); return MP_T @ (M @ tourne(MP_P1, MP_DEPLI * (1 - bas) + MP_SERRE[1] * serre) if groupe == "MP_BAS" else M) @ _Ti


FERME.update({g: place_mp(g, 0, 0, 1) for g in ("MP_HAUT", "MP_BAS")})
_omp = lambda g, p: tuple(round(float(v), 4) for v in F.applique(FERME[g], F.applique(MP_T, np.r_[np.asarray(p, float)[:2], 0])))

# ------------------------------------------------------------------ declaration des groupes
_t = lambda q: tuple(round(float(v), 4) for v in q)
_o = lambda g, p, f=0.: _t(F.applique(FERME[g], np.r_[np.asarray(p, float)[:2], f]))
GROUPES = {
    "ESCALIER": dict(anim="cabine", parent="FUSELAGE", origine=_t((AXE[0] + AXE[1]) / 2)),
    "ESC_MARCHE_MI": dict(anim="cabine", parent="ESCALIER", origine=_o("ESC_MARCHE_MI", P1)),
    "ESC_MARCHE_BAS": dict(anim="cabine", parent="ESCALIER", origine=_o("ESC_MARCHE_BAS", P2)),
    "ESC_BARRES": dict(anim="cabine", parent="ESC_MARCHE_MI", origine=_o("ESC_BARRES", B1)),
    "RAMPE": dict(anim="cabine", parent="FUSELAGE", origine=_or("RAMPE", R_P)),
    "RAMPE_BIELLE": dict(anim="cabine", parent="RAMPE", origine=_or("RAMPE_BIELLE", R_S)),
    "RAMPE_BARRE": dict(anim="cabine", parent="FUSELAGE", origine=_or("RAMPE_BARRE", R_I)),
    "MP_HAUT": dict(anim="pilote", parent="FUSELAGE", origine=_omp("MP_HAUT", MP_A)),
    "MP_BAS": dict(anim="pilote", parent="MP_HAUT", origine=_omp("MP_BAS", MP_P1)),
}
_INV = {g: np.linalg.inv(M) for g, M in FERME.items()}


def pose(M, e):
    c, p = F.chrono("cabine", e["cabine"]), F.chrono("pilote", e["pilote"]); out = {g: place(g, c["escalier"], c["marches"]) for g in ESC}
    out.update({g: place_rampe(g, c["rampe"]) for g in RAMPE}); out.update({g: place_mp(g, p["marchepied"], p["echelle"], 1 - F.doux(p["porte"] / MP_LACHE)) for g in ("MP_HAUT", "MP_BAS")})
    return {g: q @ _INV[g] for g, q in out.items()}


if __name__ == "__main__":
    print("repli de la marche du milieu %.2f deg ; barre %.3f po ; genou sorti %s, range %s" % (PLI_MI, L_BAR, np.round(R_K, 2), np.round(genou(0)[1], 2)))
    print("marchepied : axe %s, course %.1f deg, pivot des jambes %s, deploiement %.1f deg" % (np.round(MP_A, 3), MP_BASCULE, np.round(MP_P1, 3), MP_DEPLI))
    for g, d in GROUPES.items(): print("%-15s parent %-14s origine %s" % (g, d["parent"], d["origine"]))
