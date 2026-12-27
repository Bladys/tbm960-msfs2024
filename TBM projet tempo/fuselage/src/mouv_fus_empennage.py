# -*- coding: utf-8 -*-
"""Empennage : cotes des surfaces (dérive, plan horizontal), axes des gouvernes et cinématique. numpy seul, sans Blender.

Contours relevés sur cinq photos calées [M] ; profils NACA 63A012 à l'arrière plus plein (dérive) et 64A415 retourné (plan horizontal) [R], épaisseurs recalées sur les photos [M].
  x_derive(y, a)       demi-épaisseur de la dérive, de l'arête et de la direction, au point (y, a) du plan de symétrie
  y_plan(x, a, cote)   hauteur de la face du dessus (cote = 1) ou du dessous (-1) du plan horizontal et des profondeurs, moitié gauche
Sens : direction + = bord de fuite à droite ; profondeur + = bord de fuite vers le haut (à cabrer) ; tabs + = même sens que leur gouverne."""
import numpy as np
import cotes_fuselage as F
import surface_fuselage as S

# ------------------------------------------------------------------ profils (abscisses et ordonnées en % de la corde)
_X = [0, .5, .75, 1.25, 2.5, 5, 7.5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95, 100]
_T63 = [0, .973, 1.173, 1.492, 2.078, 2.895, 3.504, 3.994, 4.747, 5.287, 5.664, 5.901, 5.995, 5.957, 5.792, 5.517, 5.148, 4.700, 4.186, 3.621, 3.026, 2.426, 1.826, 1.225, .625, .025]
_T64 = [0, 1.193, 1.436, 1.815, 2.508, 3.477, 4.202, 4.799, 5.732, 6.423, 6.926, 7.270, 7.463, 7.487, 7.313, 6.978, 6.517, 5.956, 5.311, 4.600, 3.847, 3.084, 2.321, 1.558, .795, .032]
_M64 = [0, .281, .396, .603, 1.055, 1.803, 2.432, 2.981, 3.903, 4.651, 5.257, 5.742, 6.120, 6.394, 6.571, 6.651, 6.631, 6.508, 6.274, 5.913, 5.401, 4.673, 3.607, 2.452, 1.226, 0]
_q = np.sqrt(np.array(_X) / 100); _e63, _e64, _m64 = S.pchip(_q, _T63), S.pchip(_q, _T64), S.pchip(_q, _M64)
E63, E64, M64 = (lambda f: lambda s: f(np.sqrt(np.clip(s, 0, 1))) / 100)(_e63), (lambda f: lambda s: f(np.sqrt(np.clip(s, 0, 1))) / 100)(_e64), (lambda f: lambda s: f(np.sqrt(np.clip(s, 0, 1))) / 100)(_m64)

# ------------------------------------------------------------------ dérive et direction : lignes a = f(y) du plan x = 0 [M]
ba_derive = lambda y: -316.0 - 1.0626 * (np.asarray(y, float) - 53.2)                              # bord d'attaque droit (prolongé vers le bas sous l'arête dorsale)
bf_derive = lambda y: -400.2 + .4066 * (103.65 - np.asarray(y, float))                             # bord de fuite de la direction
fente = lambda y: np.where(np.asarray(y, float) < 30.4, -340.04 - 1.466 * (30.4 - np.asarray(y, float)), -361.6 - .70 * (np.asarray(y, float) - 61.2))      # lèvre arrière de la dérive ; coin au pied [M N14NX]
axe_dir = lambda y: -342.72 - .6764 * (np.asarray(y, float) - 31)                                  # axe de rotation de la direction
ligne_tab_dir = lambda y: -374.1 + .4829 * (55.75 - np.asarray(y, float))                          # bord avant du tab de direction
KX = .858                                         # épaisseur réelle / 63A012, au maximum [M]
KC, SC = .15, .61                                  # flancs plus pleins que le 63A012 jusqu'à la charnière, puis gouverne à flancs plats [M N2PD vu de derrière, photo redressée : lèvre gauche et flanc droit à .5 px près sur toute la hauteur, axe confirmé à .1 in]


