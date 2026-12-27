# -*- coding: utf-8 -*-
"""Cinematique de l'escalier de cabine, de la main courante et du marchepied du pilote (TBM 960). numpy seul.

Escalier. Repere local, escalier DEPLOYE : u vers l'exterieur, v vers le haut, f le long de la charniere vers l'avant (w = -f vers l'arriere).
  H = RE @ (u, v, f) + OE. Les cotes (u, v) sont relevees sur N2PD (meme mecanisme), F-HAHF et N960DH par cameras calees.
  D(groupe, e) : place dans H une piece dessinee deployee dans ce repere ; la piece livree est D(groupe, 0) @ piece, et la matrice du groupe D(e) @ D(0)^-1.
  Axe un peu different de F.AXES["ESCALIER"] (meme charniere a 0,2 in pres devant, 0,9 derriere) : lacet mesure 5,4 deg au lieu de 8, et 138,5 deg de course au lieu de 135.
Main courante. Le tube tourne autour de P ; la biellette S-K et la barre K-I, alignees quand le tube est sorti, se plient genou en haut, vers la cabine, quand il descend.
Marchepied. La section haute bascule de 194 deg par-dessus le seuil autour de MP_A, puis la section basse se deplie de MP_DEPLI autour de MP_P1."""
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


# ------------------------------------------------------------------ main courante : plan du tube a = A_R
# Compromis entre trois mesures : tube et biellettes sorties (N2PD, camera calee ; bout du tube sur F-HAHF et N960DH) et rangees (image 11:40, camera calee sur l'escalier releve) :
# le genou monte vers la cabine, et le tube range passe du cote exterieur du pivot de la barre.
A_R = -196.68
R_P, R_RAC, R_BOUT = np.array([22.26, 9.136]), np.array([25.86, 8.69]), np.array([41.40, -2.62])      # pivot, racine et bout du tube, sorti
R_S, R_I = np.array([30.58, 5.255]), np.array([22.24, -1.347])   # vis de la biellette sur le tube ; pivot fixe de la barre, au bout de la potence
ANGLE_R = 58.4; L_BIEL = 4.95                                    # course du tube ; longueur de la biellette
L_BAR = float(np.hypot(*(R_S - R_I))) - L_BIEL + 1e-4            # alignees a la sortie : genouillere verrouillee
R_K = R_S + (R_I - R_S) / np.hypot(*(R_S - R_I)) * L_BIEL         # genou, sorti
R_K2 = R_K + (R_I - R_K) / np.hypot(*(R_I - R_K)) * 2.68         # second axe laiton : jonction de la barre plate et du bras


def _tour2(p, c, deg):
    p, c = np.asarray(p, float), np.asarray(c, float); d = p - c; k, s = math.cos(deg * RAD), math.sin(deg * RAD); return c + np.array([k * d[0] - s * d[1], s * d[0] + k * d[1]])


def genou(c):
    """positions (vis S, genou K) dans le plan (x, y) quand le tube est sorti de la fraction c."""
    S = _tour2(R_S, R_P, -ANGLE_R * (1 - c)); d = R_I - S; D = np.hypot(*d); x = (L_BIEL ** 2 + D * D - L_BAR ** 2) / (2 * D); u = d / D; return S, S + u * x + np.array([u[1], -u[0]]) * math.sqrt(max(L_BIEL ** 2 - x * x, 0.0))


def _plan(p0, q0, p1, q1):
    """4x4 (H) : deplacement plan a = constante qui amene le segment p0 q0 sur p1 q1."""
    t = math.degrees(math.atan2(*(q1 - p1)[::-1]) - math.atan2(*(q0 - p0)[::-1])); R = _rx("z", t); return _h(R, np.r_[p1, 0] - R @ np.r_[p0, 0])


def place_rampe(groupe, c):
    """4x4 (H) qui amene une piece dessinee SORTIE a la position de l'avancement c."""
    if groupe == "RAMPE": return _plan(R_P, R_S, R_P, genou(c)[0])
    S, K = genou(c); return _plan(R_S, R_K, S, K) if groupe == "RAMPE_BIELLE" else _plan(R_I, R_K, R_I, K)


