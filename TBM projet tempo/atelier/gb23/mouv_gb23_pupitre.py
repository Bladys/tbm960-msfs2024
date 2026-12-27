# -*- coding: utf-8 -*-
"""Mouvements du module « pupitre » : arrêt d'urgence, boutons lumineux, RESET, clé du démarreur, quatre aiguilles ; et table unique des places, lue aussi par dessins_gb23_pupitre.py et pieces_gb23_pupitre.py. numpy seul, sans Blender.

Longueurs en MILLIMÈTRES dans le repère de la face des commandes (u vers la droite de l'opérateur, v en montant la pente, d hors de la face) ; les points rendus sont en pouces, repère du chariot.
Loi des aiguilles : angle = -45° + 90° x t, compté dans le sens des aiguilles d'une montre depuis la verticale de la face ; t = (valeur - début) / (fin - début) de l'échelle."""
import math
import numpy as np
import cotes_gb23 as G

N, N_B, N_H = G.N_FACE, np.array([-1.0, 0.0, 0.0]), np.array([0.0, 1.0, 0.0])      # normales sortantes : face des commandes, bandeau vertical, dessus du caisson

# ------------------------------------------------------------------ mise en page de la face (mesurée sur la planche du modèle fourni, ramenée aux 291 x 248 mm de la face)
LIGNES = dict(u=(14.2, 276.8), v=(12.1, 236.1), u_mil=143.4, v_mil=112.9, u_bas=(90.0, 194.7))      # filets blancs : cadre, séparations
VOYANTS_P = dict(u=29.6, v=(147.8, 137.7, 128.0))                                 # PROTECTION : VOLTAGE, FREQUENCY, OVERLOAD

# ------------------------------------------------------------------ quatre cadrans à aiguille, carrés de 56 mm (sur le modèle fourni 60 x 51 : la texture y est étirée)
COTE, FENETRE = 56.0, 49.0                                                        # côté du boîtier, côté de l'étiquette du cadran
D_FOND, D_CADRE = 5.0, 9.0                                                        # hauteur du fond blanc et du bord du cadre hors de la face : cadran creusé de 4 mm
PIVOT, R_ECHELLE, DEMI = (0.0, -9.5), 25.0, 45.0                                  # pivot depuis le centre du cadran, rayon extérieur des graduations, demi-balayage en degrés
_eu, _ev = (LIGNES["u"][1] - LIGNES["u_mil"] - 2 * COTE) / 3, (LIGNES["v"][1] - LIGNES["v_mil"] - 2 * COTE) / 3
_U = [LIGNES["u_mil"] + _eu + COTE / 2, LIGNES["u"][1] - _eu - COTE / 2]; _V = [LIGNES["v"][1] - _ev - COTE / 2, LIGNES["v_mil"] + _ev + COTE / 2]
CADRANS = {
    "VDC": dict(c=(_U[0], _V[0]), cle="v_dc", echelle=(0.0, 36.0), grand=6.0, petits=6, lettre="V", legende="DC VOLTS", vert=(27.0, 29.0), rouge=(30.0, 36.0)),
    "ADC": dict(c=(_U[1], _V[0]), cle="a_dc", echelle=(0.0, 150.0), grand=25.0, petits=5, lettre="A", legende="DC AMPS", vert=None, rouge=(125.0, 150.0)),
    "VAC": dict(c=(_U[0], _V[1]), cle="v_ac", echelle=(0.0, 150.0), grand=25.0, petits=5, lettre="V", legende="AC VOLTS", vert=(112.0, 118.0), rouge=(125.0, 150.0)),
    "HZ": dict(c=(_U[1], _V[1]), cle="hz", echelle=(340.0, 460.0), grand=20.0, petits=5, lettre="Hz", legende="FREQUENCY", vert=(390.0, 410.0), rouge=(440.0, 460.0)),
}


def part(nom, valeur): a, b = CADRANS[nom]["echelle"]; return (valeur - a) / (b - a)      # valeur lue -> commande de 0 à 1
def angle(t): return -DEMI + 2 * DEMI * t                                        # degrés, sens horaire pour l'opérateur, depuis la verticale
def direction(t): a = math.radians(angle(t)); return np.array([math.sin(a), math.cos(a)])      # (u, v) du rayon de l'échelle pour la commande t
def pivot(nom): c = CADRANS[nom]["c"]; return c[0] + PIVOT[0], c[1] + PIVOT[1]


# ------------------------------------------------------------------ bandeau noir vertical (a, h) : clé, prise auxiliaire, compteur d'heures, disjoncteur, de gauche à droite pour l'opérateur
BANDEAU = dict(a=G.FACE_A, h=(G.PUPITRE["h_bas"] + 3.0, G.FACE_BAS[1] - 4.0))     # plaque du bandeau
PRISE_AUX, DISJONCTEUR = dict(a=-88.0, h=G.CLE["h"], c=40.0), dict(a=34.0, h=G.CLE["h"], l=36.0, hh=41.0)      # [E] : la photo montre un disque rond vers a = -91