def E63D(s):
    s = np.asarray(s, float); g = lambda t: E63(t) * (1 + KC * (lambda k: k * k * (3 - 2 * k))(np.clip((t - .35) / (SC - .35), 0, 1))); return np.where(s < SC, g(s), g(SC) * (1 - s) / (1 - SC))


BF_DIR = lambda y, a: .083 + .017 * (np.asarray(y, float) < 55.74) + .064 * np.clip((np.asarray(y, float) - .6 * np.clip(np.asarray(a, float) + 393.55, 0, 2.4) - 87.30) / .06, 0, 1)      # demi-épaisseur du bord de fuite, plat : gouverne 4 mm, tab 5 mm, coiffe du haut 7,5 mm [M vue arrière N2PD]


def x_derive(y, a):
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); l = ba_derive(y); c = l - bf_derive(y); s = np.clip((l - a) / c, 0, 1); return np.hypot(KX * c * E63D(s), BF_DIR(y, a) * s)


# ------------------------------------------------------------------ plan horizontal, moitié gauche : lois en x [M]
ba_plan = lambda x: -352.55 - .054 * np.asarray(x, float)                                          # bord d'attaque, a
bf_plan = lambda x: -399.5 + .1085 * np.asarray(x, float)                                          # bord de fuite, a [M cinq photos, à .3 in près ; cordes officielles 1,186 m au centre et 0,795 m au saumon]
yba_plan = lambda x: 21.17 + .1077 * np.asarray(x, float)                                          # bord d'attaque, y (dièdre : 6,15° au bord d'attaque, 6,5° à mi-épaisseur)
axe_prof = lambda x: -385.4 + .0608 * np.asarray(x, float)                                         # axe de rotation de la profondeur, a
levre_bas = lambda x: -381.85 + .0461 * np.asarray(x, float)                                        # lèvre arrière du plan fixe, dessous : juste devant le nez de la gouverne [M N2PD de profil et de derrière, RIAT, D-FBNV]
levre_haut = lambda x: -382.6 + .042 * np.asarray(x, float)                                         # la même, dessus [M 960 vu de dessus, guide Daher p. 6 : place entre le boudin et le bord de fuite, à .3 in près]
longeron = lambda x: -379.93 + .0395 * np.asarray(x, float)                                         # âme du longeron arrière du plan, 2 in devant la lèvre : la tôle du dessous la déborde [M vis, joint et trou vus sur N2PD de profil et de derrière, par triangulation]
ligne_tab_prof = lambda x: -393.19 + .0568 * np.asarray(x, float)                                  # bord avant du tab de profondeur [M RIAT vu de dessous, des deux côtés ; bouche du capot de bielles triangulée sur trois vues du N2PD, qui touche cette ligne ; N14NX]
CALAGE = lambda x: .0240 - .00017 * np.asarray(x, float)                                            # pente de la corde : le bord de fuite est plus bas
CAMBRE = lambda x: .215 + .00105 * np.asarray(x, float)                                             # cambrure (cz de calcul, retournée) : croît un peu vers le bout [M bord d'attaque sur N14NX et N2PD, bord de fuite sur la vue arrière N2PD]
KZ = .994                                                                                           # épaisseur du 64A415 modifié, calée sur la vue arrière N2PD, la vue de face Daher et quatre photos
KH = lambda x: 1 - .178 * np.clip(1 - np.asarray(x, float) / 89, 0, 1)                              # dessus aminci vers l'emplanture [M contour du dessus : N2PD de derrière, des deux côtés, et de profil ; pente du dessus sur la vue de face Daher] [E devant s = .5]


BF_HAUT, BF_BAS, BF_TAB = .035, .375, .265                                                          # bord de fuite plat des profondeurs : 10,5 mm, tab 7,5 mm, toute l'épaisseur vers le bas [M N2PD de derrière et de profil, RIAT ; N14NX : facette du dessous]


BAISSE = .20                                                                                        # derrière l'axe, la profondeur plonge un peu plus que le profil : bord de fuite .2 in plus bas [M N2PD de profil, N14NX, RIAT]


