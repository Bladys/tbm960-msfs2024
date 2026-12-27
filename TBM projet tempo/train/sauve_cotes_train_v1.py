# -*- coding: utf-8 -*-
"""
Cotes et cinematique du train avant du TBM 960 (modele courant, 2024 et suivants, jambe a phare a diodes). Unites : pouces et degres.

Deux reperes, main droite dans l'ordre (gauche de l'avion, haut, avant) :
  H = (x, y, a) : repere du nez, commun avec l'helice, le moteur et le capot. x > 0 = cote GAUCHE de l'avion, y vers le haut, a vers le nez,
                  0 = axe de l'helice, plan des axes de pales. s = -3,85 - a. Bras officiel : a = 43,25 - bras.
  T = (X, Y, Z) : repere de la jambe, train sorti, avion pose (etat statique = etat modelise). Y le long de l'axe de la jambe, vers le haut ;
                  Z vers l'avant ; X vers la gauche de l'avion ; origine sur l'axe de la jambe, a hauteur de l'essieu.
Origine de chaque cote : [O] document officiel (PIM TBM 960, manuels de l'atterrisseur et des roues)  [P] mesuree sur photo calee (TBM 960 de 2024 vu de face,
  N961PG cote droit, F-HAHF cote gauche, photo officielle "Warranties" de trois quarts avant gauche, sept images de la video)  [C] piece reelle de TBM 700 photographiee  [D] dessin officiel  [E] estimee
"""
import math
import numpy as np

INCL = 14.6                                       # [P] inclinaison de la jambe vers l'arriere (le haut est en arriere du bas)
_c, _s = math.cos(math.radians(INCL)), math.sin(math.radians(INCL))
AXE = (0.0, 0.0, .286)                            # essieu dans T : il est un peu en avant de l'axe de la jambe [P]
ESSIEU = (0.0, -47.60, -46.30)                    # essieu dans H, avion pose : bras officiel 2,275 m [O], hauteur [P]
ORIGINE = np.array([0.0, ESSIEU[1] - AXE[2] * _s, ESSIEU[2] - AXE[2] * _c])
T2H = np.eye(4); T2H[:3, :3] = [[1, 0, 0], [0, _c, _s], [0, -_s, _c]]; T2H[:3, 3] = ORIGINE
H2T = np.linalg.inv(T2H)
R_LIBRE, R_CHARGE = 6.94, 6.40                    # rayon du pneu 5.00-5 : libre [O] 13,65 a 14,20 in de diametre ; ecrase [P]
SOL = ESSIEU[1] - R_CHARGE                        # plan du sol, avion pose : -54,0


def t(X, Y, Z):
    """Point du repere de la jambe -> repere du nez."""
    return tuple(float(v) for v in (T2H @ np.array([X, Y, Z, 1.0]))[:3])


def dt(X, Y, Z):
    """Direction du repere de la jambe -> repere du nez."""
    return tuple(float(v) for v in T2H[:3, :3] @ np.array([X, Y, Z], float))


def h(x, y, a):
    """Point du repere du nez -> repere de la jambe."""
    return tuple(float(v) for v in (H2T @ np.array([x, y, a, 1.0]))[:3])


# ------------------------------------------------------------------ amortisseur
DETENTE = 3.40                                    # de la position statique a la detente complete [D] 95 a 105 mm, [E] 86 mm pour que le pneu passe dans la soute
ECRASEMENT = 2.30                                 # de la position statique a la compression complete [O] 57 a 63 mm
R_TIGE = .95                                      # tube chrome [P] 45 a 51 mm de diametre

