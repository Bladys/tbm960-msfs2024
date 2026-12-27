# -*- coding: utf-8 -*-
"""Mouvements du module « cable » du groupe Guinault GB2/3 : fiche MS25488 et câble 28 V suspendu, à plusieurs os. numpy seul, sans Blender.

Une seule commande, `cable` : 0 = fiche dans son logement, une boucle en U pend sous la face arrière ; 1 = fiche enfoncée dans la prise de l'avion, câble suspendu.
Les formes viennent d'un calcul d'équilibre (tige élastique lourde, programmes d'essai travail/gb23/cable : etats.py, formes101.py, ajuste.py ; câbles lovés : rouleau.py, alternatif.py), rangées dans mouv_gb23_cable.npz : une forme par image de l'animation.
La pose de liaison (`repos`) est la forme branchée ; à cable = 0 les os sont donc loin de leur repos, et l'outil mouvement.py affiche un écart : c'est voulu.

Repère de la fiche : origine au centre de la face avant, X vers la douille négative, Y épaisseur (les repères − + + sont sur la face +Y), Z vers le câble."""
import os
import numpy as np
import cotes_gb23 as G

# ------------------------------------------------------------------ cotes de la fiche, en pouces
LF = 12.50                                                                       # face avant -> fin du deuxième anneau jaune : au-delà, le câble est souple
CORPS = dict(nez=(1.493, .656, 4.30), tete=(1.75, .80, 5.90), epaule=6.95, poignee=(1.10, .80, 8.75), collet=(1.22, .92, 9.05), manchon=(.93, .74, 11.20), bagues=((11.26, 11.66), (11.98, 12.38)))      # demi-largeur, demi-épaisseur, abscisse de fin
MAIN = 4.60                                                                      # point tenu à la main, depuis la face avant
ENFONCEE = -1.60                                                                 # face avant en fin de course, sur l'axe sortant ; 0 = embouchure de la prise (même réglage que l'ancien groupe : le blindage de l'avion a 1,6 in de fond)
D_BROCHES, D_PRESENTEE = ENFONCEE + G.COURSE_FICHE, 150.0 / G.IN                 # début de la course droite (cable = 0,82) ; fiche présentée dans l'axe (0,72)
NEZ_H, FICHE_A = 729.0, -660.0                                                   # fiche rangée : hauteur du nez et place de son axe en a, en mm

Z = np.asarray(G.Z_PRISE, float); X_PRISE = np.array([.086064, .600468, .795004]); X_PRISE = X_PRISE - (X_PRISE @ Z) * Z; X_PRISE /= np.linalg.norm(X_PRISE)      # vers la grosse broche négative, ancien réglage converti par G.DEPUIS_AVION
R_PRISE = np.stack([X_PRISE, np.cross(Z, X_PRISE), Z], 1)
R_LOGE = np.array([[-1.0, 0, 0], [0, 0, -1.0], [0, -1.0, 0]])                     # fiche debout, nez en haut, repères tournés vers l'arrière


def _quat(R):
    q = np.empty(4); t = np.trace(R); i = int(np.argmax([t, R[0, 0], R[1, 1], R[2, 2]]))
    if i == 0: q[:] = 1 + t, R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]
    else: a = i - 1; b, c = (a + 1) % 3, (a + 2) % 3; q[0] = R[c, b] - R[b, c]; q[1 + a] = 1 + R[a, a] - R[b, b] - R[c, c]; q[1 + b] = R[b, a] + R[a, b]; q[1 + c] = R[c, a] + R[a, c]
    return q / np.linalg.norm(q)


def _mats(q):
    """matrices de rotation d'un tableau de quaternions (..., 4), w en tête"""
    q = np.asarray(q, float); q = q / np.linalg.norm(q, axis=-1, keepdims=True); w, x, y, z = np.moveaxis(q, -1, 0)
    return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y), 2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x), 2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], -1).reshape(q.shape[:-1] + (3, 3))


def _hermite(t, p0, p1, m0, m1): return (2 * t ** 3 - 3 * t * t + 1) * p0 + (t ** 3 - 2 * t * t + t) * m0 + (3 * t * t - 2 * t ** 3) * p1 + (t ** 3 - t * t) * m1