def y_plan(x, a, cote, tab=False):
    """hauteur de la surface : corde + cambrure (retournée) + épaisseur ; tab : le dessous du tab, plus mince à son bord de fuite."""
    x, a = np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float)); l = ba_plan(x); c = l - bf_plan(x); s = np.clip((l - a) / c, 0, 1); return yba_plan(x) - CALAGE(x) * (l - a) - CAMBRE(x) * M64(s) * c - BAISSE * np.clip((s - .70) / .30, 0, 1) ** 2 + cote * np.hypot(KZ * np.where(np.greater(cote, 0), KH(x), 1.0) * E64(s) * c, np.where(np.greater(cote, 0), BF_HAUT, BF_BAS - (BF_BAS - BF_TAB) * bool(tab) * np.clip(1 - (a - bf_plan(x)) / (ligne_tab_prof(x) - bf_plan(x)), 0, 1)) * s)


def milieu_plan(x, a): return .5 * (y_plan(x, a, 1) + y_plan(x, a, -1))
def demi_plan(x, a): return .5 * (y_plan(x, a, 1) - y_plan(x, a, -1))


# ------------------------------------------------------------------ axes : le sens A -> B donne une rotation positive dans le sens du manuel
_p = lambda x, a: np.array([x, float(milieu_plan(x, a)), float(a)])
AXE_DIR = (np.array([0, 29.0, float(axe_dir(29.0))]), np.array([0, 103.0, float(axe_dir(103.0))]))
AXE_PROF = {"G": (_p(3.0, axe_prof(3.0)), _p(97.0, axe_prof(97.0)))}
_xt = lambda y: -(float(x_derive(y, ligne_tab_dir(y) - .06)) - .045)                                # charnière à piano, au ras de la face droite [E]
AXE_TAB_DIR = (np.array([_xt(28.2), 28.2, float(ligne_tab_dir(28.2)) - .06]), np.array([_xt(55.7), 55.7, float(ligne_tab_dir(55.7)) - .06]))
axe_tab_prof = lambda x: ligne_tab_prof(x) - .18                                                    # axe à mi-épaisseur, un peu derrière la fente [E]
AXE_TAB_PROF = {"G": (_p(13.1, axe_tab_prof(13.1)), _p(66.1, axe_tab_prof(66.1)))}
_m = np.array([-1, 1, 1.0]); BIAIS_TAB = .04                                                        # biais des bouts du tab [M vue arrière N2PD]


def centre_tab(x):
    """(y, a) de l'axe du tab de profondeur gauche."""
    A, B = AXE_TAB_PROF["G"]; k = (np.asarray(x, float) - A[0]) / (B[0] - A[0]); return A[1] + k * (B[1] - A[1]), A[2] + k * (B[2] - A[2])


AXE_PROF["D"] = (AXE_PROF["G"][1] * _m, AXE_PROF["G"][0] * _m); AXE_TAB_PROF["D"] = (AXE_TAB_PROF["G"][1] * _m, AXE_TAB_PROF["G"][0] * _m)

# commande des tabs de profondeur : deux guignols triangulaires tenus sous le tab, poussés par deux biellettes noyées dans le carénage. (x, t, d) : t = distance en avant de la ligne du tab, d = profondeur sous la peau, gouvernes au neutre [M six photos calées ensemble : N14NX, F-HAHF, D-FBNV, N2PD de profil et de derrière, RIAT]. Direction : rien n'est visible dehors, seul un embout fixe se voit au pied du tab [P N14NX]
_b = lambda x, t, d: (x, float(y_plan(x, ligne_tab_prof(x) + t, -1, True)) - d, float(ligne_tab_prof(x) + t))
GUIGNOLS = [(43.14, 1), (41.45, -1)]; PIVOT_GUIGNOL = (-.90, .47)                                   # milieu de chaque plaque et côté de la tête de son boulon ; boulon des biellettes (t, d)
BIELLES_PROF = [(_b(x - .24 * s, 2.15, .80), _b(x - .24 * s, *PIVOT_GUIGNOL)) for x, s in GUIGNOLS]      # traverse du vérin [E], boulon du guignol [M]
GLISSE_PROF = np.subtract(_b(42.3, 2.15, .8), _b(42.3, .15, .8))      # la traverse coulisse dans cette direction, poussée par l'écrou du vérin