# ------------------------------------------------------------------ corps fixe (repere T)
PIVOT_T = (0.0, 27.20, 3.00)                      # axe des tourillons, parallele a X [C] hauteur, [E] decalage vers l'avant
X_TOURILLON = 5.85                                # bout des bras [C] ; diametre du bout 2,2 in
R_TOURILLON = 1.10
Y_SOMMET = 29.95                                  # dessus du chapeau, rayon 2,09 [D]
Y_BAGUES = (24.0, 19.4)                           # deux bagues creme qui encadrent le manchon a oreille [P]
R_CORPS = 1.95                                    # tube du corps [C] 99 mm
Y_JUPE = 14.20                                    # bord inferieur de la jupe fixe (devant ; il remonte derriere) [P] [C]
R_JUPE = 2.50
AXE_VERIN_T = (-3.80, 21.87, 3.00)                # oeil de la tige du verin, sur l'axe chrome avant ; centre de l'oeil dore [P]
Y_AXE_AVANT, Z_AXE_AVANT = 21.87, 3.00            # axe chrome transversal (parallele a X), diametre 25 mm, devant le corps [P]
GALET_T = (2.0, 14.32, -4.93)                     # galet noir au bout du bras arriere gauche [P]
BRAS_GALET_T = ((.52, 18.2, -2.45), (.52, 16.46, -2.57))   # ses deux boulons noirs, sur la face arriere du corps [P]
PHARE_T = (1.82, 19.23, 4.62)                     # centre de la glace du phare [P] ; normale inclinee de PHARE_INCL dans le plan YZ
PHARE_INCL = 12.6                                 # la normale du phare est a 12,6 deg au-dessous de Z (donc 2 deg au-dessus de l'horizontale) [P]
PHARE_R = (2.17, 2.40)                            # rayon de la glace, rayon exterieur du collier

# ------------------------------------------------------------------ partie tournante et coulissante (repere T, position statique)
COMPAS_HAUT_T = (0.0, 13.35, 2.23)                # pivot du compas superieur sur le collier tournant, axe X, bouts a X = +-1,86 [P]
COMPAS_BAS_T = (0.0, 8.875, 2.47)                 # pivot du compas inferieur sur la tete de fourche, bouts a X = +-1,88 [P]
COMPAS_GENOU_T = (0.0, 11.55, 7.16)               # boulon commun, de X = +1,28 a X = -0,86 [P]
Y_COLLIER = (10.55, 14.0)                         # collier tournant : bas et haut [P]
FOURCHE = dict(tete_y=(6.9, 9.6), coude=((1.7, 8.0, 0.0), (3.3, 8.3, .05)), bras_x=3.75, bras_d=1.83, bout_x=4.95)   # demi-fourche a gauche [P] : bras X 2,84 a 4,67 de Y 5,2 a 1,3
JANTE = dict(r_rebord=3.25, demi_largeur=2.18, r_siege=2.50)    # [O] 5 in au siege, 3,50 in entre rebords
PNEU = dict(r=R_LIBRE, demi_largeur=2.46, r_epaule=6.2, x_epaule=2.1, rainures=(-.83, .83))   # [O] [P] trois nervures, deux rainures

# ------------------------------------------------------------------ soute, trappes et ventre (repere H)
A_AVANT, A_ARRIERE = -45.05, -88.00               # bords avant et arriere des trappes [P] ; ouverture : 0,1 in de plus de chaque cote
A_JOINT_PORTE = -80.7                             # joint vertical du segment arriere des trappes (83 % de la longueur) [P]
EP_PORTE = 1.0                                    # epaisseur des trappes [P]
OUVERT_G, OUVERT_D = 87.0, 82.0                   # ouverture : la gauche est presque verticale, la droite penche de 8 deg vers l'interieur [P]
DEMI_SOUTE = 7.40                                 # demi-largeur interieure de la soute
PLAFOND = [(-44.95, -23.95), (-44.95, -15.4), (-46.3, -14.1), (-57.6, -14.1), (-60.3, -10.2), (-70.8, -9.9), (-73.6, -7.2), (-87.4, -7.2), (-88.9, -8.7), (-88.9, -25.05)]    # profil (a, y) des parois [E]


def x_charniere(a):
    """Demi-ecartement des lignes de charniere, donc largeur de chaque trappe : 5,95 a l'avant, 6,45 a l'arriere [P] 150 et 162 mm."""
    return 5.95 + .5 * (A_AVANT - a) / (A_AVANT - A_ARRIERE)


def y_ventre(a):
    """Hauteur de la peau au milieu du ventre ; derriere le capot (a < -77,85) elle est prolongee [E]."""
    from cotes_moteur import creux
    s = -3.85 - a
    return -float(creux(s)) if s <= 74 else -25.1 - .15 * (1 - math.exp(-(s - 74) / 8))