# ------------------------------------------------------------------ étiquettes : largeur et hauteur (mm), points par millimètre ; lues par les dessins et par la pose
MARGE = 2.5                                                                       # la sérigraphie s'arrête avant l'arrondi des coins de la plaque
TAILLES = {"gb23_face": (G.L_FACE - 2 * MARGE, G.H_FACE - 2 * MARGE, 7.0), **{"gb23_cadran_" + k.lower(): (FENETRE, FENETRE, 12.0) for k in CADRANS}, "gb23_pup_bandeau": (283.0, 64.0, 7.0), "gb23_horametre": (27.0, 3.7, 20.0),
           "gb23_pup_arret": (75.0, 75.0, 8.0), "gb23_pup_fleches": (28.0, 28.0, 9.0), "gb23_pup_plaque": (110.0, 52.0, 10.0)}


# ------------------------------------------------------------------ commandes
COURSE_BOUTON, COURSE_RESET, COURSE_ARRET, TOUR_ARRET, TOUR_CLE = 3.0, 2.5, 6.0, 25.0, 90.0      # mm et degrés ; clé : OFF à 0, ON à 45°, START à 90° (commande 0, .5, 1) ; course de RESET [E]
P_ARRET = G.pt(G.ARRET["x"], G.ARRET["h"], G.ARRET["a"]); P_CLE = G.pt(G.FACE_BAS[0], G.CLE["h"], G.CLE["a"])
P_DC, P_AC, P_RESET = (G.face(q["u"], q["v"]) for q in (G.BOUTON_DC, G.BOUTON_AC, G.BOUTON_RESET)); P_AIG = {k: G.face(*pivot(k)) for k in CADRANS}
_g = lambda anim, p, parent="CHARIOT": dict(anim=anim, parent=parent, origine=tuple(float(q) for q in p))
GROUPES = {"ARRET_URGENCE": _g("arret", P_ARRET), "BOUTON_DC": _g("dc", P_DC), "BOUTON_AC": _g("ac", P_AC), "BOUTON_RESET": _g("reset", P_RESET), "CLE": _g("cle", P_CLE),
           "VOYANT_DC": _g(None, P_DC, "BOUTON_DC"), "VOYANT_AC": _g(None, P_AC, "BOUTON_AC"), **{"AIGUILLE_" + k: _g(q["cle"], P_AIG[k]) for k, q in CADRANS.items()}}


def arret(t):
    """(enfoncement en mm, rotation en degrés) : il descend tout droit ; au retour (de 1 vers 0) la tête tourne d'abord de 25°, puis remonte en revenant"""
    k = min(max((t - .5) / .5, 0.0), 1.0); return COURSE_ARRET * G.lisse(t, 0.0, .75), TOUR_ARRET * math.sin(math.pi * k) ** 2


def pose(M, e):
    """tours dans le sens des aiguilles d'une montre pour l'opérateur (négatifs autour de la normale sortante) ; tout est à l'identité au repos"""
    C = M["CHARIOT"]; z, r = arret(e["arret"]); dc, ac = (C @ G.tra(-N * COURSE_BOUTON / G.IN * e[k]) for k in ("dc", "ac"))
    R = {"ARRET_URGENCE": C @ G.tra(-N_H * z / G.IN) @ G.matrice(P_ARRET, P_ARRET + N_H, -r), "BOUTON_DC": dc, "BOUTON_AC": ac, "VOYANT_DC": dc, "VOYANT_AC": ac,
         "BOUTON_RESET": C @ G.tra(-N * COURSE_RESET / G.IN * e["reset"]), "CLE": C @ G.matrice(P_CLE, P_CLE + N_B, -TOUR_CLE * e["cle"])}
    R.update({"AIGUILLE_" + k: C @ G.matrice(P_AIG[k], P_AIG[k] + N, -2 * DEMI * e[q["cle"]]) for k, q in CADRANS.items()}); return R


if __name__ == "__main__":
    print({k: np.round(v["origine"], 2).tolist() for k, v in GROUPES.items()}); print("cadrans, centres (u, v) en mm :", {k: np.round(q["c"], 1).tolist() for k, q in CADRANS.items()})
    for k, x in (("VDC", 28.5), ("ADC", 52.5), ("VAC", 115.0), ("HZ", 400.0)): print(k, x, "-> commande %.3f, angle %.1f deg" % (part(k, x), angle(part(k, x))))
    Z = {"CHARIOT": np.eye(4)}; CL = dict.fromkeys("arret dc ac reset cle v_dc a_dc v_ac hz".split(), 0.0)      # l'aiguille posée au repos doit suivre direction(t)
    for k, q in CADRANS.items():
        p = np.array(pivot(k)); A = G.face(*(p + 22.5 * direction(0.0)))
        for t in (0.0, .5, 1.0):
            X = G.applique(pose(Z, {**CL, q["cle"]: t})["AIGUILLE_" + k], A) - P_AIG[k]; uv = np.array([X @ G.U_FACE, X @ G.V_FACE]) * G.IN; assert np.abs(uv - 22.5 * direction(t)).max() < 1e-6, (k, t, uv)
    print("aiguilles : pointe sur la graduation a 0, .5 et 1 pour les quatre cadrans")