_q0, _q1 = _quat(R_LOGE), _quat(R_PRISE); _q1 = _q1 if _q0 @ _q1 > 0 else -_q1; _o = float(np.arccos(min(1.0, _q0 @ _q1)))
MAIN_LOGE = G.pt(G.LOGE["x"], NEZ_H, FICHE_A) - np.array([0, MAIN, 0])
_dans_axe = lambda d: G.PRISE + (d + MAIN) * Z
# trajet du point tenu à la main : (cable, place, vitesse par unité de cable) ; le loquet s'ouvre, la fiche se décolle du dos du logement (2,8 mm), monte tout droit entre les lèvres, puis recule à hauteur de hanche et se présente dans l'axe de la prise
TRAJET = [(0.0, MAIN_LOGE, np.zeros(3)), (.020, MAIN_LOGE, np.zeros(3)), (.044, MAIN_LOGE + [0, .55, -.11], np.array([0, 42.0, 0])), (.090, MAIN_LOGE + [0, 3.4, -.15], np.array([0, 62.0, -2.4])), (.15, MAIN_LOGE + [.1, 6.7, -5.0], np.array([2.0, 34.0, -128.0])),
          (.42, np.array([7.0, 33.2, -76.0]), np.array([1.5, -7.0, -188.0])), (.72, _dans_axe(D_PRESENTEE), -46.0 * Z), (.82, _dans_axe(D_BROCHES), -27.0 * Z), (1.0, _dans_axe(ENFONCEE), 0 * Z)]


def fiche(v):
    """matrice absolue (repère du chariot) de la fiche : colonnes X, Y, Z et centre de la face avant"""
    v = min(max(float(v), 0.0), 1.0); k = G.lisse(v, .07, .69); R = _mats(np.sin((1 - k) * _o) / np.sin(_o) * _q0 + np.sin(k * _o) / np.sin(_o) * _q1); i = max(j for j in range(len(TRAJET) - 1) if TRAJET[j][0] <= v)
    (a, p0, m0), (b, p1, m1) = TRAJET[i], TRAJET[i + 1]; C = _hermite((v - a) / (b - a), p0, p1, m0 * (b - a), m1 * (b - a)); M = np.eye(4); M[:3, :3] = R; M[:3, 3] = C - MAIN * R[:, 2]; return M


FICHE_REPOS = fiche(0.0); _FI = np.linalg.inv(FICHE_REPOS)

# ------------------------------------------------------------------ câble : formes calculées
_D = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mouv_gb23_cable.npz")); _x, _q = _D["x"].astype(float), _D["q"].astype(float); N_ETATS, N_OS = len(_x), _x.shape[1]
S_OS = _D["s_os"]                                                                # abscisse matérielle de chaque os, comptée depuis la fin rigide de la fiche, en pouces : os 0 au fond du passe-câble, dernier os sur la fiche
S_ANNEAUX, ANNEAUX, TANGENTES = _D["s_anneaux"], _D["anneaux"], _D["tangentes"]  # anneaux du maillage dans la forme branchée : abscisse, centre, direction (de la fiche vers le trou) ; leur place par rapport aux os supprime les bosses du mélange à deux os
GUIDE, FOND = float(_D["guide"]), float(_D["fond"])                              # longueur guidée hors de la tôle ; profondeur, derrière la tôle, où attendent les os non sortis
POIDS_SOL = _D["poids_sol"]                                                      # chariot monté, descendu ou penché, fiche branchée : part (0 au trou, 1 à la fiche) du déplacement de la prise, vue du chariot, à donner à chaque os pour que le câble reste branché ; calcul : pente.py
LONGUEUR = _D["longueur"]                                                        # longueur souple hors de la tôle (de la bouche à la fin du deuxième anneau jaune) à chaque image
R_CABLE = G.D_CABLE / 2


ROULEAU = {k: _D[k].astype(float) for k in ("rouleau_a", "rouleau_u", "rouleau_x", "arche_1", "arche_2")}      # brins du grand bac, en pouces : a = arrivée du courant, deux tours au fond, montée ; u = boucle entre les deux arches ; x = descente vers le passe-câble ; arches mobiles
ABAISSE = 28.0 / G.IN                                                             # arches du dessus posées plus bas que dans le calcul (rouleau.py) : comme sur la photo, elles dépassent à peine du bord. Les jambes glissent sur les montées fixes ; place vérifiée par le calcul jusqu'à 40 mm d'enfoncement
for _k in ("arche_1", "arche_2"): ROULEAU[_k] = ROULEAU[_k] - np.array([0, ABAISSE, 0])
ALTERNATIF, ALT_RACCORD, ALT_FICHE = (_D[k].astype(float) for k in ("alternatif", "alt_raccord", "alt_fiche"))      # câble alternatif du bac gauche (fixe), sortie de son raccord coudé, centre de la face de sa fiche ; calcul : alternatif.py