# ouvertures du ventre, relevees sur la photo de face puis recalees sur le bord avant des trappes [P] ; toutes symetriques sauf la goulotte
OUIES = [dict(a0=-49.0, a1=-51.1, x0=7.35, x1=11.35), dict(a0=-52.5, a1=-54.6, x0=7.45, x1=11.6), dict(a0=-56.0, a1=-58.1, x0=7.75, x1=11.95)]    # trois ouies par cote : bord avant, levre arriere, bouts ; la levre descend de 0,55 in, ouverture vers l'arriere
OVALE = dict(x=10.8, a=-62.8, r=2.15)             # un trou rond affleurant par cote : sortie du separateur ("two apertures located under engine cowling" [O])
GOULOTTE = dict(x=(-11.9, -8.8), a=(-43.9, -48.4), r=1.0)      # goulotte d'evacuation, cote DROIT seulement
JOINT_AV_VENTRE = [(0, 36.2), (6, 35.75), (10, 35.0), (12, 34.5), (14, 33.8), (16, 32.95), (18, 32.1), (20, 31.55), (21.5, 31.3)]       # joint avant du capot inferieur sous le ventre : (|x|, s) [P]
JOINT_LONG = [(-39.0, 11.9), (-45.0, 12.35), (-52.6, 12.65), (-60.0, 13.2), (-64.3, 13.4), (-77.3, 13.9)]                               # joints longitudinaux du panneau de ventre : (a, |x|) ; vis quart de tour 0,45 in a l'exterieur, a = -45, -51, -57,5, -64, -70,5 [P]

# ------------------------------------------------------------------ relevage : pivot, verin, arbre des trappes, direction
PIVOT = t(*PIVOT_T)                               # axe des tourillons dans H
RENTREE = 109.5                                   # angle de relevage, vers l'arriere [E]
AXE_VERIN = t(*AXE_VERIN_T)                       # oeil de tige, train sorti
VERIN_AR = (-4.35, -12.50, -76.50)                # articulation arriere du corps [E] : pente de 27 deg vue sur la photo, masse officielle a 2,800 m
R_VERIN = 1.475                                   # corps de 75 mm [P] ; proportions de l'image du fabricant : ferme 7,35 D, sorti 10,45 D, tige 0,45 D
ARBRE = (0.0, -12.60, -69.50)                     # arbre de commande des trappes, parallele a x [E]
R_MANIVELLE_X = 5.2                               # plan des deux manivelles
ENGAGE = 82.0                                     # angle de jambe ou le galet touche le bras de came ; regle pour que le pneu passe entre les trappes (jeu mini 8 mm)
BIELLE_PORTE = dict(u=1.3, v=1.5)                 # point d'accroche sur la trappe : a u de la charniere, v au-dessus de la face exterieure
DIR_T = dict(y_palonnier=34.2, levier=(4.0, 34.2, -.4), x_doigt=2.9, y_doigt=30.9, z_doigt=-.55)     # palonnier de direction : tourne autour de l'axe de la jambe, fixe a l'avion ; deux doigts pousseurs [E]
LEVIER_CLOISON = dict(axe=(1.2, -73.2), r=3.4, y=-10.6)        # levier vertical pres de la cloison : axe (x, a), rayon, hauteur de la bielle [E]


def rx(deg, p):
    """Rotation autour de l'axe x passant par p (repere H). Angle positif = la jambe se releve : le bas part vers l'arriere puis vers le haut."""
    q = math.radians(deg); c, s = math.cos(q), math.sin(q); M = np.eye(4); M[1:3, 1:3] = [[c, -s], [s, c]]; p = np.asarray(p, float); M[:3, 3] = p - M[:3, :3] @ p; return M


def raxe(deg, p, d):
    """Rotation autour d'une droite quelconque (point p, direction d), regle de la main droite dans (x, y, a)."""
    d = np.asarray(d, float) / np.linalg.norm(d); q = math.radians(deg); K = np.array([[0, -d[2], d[1]], [d[2], 0, -d[0]], [-d[1], d[0], 0]]); R = np.eye(3) + math.sin(q) * K + (1 - math.cos(q)) * K @ K
    M = np.eye(4); M[:3, :3] = R; p = np.asarray(p, float); M[:3, 3] = p - R @ p; return M


def _tr(v): M = np.eye(4); M[:3, 3] = v; return M


def _pt(M, p): return (M @ np.r_[np.asarray(p, float), 1.0])[:3]


def _vers(p, d0, d1, q=None):
    """Isometrie qui amene le point p en q et la direction d0 sur d1 par le plus court chemin."""
    q = p if q is None else q; d0, d1 = (np.asarray(d, float) / np.linalg.norm(d) for d in (d0, d1)); v = np.cross(d0, d1); n = np.linalg.norm(v)
    M = np.eye(4) if n < 1e-9 else raxe(math.degrees(math.atan2(n, d0 @ d1)), (0, 0, 0), v); M[:3, 3] = np.asarray(q, float) - M[:3, :3] @ np.asarray(p, float); return M