GROUPES = {"QUEUE_DIRECTION": dict(anim="direction", parent="FUSELAGE", origine=tuple(AXE_DIR[0])), "QUEUE_TAB_DIR": dict(anim="tab_dir", parent="QUEUE_DIRECTION", origine=tuple(AXE_TAB_DIR[0]))}
for _c, _s in (("G", 1), ("D", -1)):
    GROUPES["QUEUE_PROFONDEUR_" + _c] = dict(anim="profondeur", parent="FUSELAGE", origine=tuple(AXE_PROF[_c][0])); GROUPES["QUEUE_TAB_PROF_" + _c] = dict(anim="tab_prof", parent="QUEUE_PROFONDEUR_" + _c, origine=tuple(AXE_TAB_PROF[_c][0]))
    GROUPES["QUEUE_BIELLES_PROF_" + _c] = dict(anim="tab_prof", parent="QUEUE_PROFONDEUR_" + _c, origine=tuple(np.array(BIELLES_PROF[0][1]) * (_s, 1, 1)))


def _bielle(L, u, A, B, deg, s=1):
    """biellettes d'un tab tourné de deg : longueur constante, une rotule suit le tab, l'autre coulisse suivant u."""
    if abs(deg) < 1e-9: return np.eye(4)
    a, b = (np.mean([np.array(q[i], float) * (s, 1, 1) for q in L], axis=0) for i in (0, 1)); u = np.asarray(u, float) * (s, 1, 1); u = u / np.linalg.norm(u); b1 = F.rot(b, A, B, deg); w = b1 - a; k = float(w @ u); return F.vise(b, a, b1, a + u * (k + np.sqrt(k * k - w @ w + (b - a) @ (b - a))))


def pose(M, e):
    d, p, td, tp = (float(e[k]) for k in ("direction", "profondeur", "tab_dir", "tab_prof")); R = {"QUEUE_DIRECTION": F.matrice(*AXE_DIR, d)}; R["QUEUE_TAB_DIR"] = R["QUEUE_DIRECTION"] @ F.matrice(*AXE_TAB_DIR, td)
    for c, s in (("G", 1), ("D", -1)):
        m = R["QUEUE_PROFONDEUR_" + c] = F.matrice(*AXE_PROF[c], p); R["QUEUE_TAB_PROF_" + c] = m @ F.matrice(*AXE_TAB_PROF[c], tp); R["QUEUE_BIELLES_PROF_" + c] = m @ _bielle(BIELLES_PROF, GLISSE_PROF, *AXE_TAB_PROF[c], tp, s)
    return R


if __name__ == "__main__":
    for y in (31, 45, 61.2, 80, 93.7): print("dérive y %5.1f : BA %.2f fente %.2f axe %.2f BF %.2f ; demi-épaisseur à la fente %.2f, à l'axe %.2f" % (y, ba_derive(y), fente(y), axe_dir(y), bf_derive(y), x_derive(y, fente(y)), x_derive(y, axe_dir(y))))
    for x in (2, 12, 43, 64.7, 90, 98): print("plan x %5.1f : BA %.2f axe %.2f BF %.2f corde %.2f ; y %.2f / %.2f à l'axe (demi %.2f) ; tab %.2f demi %.2f" % (x, ba_plan(x), axe_prof(x), bf_plan(x), ba_plan(x) - bf_plan(x), y_plan(x, axe_prof(x), 1), y_plan(x, axe_prof(x), -1), demi_plan(x, axe_prof(x)), ligne_tab_prof(x), demi_plan(x, axe_tab_prof(x))))
    M = pose({}, dict(direction=20, profondeur=20, tab_dir=0, tab_prof=0)); print("direction +20 : BF", np.round(F.applique(M["QUEUE_DIRECTION"], [(0, 60, -383)]), 1), " profondeur +20 : BF gauche", np.round(F.applique(M["QUEUE_PROFONDEUR_G"], [(50, 25, -394)]), 1), "droite", np.round(F.applique(M["QUEUE_PROFONDEUR_D"], [(-50, 25, -394)]), 1))