def dehors(v): return float(np.interp(v, np.linspace(0, 1, N_ETATS), LONGUEUR))


def poses(v):
    """repères des os (repère du chariot) : colonne Z de la fiche vers le trou ; le dernier os est rigoureusement solidaire de la fiche"""
    v = min(max(float(v), 0.0), 1.0); t = v * (N_ETATS - 1); i = min(int(t + 1e-9), N_ETATS - 2); f = min(max(t - i, 0.0), 1.0); f = 0.0 if f < 1e-9 else 1.0 if f > 1 - 1e-9 else f; M = np.tile(np.eye(4), (N_OS, 1, 1)); M[:, :3, 3] = _x[i] * (1 - f) + _x[i + 1] * f; M[:, :3, :3] = _mats(_q[i] * (1 - f) + _q[i + 1] * f); F = fiche(v); M[-1] = F; M[-1, :3, 3] = F[:3, 3] + LF * F[:3, 2]; return M


OS_ANNEAUX = _D["os_anneaux"]                                                    # pour chaque anneau du maillage : rang de l'os + poids de l'os suivant


def abscisse(P, s):
    """abscisse d'os des sommets : celle de leur anneau, la même pour tout l'anneau. Avec des poids simplement proportionnels à la distance, le mélange à deux os plierait le câble presque entièrement sur un anneau sur trois ; ceux-ci (1/3, 1/2, 2/3 au lieu de 1/6, 1/2, 5/6) étalent le virage également"""
    P = np.asarray(P, float); k = ((P[:, None] - ANNEAUX[None]) ** 2).sum(2).argmin(1); d = ((P - ANNEAUX[k]) * TANGENTES[k]).sum(1)
    return np.where(np.abs(d) < .1, OS_ANNEAUX[k], np.interp(S_ANNEAUX[k] + d, S_ANNEAUX[::-1], OS_ANNEAUX[::-1]))      # entre deux anneaux (maillage simplifié pour les niveaux de détail) : interpolée


CHAINES = {"CABLE": dict(cle="cable", parent="CHARIOT", niveaux=5, repos=poses(1.0), poses=poses, abscisse=abscisse)}

# ------------------------------------------------------------------ rouleau : les arches du dessus s'enfoncent quand le câble sort
ENFONCEMENT = 40.0 / G.IN - ABAISSE
def enfonce(v): return ENFONCEMENT * float(np.clip((dehors(v) - LONGUEUR[0]) / (LONGUEUR[-1] - LONGUEUR[0]), 0, 1))


# ------------------------------------------------------------------ loquet du logement : une barrette pivote d'un quart de tour avant que la fiche ne sorte
LOQUET = np.array([G.LOGE["x"] - 44.5, 594.0, G.SORTIE["a"] - 55.0]) / G.IN      # axe de la barrette, sur la lèvre droite du logement (vu de derrière) ; fermée, elle barre la tête de la fiche jusqu'à l'autre lèvre
def loquet(v): return -96.0 * G.lisse(v, 0.0, .035)                               # degrés autour de l'axe a : elle retombe et pend le long de la lèvre


GROUPES = {"FICHE": dict(anim="cable", parent="CHARIOT", origine=tuple(float(q) for q in MAIN_LOGE)), "ROULEAU": dict(anim="cable", parent="CHARIOT", origine=tuple(float(q) for q in G.pt(0, 700.0, -457.0))), "LOQUET_FICHE": dict(anim="cable", parent="CHARIOT", origine=tuple(float(q) for q in LOQUET))}


def pose(M, e):
    v = e["cable"]; B = M["CHARIOT"]; return {"FICHE": B if v <= 0 else B @ fiche(v) @ _FI, "ROULEAU": B @ G.tra((0, -enfonce(v), 0)), "LOQUET_FICHE": B @ G.matrice(LOQUET, LOQUET + [0, 0, 1.0], loquet(v))}