def longueur_verin(phi): return float(np.linalg.norm(_pt(rx(phi, PIVOT), AXE_VERIN) - np.array(VERIN_AR)))


L_SORTI, L_RENTRE = longueur_verin(0), longueur_verin(RENTREE)


def angle_jambe(k):
    """k = 0 : train rentre, 1 : train sorti. La tige du verin avance a vitesse constante."""
    L = L_RENTRE + (L_SORTI - L_RENTRE) * float(np.clip(k, 0, 1)); a, b = 0.0, RENTREE
    for _ in range(60):
        m = (a + b) / 2
        a, b = (m, b) if longueur_verin(m) > L else (a, m)
    return (a + b) / 2


def _incl_came(phi):
    g = _pt(rx(phi, PIVOT), t(*GALET_T)); return math.degrees(math.atan2(g[1] - ARBRE[1], g[2] - ARBRE[2]))


COURSE_ARBRE = _incl_came(RENTREE) - _incl_came(ENGAGE)


def angle_arbre(phi):
    """Rotation de l'arbre des trappes : 0 = trappes ouvertes (bras de came au repos), COURSE_ARBRE = trappes fermees."""
    return float(np.clip(_incl_came(phi) - _incl_came(ENGAGE), 0, COURSE_ARBRE)) if phi > ENGAGE else 0.0


def _charniere(c):
    """Axe de charniere de la trappe du cote c (+1 gauche, -1 droite) : point et direction (vers l'avant), sur la peau exterieure."""
    p, q = (np.array([c * x_charniere(a), y_ventre(a), a]) for a in (A_AVANT, A_ARRIERE)); d = p - q; return q, d / np.linalg.norm(d)


def m_porte(c, deg):
    """Trappe du cote c ouverte de deg, a partir de la position fermee."""
    p, d = _charniere(c); return raxe(c * deg, p, d)


def _accroche(c): p, d = _charniere(c); k = (ARBRE[2] - p[2]) / d[2]; q = p + k * d; return q + np.array([-c * BIELLE_PORTE["u"], BIELLE_PORTE["v"], 0])          # trappe fermee


def _axe_manivelle(sigma, r, a0): q = math.radians(a0 + sigma); return np.array([ARBRE[1] + r * math.sin(q), ARBRE[2] + r * math.cos(q)])


def _regle(c, ouvert):
    """Rayon de manivelle pour que la bielle ait la meme longueur ouverte et fermee, manivelle alignee avec la bielle a l'ouverture."""
    D1, D0 = _pt(m_porte(c, ouvert), _accroche(c)), _accroche(c); x = c * R_MANIVELLE_X; o = np.array([x, ARBRE[1], ARBRE[2]]); a, b = .5, 8.0

    def ec(r):
        a0 = math.degrees(math.atan2(D1[1] - o[1], D1[2] - o[2])); P1 = np.r_[x, _axe_manivelle(0, r, a0)]; P0 = np.r_[x, _axe_manivelle(COURSE_ARBRE, r, a0)]; return np.linalg.norm(P1 - D1) - np.linalg.norm(P0 - D0), a0, float(np.linalg.norm(P1 - D1))
    for _ in range(60):
        m = (a + b) / 2
        a, b = (m, b) if ec(m)[0] > 0 else (a, m)
    return (a + b) / 2, *ec((a + b) / 2)[1:]


MANIVELLE = {1: _regle(1, OUVERT_G), -1: _regle(-1, OUVERT_D)}         # cote : (rayon, angle au repos, longueur de bielle)


def axe_manivelle(c, sigma): r, a0, _ = MANIVELLE[c]; return np.r_[c * R_MANIVELLE_X, _axe_manivelle(sigma, r, a0)]


def angle_porte(c, sigma):
    """Ouverture de la trappe pour une rotation sigma de l'arbre : longueur de bielle constante."""
    P, L, A = axe_manivelle(c, sigma), MANIVELLE[c][2], _accroche(c); o = OUVERT_G if c > 0 else OUVERT_D
    if sigma <= 0:
        return o
    f = lambda d: float(np.linalg.norm(_pt(m_porte(c, d), A) - P)) - L; a, b = 0.0, o - 1e-6                   # la distance croit avec l'ouverture
    if f(a) >= 0:
        return 0.0
    for _ in range(50):
        m = (a + b) / 2
        a, b = (m, b) if f(m) < 0 else (a, m)
    return (a + b) / 2