RAMPE = ("RAMPE", "RAMPE_BIELLE", "RAMPE_BARRE")
FERME.update({g: place_rampe(g, 0) for g in RAMPE})

# ------------------------------------------------------------------ marchepied du pilote : plan (x, y), axes paralleles a a
A_M = -121.2                                                     # milieu du marchepied
MP_A, MP_BASCULE, MP_LEAN = np.array([24.0, -10.20]), 194.0, 12.5  # axe sur la platine du seuil ; course ; les montants deployes rentrent de 12,5 deg vers le bas (releve sur N960DH)
MP_U0 = np.array([26.15, -10.90])                                # haut des montants, deploye, dehors de la levre du seuil
_du = np.array([-math.sin(MP_LEAN * RAD), -math.cos(MP_LEAN * RAD)]); _dn = np.array([-_du[1], _du[0]])      # le long des montants hauts, et vers le dehors


def mp_pt(s, t=0.0): return MP_U0 + s * _du + t * _dn            # point des montants hauts : s a partir de la barre polie, t vers le dehors (deploye)


MP_P1, MP_P2 = mp_pt(8.40, .28), mp_pt(10.25)                    # axe de la section basse ; goujon qui l'arrete, au bout des montants
MP_C, MP_B = MP_P1 + (1.50, -4.00), MP_P1 + (3.90, -8.77)        # coude des montants bas ; barreau
MP_DEPLI = 128.8                                                 # deploiement de la section basse par rapport a la haute


def place_mp(groupe, haut=1.0, bas=1.0):
    M = tourne(MP_A, MP_BASCULE * (1 - haut)); return M @ tourne(MP_P1, MP_DEPLI * (1 - bas)) if groupe == "MP_BAS" else M


FERME.update({g: place_mp(g, 0, 0) for g in ("MP_HAUT", "MP_BAS")})

# ------------------------------------------------------------------ declaration des groupes
_t = lambda q: tuple(round(float(v), 4) for v in q)
_o = lambda g, p, f=0.: _t(F.applique(FERME[g], np.r_[np.asarray(p, float)[:2], f]))
GROUPES = {
    "ESCALIER": dict(anim="cabine", parent="FUSELAGE", origine=_t((AXE[0] + AXE[1]) / 2)),
    "ESC_MARCHE_MI": dict(anim="cabine", parent="ESCALIER", origine=_o("ESC_MARCHE_MI", P1)),
    "ESC_MARCHE_BAS": dict(anim="cabine", parent="ESCALIER", origine=_o("ESC_MARCHE_BAS", P2)),
    "ESC_BARRES": dict(anim="cabine", parent="ESC_MARCHE_MI", origine=_o("ESC_BARRES", B1)),
    "RAMPE": dict(anim="cabine", parent="FUSELAGE", origine=_t((*R_P, A_R))),
    "RAMPE_BIELLE": dict(anim="cabine", parent="RAMPE", origine=_o("RAMPE_BIELLE", R_S, A_R)),
    "RAMPE_BARRE": dict(anim="cabine", parent="FUSELAGE", origine=_t((*R_I, A_R))),
    "MP_HAUT": dict(anim="pilote", parent="FUSELAGE", origine=_t((*MP_A, A_M))),
    "MP_BAS": dict(anim="pilote", parent="MP_HAUT", origine=_o("MP_BAS", MP_P1, A_M)),
}
_INV = {g: np.linalg.inv(M) for g, M in FERME.items()}


def pose(M, e):
    c, p = F.chrono("cabine", e["cabine"]), F.chrono("pilote", e["pilote"]); out = {g: place(g, c["escalier"], c["marches"]) for g in ESC}
    out.update({g: place_rampe(g, c["rampe"]) for g in RAMPE}); out.update({g: place_mp(g, p["marchepied"], p["echelle"]) for g in ("MP_HAUT", "MP_BAS")})
    return {g: q @ _INV[g] for g, q in out.items()}


if __name__ == "__main__":
    print("repli de la marche du milieu %.2f deg ; barre %.3f po ; genou sorti %s, range %s" % (PLI_MI, L_BAR, np.round(R_K, 2), np.round(genou(0)[1], 2)))
    for g, d in GROUPES.items(): print("%-15s parent %-14s origine %s" % (g, d["parent"], d["origine"]))