def _compas(c):
    """Genou des compas pour une compression c : point (Y, Z) dans T, et angles de rotation des deux branches (deg, autour de +X dans T)."""
    U, L0, K0 = (np.array(p[1:]) for p in (COMPAS_HAUT_T, COMPAS_BAS_T, COMPAS_GENOU_T)); r1, r2 = np.linalg.norm(K0 - U), np.linalg.norm(K0 - L0); L = L0 + [c, 0]; D = L - U; d = np.linalg.norm(D); a = (r1 * r1 - r2 * r2 + d * d) / (2 * d)
    e = D / d; n = np.array([-e[1], e[0]]); n = n if n[1] > 0 else -n; K = U + a * e + math.sqrt(max(r1 * r1 - a * a, 0)) * n; g = lambda p, q: math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])); return K, g(U, K) - g(U, K0), g(L, K) - g(L0, K0)


def etat(sortie=1.0, compression=0.0, braquage=0.0, roue=0.0):
    """Matrices 4x4 (repere H) de chaque groupe mobile, a appliquer aux pieces modelisees dans l'etat statique.
    sortie : 1 = sorti, 0 = rentre ; compression en pouces, de -DETENTE (detendu) a +ECRASEMENT ; braquage en degres, positif = roue vers la gauche ; roue en degres, sens de la marche avant."""
    phi = angle_jambe(sortie); J = rx(phi, PIVOT); ax = dt(0, 1, 0); O = t(0, 0, 0); S = raxe(braquage, O, ax); C = _tr(np.array(ax) * compression); _, b1, b2 = _compas(compression); X = (1.0, 0, 0)
    sg = angle_arbre(phi); M = dict(FIXE=np.eye(4), JAMBE=J, TOURNANT=J @ S, COULISSANT=J @ S @ C)
    M["COMPAS_HAUT"] = J @ S @ raxe(b1, t(*COMPAS_HAUT_T), X); M["COMPAS_BAS"] = J @ S @ C @ raxe(b2, t(*COMPAS_BAS_T), X); M["ROUE"] = J @ S @ C @ raxe(roue, t(*AXE), X)
    p0, p1, o = np.array(AXE_VERIN), _pt(J, AXE_VERIN), np.array(VERIN_AR); V = _vers(o, p0 - o, p1 - o); M["VERIN_CORPS"] = V; M["VERIN_TIGE"] = _tr((p1 - o) / np.linalg.norm(p1 - o) * (np.linalg.norm(p1 - o) - np.linalg.norm(p0 - o))) @ V
    M["ARBRE_PORTES"] = rx(-sg, ARBRE)
    for c, n, o_ in ((1, "G", OUVERT_G), (-1, "D", OUVERT_D)):
        d = angle_porte(c, sg); M["PORTE_" + n] = m_porte(c, d) @ np.linalg.inv(m_porte(c, o_)); A0, A1 = _pt(m_porte(c, o_), _accroche(c)), _pt(m_porte(c, d), _accroche(c)); P0, P1 = axe_manivelle(c, 0), axe_manivelle(c, sg); M["BIELLE_PORTE_" + n] = _vers(P0, A0 - P0, A1 - P1, P1)
    b = float(np.clip(braquage, -30, 30)); Y = raxe(b, O, ax); M["PALONNIER"] = Y; q0 = np.array(t(*DIR_T["levier"])); q1 = _pt(Y, q0); e = LEVIER_CLOISON; w = np.array([e["axe"][0], e["y"], e["axe"][1]]); r0 = w + [e["r"], 0, 0]; L = np.linalg.norm(r0 - q0); a_, b_ = -80.0, 80.0
    f = lambda g: float(np.linalg.norm(_pt(raxe(g, w, (0, 1, 0)), r0) - q1)) - L
    for _ in range(50):
        m = (a_ + b_) / 2
        a_, b_ = (m, b_) if f(a_) * f(m) > 0 else (a_, m)
    g = (a_ + b_) / 2; r1 = _pt(raxe(g, w, (0, 1, 0)), r0); M["LEVIER_DIRECTION"] = raxe(g, w, (0, 1, 0)); M["BIELLE_DIRECTION"] = _vers(q0, r0 - q0, r1 - q1, q1)
    return M


GROUPES = "FIXE JAMBE TOURNANT COULISSANT COMPAS_HAUT COMPAS_BAS ROUE VERIN_CORPS VERIN_TIGE ARBRE_PORTES PORTE_G PORTE_D BIELLE_PORTE_G BIELLE_PORTE_D PALONNIER BIELLE_DIRECTION LEVIER_DIRECTION".split()

if __name__ == "__main__":
    import sys
    np.set_printoptions(precision=2, suppress=True)
    print("origine de T dans H", ORIGINE, " sol", SOL, " pivot", np.round(PIVOT, 2), " oeil du verin", np.round(AXE_VERIN, 2))
    print("verin : sorti %.2f in, rentre %.2f in, course %.2f in (%.0f mm)" % (L_SORTI, L_RENTRE, L_SORTI - L_RENTRE, 25.4 * (L_SORTI - L_RENTRE)))
    print("arbre des trappes : course %.1f deg ; manivelles gauche r %.2f, droite r %.2f, bielles %.2f et %.2f in" % (COURSE_ARBRE, MANIVELLE[1][0], MANIVELLE[-1][0], MANIVELLE[1][2], MANIVELLE[-1][2]))
    print("  k   jambe arbre  porteG porteD | essieu y, a | pneu bas, haut, arriere | galet y, a | bras de levier du verin")
    mini = 9
    for k in np.linspace(0, 1, 21):
        M = etat(k, -DETENTE); p = angle_jambe(k); s = angle_arbre(p); e = _pt(M["COULISSANT"], t(*AXE)); g = _pt(M["JAMBE"], t(*GALET_T)); v = _pt(M["JAMBE"], AXE_VERIN); u = v - np.array(VERIN_AR); u /= np.linalg.norm(u); w = v - np.array(PIVOT); bl = w[1] * u[2] - w[2] * u[1]
        print("%.2f %6.1f %5.1f %6.1f %6.1f | %6.2f %7.2f | %6.2f %6.2f %7.2f | %6.2f %7.2f | %5.2f" % (k, p, s, angle_porte(1, s), angle_porte(-1, s), e[1], e[2], e[1] - R_LIBRE, e[1] + R_LIBRE, e[2] - R_LIBRE, g[1], g[2], bl))
    # le pneu passe-t-il entre les trappes et derriere le bord arriere de l'ouverture ?
    pire = {}
    for k in np.linspace(0, 1, 401):
        M = etat(k, -DETENTE); e = _pt(M["COULISSANT"], t(*AXE)); al = np.linspace(0, 2 * math.pi, 181); P = np.stack([np.zeros(181), e[1] + R_LIBRE * np.sin(al), e[2] + R_LIBRE * np.cos(al)], 1); b = P[(P[:, 1] < y_ventre(-88) + .3) & (P[:, 1] > y_ventre(-88) - 1.0)]
        if len(b): pire["arriere"] = min(pire.get("arriere", 9), float((b[:, 2] - A_ARRIERE).min()))
        for c, n in ((1, "G"), (-1, "D")):
            I = np.linalg.inv(M["PORTE_" + n] @ m_porte(c, OUVERT_G if c > 0 else OUVERT_D))
            for xx, rr in ((PNEU["x_epaule"], 6.75), (PNEU["demi_largeur"], 5.6), (0, R_LIBRE)):
                Q = np.stack([np.full(181, c * xx), e[1] + rr * np.sin(al), e[2] + rr * np.cos(al)], 1); L = (I[:3, :3] @ Q.T).T + I[:3, 3]; m = (L[:, 2] < A_AVANT) & (L[:, 2] > A_ARRIERE) & (c * L[:, 0] > 0) & (c * L[:, 0] < x_charniere(-70))
                if m.any(): d = float((L[m, 1] - np.array([y_ventre(a) for a in L[m, 2]]) - EP_PORTE).min()); pire["porte " + n] = min(pire.get("porte " + n, 9), d) if d > -3 else pire.get("porte " + n, 9)
    print("jeux minimaux du pneu :", {k: round(v, 2) for k, v in pire.items()})
    for c in (-DETENTE, 0, ECRASEMENT): K, b1, b2 = _compas(c); print("compas, compression %5.2f : genou T (%.2f, %.2f), rotations %.1f et %.1f deg" % (c, *K, b1, b2))
    for b in (-28, -20, 0, 20, 28): M = etat(1, 0, b); L = M["LEVIER_DIRECTION"]; print("braquage %4d : levier de cloison %.1f deg" % (b, math.degrees(math.atan2(L[0, 2], L[0, 0]))))
