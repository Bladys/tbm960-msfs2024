# -*- coding: utf-8 -*-
"""Mouvement des groupes du module « gauchissement » (aile gauche, repere H en pouces) : chaine du spoiler, chaine du bout d'aile, tiges du compensateur.
numpy seul : lu par pieces_aile_gauchissement.py (Blender) et par les controles (hors Blender).

Chaine du spoiler (figure 7.4.2 C et photo de la vraie piece 2148706, redressees dans le plan du longeron) : l'angle du spoiler (cotes_aile.loi_spoiler) donne le boulon Q de sa ferrure ; la grande biellette L-Q, de longueur fixe,
donne l'angle du renvoi autour de P ; la petite biellette S-T, de longueur fixe, donne l'angle des deux tambours autour de O. Toutes les longueurs sont constantes : voir controle().
Chaine du bout d'aile (figure 7.4.2 D) : le guignol de l'aileron pousse la bielle H-A, qui tourne le renvoi autour de R, qui tire la biellette en I B-K du levier fendu ; le levier et le tambour tournent ensemble autour de D.
Compensateur (figure 7.4.4 B) : les deux tiges coulissent dans leurs verins ; elles suivent le guignol du compensateur."""
import math
import numpy as np
import cotes_aile as G

RAD = math.pi / 180
mm = lambda v: v / 25.4
P3 = lambda *q: np.array(q, float)
norme = lambda v: np.asarray(v, float) / np.linalg.norm(v)


def mat(o, x, y, z):
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, z, o; return M


def tourne(c, axe, deg):
    """rotation autour de l'axe (c, axe)"""
    return G.matrice(np.asarray(c, float), np.asarray(c, float) + np.asarray(axe, float), deg)


def cercles(c0, r0, c1, r1, cote):
    """point commun a deux cercles du plan ; cote = +1 ou -1 : a gauche ou a droite de c0 -> c1"""
    c0, c1 = np.asarray(c0, float), np.asarray(c1, float); d = c1 - c0; l = float(np.linalg.norm(d)); a = (r0 * r0 - r1 * r1 + l * l) / (2 * l); h2 = r0 * r0 - a * a
    if h2 < 0: raise ValueError("chaine trop courte : %.4f" % h2)
    e = d / l; return c0 + a * e + cote * math.sqrt(h2) * np.array([-e[1], e[0]])


angle = lambda v: math.degrees(math.atan2(v[1], v[0]))

# ================================================================== 1. commande du spoiler ; repere local (mm) : u vers le bout d'aile le long du longeron, v vers le haut, z vers l'arriere depuis la face arriere de l'ame
_W = norme((-.03995, 0, 1)); _U = norme((1, .10653, .03995)); _V = np.cross(_W, _U)                 # avant, bout d'aile, haut
X_TAMBOURS = G.X_SPOILER_COMMANDE - 5.85                                            # axe des tambours, regle sur la ferrure commandee : la noix du renvoi tombe sous elle au milieu de sa course [E]
O_CMD = P3(X_TAMBOURS, G.y_haut(X_TAMBOURS, -164.0) - 2.64, G.LONGERON_AR(X_TAMBOURS))


def cmd(u, v, z=0.0):
    """point (mm) du repere de la commande -> H"""
    u, v, z = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float), np.asarray(z, float)); return O_CMD + mm(u[..., None] * _U + v[..., None] * _V - z[..., None] * _W)


def vers_cmd(P):
    """H -> (u, v, z) en mm"""
    d = (np.asarray(P, float) - O_CMD) * 25.4; return np.stack([d @ _U, d @ _V, -(d @ _W)], -1)


M_CMD = mat(O_CMD, _U, _V, _W)                                                      # repere de la commande, en pouces : Z local vers l'AVANT (vue de face de la photo)
P_RENVOI = np.array([101.0, 2.0])                                                   # pivot du renvoi (mm) [M] photo
BRAS_L, BRAS_S, OUVRE = 61.0, 57.6, 55.8                                            # grand bras, petit bras (mm), angle entre eux (deg) [M] photo
R_T, L_ST = 40.0, 103.0                                                             # tourillon de la petite biellette sur le tambour arriere, longueur de la petite biellette (mm) [E], accordes a la photo et au dessin
Z_L = 84.0                                                                          # profondeur du boulon bas de la grande biellette (mm derriere l'ame) [M] dessin
BIELLETTE = 67.0                                                                    # grande biellette, entre axes (mm) [M] dessin
_axs = lambda x: G.SPOILER_I + (x - G.SPOILER_I[0]) / (G.SPOILER_E[0] - G.SPOILER_I[0]) * (G.SPOILER_E - G.SPOILER_I)
AXE_CMD, AXE_APPUI = _axs(G.X_SPOILER_COMMANDE), _axs(G.X_SPOILER_APPUI)            # axe du spoiler au droit des deux ferrures
AXE_SPOILER = norme(G.SPOILER_E - G.SPOILER_I)
Q0 = AXE_CMD + mm(P3(0, -17.9, -42.9)); Q0 = Q0 - ((Q0 - AXE_CMD) @ AXE_SPOILER) * AXE_SPOILER      # boulon de la biellette sur la ferrure du spoiler, au repos ; 46,5 mm de bras [M] dessin


def chaine_spoiler(deg):
    """angle du spoiler au-dessus du neutre -> tous les points de la chaine : Q en H, le reste en mm dans le repere de la commande"""
    Q = G.applique(G.tourne_spoiler(deg), Q0); q = vers_cmd(Q); r = math.sqrt(BIELLETTE ** 2 - (q[2] - Z_L) ** 2)
    L = cercles(P_RENVOI, BRAS_L, q[:2], r, -1); b = angle(L - P_RENVOI); S = P_RENVOI + BRAS_S * np.array([math.cos((b - OUVRE) * RAD), math.sin((b - OUVRE) * RAD)]); T = cercles((0, 0), R_T, S, L_ST, -1)
    return dict(Q=Q, q=q, L=L, S=S, T=T, renvoi=b, tambour=angle(T))


C0 = chaine_spoiler(0.0)
Q_H, L_H, S_H, T_H = C0["Q"], cmd(*C0["L"], Z_L), C0["S"], C0["T"]


def _biellette(c):
    """repere de la grande biellette : origine L, Z vers Q, X le long du boulon transversal de la noix (dans le plan u-v, donc perpendiculaire a l'axe de la noix)"""
    L = cmd(*c["L"], Z_L); z = norme(c["Q"] - L); x = norme(np.cross(_W, z)); x = x if x @ _U > 0 else -x; return mat(L, x, np.cross(z, x), z)


def _noix(c):
    """repere de la noix : axe Z vers l'arriere, X comme le boulon transversal"""
    M = _biellette(c); z = -_W; x = M[:3, 0]; return mat(cmd(*c["L"], Z_L), x, np.cross(z, x), z)


def _maillon(c):
    e = norme(c["S"] - c["T"]); x = e[0] * _U + e[1] * _V; return mat(cmd(*c["T"], 0), x, np.cross(_W, x), _W)


REPERES = dict(COMMANDE_BIELLETTE=_biellette(C0), COMMANDE_NOIX=_noix(C0), COMMANDE_MAILLON=_maillon(C0))
_I = {k: np.linalg.inv(m) for k, m in REPERES.items()}

# ================================================================== 2. commande du bout d'aile
AX_AIL = norme(G.AILERON_E - G.AILERON_I)                                           # axe de l'aileron
_av = norme(P3(0, 0, 1) - AX_AIL[2] * AX_AIL); _ha = np.cross(_av, AX_AIL)          # avant et haut du plan perpendiculaire a l'axe
X_GUIGNOL = 240.02                                                                  # plan de la bielle poussante [E]
_c = G.axe_aileron(X_GUIGNOL)
HB0 = _c + mm(22.0) * _ha - mm(9.0) * _av                                           # boulon de la bielle sur le guignol, AU-DESSUS de l'axe [M] dessin (31 et 17 mm), ramene a 23,8 mm de bras pour tenir dans la niche de la nervure de fermeture [E]
R_PIV = P3(238.30, 1.60, -155.0)                                                    # pivot du renvoi [M] dessin recale : +-2,5 in
BR_A, BR_B = mm(43.0), mm(92.0)                                                     # petit bras (vers le bout d'aile), grand bras (vers l'arriere, un peu vers l'interieur) [M] dessin (43 et 119 mm), le grand raccourci pour rester devant le longeron [E]
PSI0_A, OUVRE_R = -9.4, -103.9                                                      # orientation du petit bras au neutre (deg, dans le plan x-a : 0 = bout d'aile, 90 = avant) ; angle du petit au grand bras [M] dessin
D_TAMB = P3(233.5, 2.0, float(G.LONGERON_AR(233.5)))                                # axe du tambour, avant-arriere, sur la face arriere de l'ame
LEVIER = mm(42.0)                                                                   # levier fendu, vers le bas [M] dessin
_dir = lambda t: P3(math.cos(t * RAD), 0, math.sin(t * RAD))                        # direction horizontale du renvoi
_A0 = R_PIV + BR_A * _dir(PSI0_A)
TIGE = float(np.linalg.norm(HB0 - _A0))                                             # bielle poussante, longueur fixe


def _pt_renvoi(psi): return R_PIV + BR_A * _dir(psi), R_PIV + BR_B * _dir(psi + OUVRE_R)


def _resout(f, a, b, n=60):
    """racine de f entre a et b (dichotomie)"""
    fa, fb = f(a), f(b)
    if fa * fb > 0: raise ValueError("pas de solution : %.3f %.3f" % (fa, fb))
    for _ in range(n):
        m = .5 * (a + b); fm = f(m)
        if fa * fm <= 0: b = m
        else: a, fa = m, fm
    return .5 * (a + b)


_Wt = _W                                                                            # axe du tambour : perpendiculaire a l'ame


def _pt_levier(om):
    """boulon bas du levier quand le tambour a tourne de om"""
    return G.applique(tourne(D_TAMB, _Wt, om), K0)


K0 = D_TAMB + mm(20.0) * _Wt - LEVIER * _V                                          # boulon de la biellette en I sur le levier, devant l'ame
BIELLE_I = float(np.linalg.norm(K0 - _pt_renvoi(PSI0_A)[1]))


def chaine_bout(al):
    """angle de l'aileron -> guignol, renvoi, levier"""
    H = G.applique(G.tourne_aileron(al), HB0); psi = _resout(lambda p: float(np.linalg.norm(H - _pt_renvoi(p)[0])) - TIGE, PSI0_A - 48, PSI0_A + 48); A, B = _pt_renvoi(psi); om = _resout(lambda o: float(np.linalg.norm(B - _pt_levier(o))) - BIELLE_I, -75, 75); return dict(H=H, A=A, B=B, K=_pt_levier(om), psi=psi, om=om)


E0 = chaine_bout(0.0)


def _repere_tige(A, H, x=(1, 0, 0)):
    z = norme(np.asarray(H) - A); x = np.asarray(x, float); x = norme(x - (x @ z) * z); return mat(A, x, np.cross(z, x), z)


REPERES.update(COMMANDE_POUSSOIR=_repere_tige(E0["A"], E0["H"], (0, 1, 0)), COMMANDE_BIELLE_I=_repere_tige(E0["K"], E0["B"], (0, 0, 1))); _I.update({k: np.linalg.inv(REPERES[k]) for k in ("COMMANDE_POUSSOIR", "COMMANDE_BIELLE_I")})

# ================================================================== 3. tiges du compensateur (aile gauche) : le bout arriere suit le guignol, le bout avant coulisse dans le verin
DX_TAB = .40      # commande du compensateur decalee de 10 mm vers le bout : table des points (700A, 850, 900) a +-10 mm, N2PD donne +25 mm
X_TIGES = (203.50 + DX_TAB, 202.70 + DX_TAB)                                                          # deux parois du guignol, ecartees de 20 mm [M]
A_VERIN = -169.35                                                                   # ou les tiges entrent dans les verins [M]


def boulon_tab(x):
    """boulon jaune d'or, 15 mm sous la peau : 14,5 mesures [M], un demi-millimetre de plus pour que la tige passe sous le bord avant du compensateur a +14 deg"""
    a = -178.40; return P3(x, G.y_bas(x, a) - mm(15.0), a)


BOULONS = [boulon_tab(x) for x in X_TIGES]
GUIDES = [P3(x, G.y_bas(x, A_VERIN) + 1.65, A_VERIN) for x in X_TIGES]               # point fixe de la tige dans le verin : 42 mm au-dessus de l'intrados, pour que les tiges sortent par le trou a cinq cotes (a -175,1 a -177,7) [E]
DIR_TAB = norme(G.TAB_E - G.TAB_I)


def pose_tige(i, tab):
    """la tige passe toujours par son guide et par son boulon : elle pivote un peu et coulisse"""
    B0, g = BOULONS[i], GUIDES[i]; B1 = G.applique(G.matrice(G.TAB_I, G.TAB_E, tab), B0); return _repere_tige(B1, g, DIR_TAB) @ np.linalg.inv(_repere_tige(B0, g, DIR_TAB))      # le boulon reste parallele a la charniere du compensateur


# ================================================================== groupes
GROUPES = {
    "COMMANDE_TAMBOUR": dict(anim="aileron", parent="AILE", origine=tuple(O_CMD)),
    "COMMANDE_MAILLON": dict(anim="aileron", parent="AILE", origine=tuple(cmd(*T_H, 45))),
    "COMMANDE_RENVOI": dict(anim="aileron", parent="AILE", origine=tuple(cmd(*P_RENVOI, 40))),
    "COMMANDE_NOIX": dict(anim="aileron", parent="AILE", origine=tuple(L_H)),
    "COMMANDE_BIELLETTE": dict(anim="aileron", parent="AILE", origine=tuple(L_H)),
    "COMMANDE_TAMBOUR_E": dict(anim="aileron", parent="AILE", origine=tuple(D_TAMB)),
    "COMMANDE_BIELLE_I": dict(anim="aileron", parent="AILE", origine=tuple(K0)),
    "COMMANDE_RENVOI_E": dict(anim="aileron", parent="AILE", origine=tuple(R_PIV)),
    "COMMANDE_POUSSOIR": dict(anim="aileron", parent="AILE", origine=tuple(E0["A"])),
    "AILERON_JOINT": dict(anim="aileron", parent="AILE", origine=tuple(G.AILERON_I)),
    "SPOILER_JOINT": dict(anim="aileron", parent="AILE", origine=tuple(G.SPOILER_I)),
    "TAB_TIGE_1": dict(anim="tab", parent="AILERON", origine=tuple(BOULONS[0])),
    "TAB_TIGE_2": dict(anim="tab", parent="AILERON", origine=tuple(BOULONS[1])),
}


def joint_spoiler(v):
    """angle (deg, compte depuis le neutre) du joint sombre du spoiler, v : angle de la plaque compte depuis le neutre. Il descend avec elle quand l'aileron descend ; quand elle se leve il rentre au ras de la peau, dans le logement"""
    return v if v <= 0 else max(-1.2 * v, -G.SPOILER_REPOS - .2)


def pose(M, e):
    c = chaine_spoiler(G.loi_spoiler(e["aileron"])); b = chaine_bout(e["aileron"]); A = M["AILERON"]
    return {"COMMANDE_TAMBOUR": tourne(O_CMD, _W, c["tambour"] - C0["tambour"]), "COMMANDE_RENVOI": tourne(cmd(*P_RENVOI), _W, c["renvoi"] - C0["renvoi"]),
            "COMMANDE_MAILLON": _maillon(c) @ _I["COMMANDE_MAILLON"], "COMMANDE_NOIX": _noix(c) @ _I["COMMANDE_NOIX"], "COMMANDE_BIELLETTE": _biellette(c) @ _I["COMMANDE_BIELLETTE"],
            "COMMANDE_TAMBOUR_E": tourne(D_TAMB, _Wt, b["om"] - E0["om"]), "COMMANDE_RENVOI_E": tourne(R_PIV, (0, 1, 0), -(b["psi"] - E0["psi"])),
            "COMMANDE_BIELLE_I": _repere_tige(b["K"], b["B"], (0, 0, 1)) @ _I["COMMANDE_BIELLE_I"], "COMMANDE_POUSSOIR": _repere_tige(b["A"], b["H"], (0, 1, 0)) @ _I["COMMANDE_POUSSOIR"],
            "AILERON_JOINT": G.tourne_aileron(max(float(e["aileron"]), 0.0)),      # fond sombre du joint avant : il reste sous la levre quand l'aileron descend (le nez blanc sort derriere lui), il rentre sous elle avec l'aileron quand il monte
            "SPOILER_JOINT": G.tourne_spoiler(joint_spoiler(float(G.loi_spoiler(e["aileron"])))),
            "TAB_TIGE_1": A @ pose_tige(0, e["tab"]), "TAB_TIGE_2": A @ pose_tige(1, e["tab"])}


def controle(pas=.25, bavard=True):
    """longueurs entre axes, recalculees a partir des MATRICES des groupes sur toute la course : ecart le plus grand au repos, en mm"""
    al = np.arange(-20, 15 + 1e-9, pas); L = {k: [] for k in ("biellette L-Q", "petite biellette S-T", "poussoir A-H", "bielle en I K-B", "L sur le renvoi", "S sur le renvoi", "boulon Q sur la ferrure", "tige 1", "tige 2")}
    A = lambda m, p: G.applique(m, p); ST, TT = cmd(*S_H, 45), cmd(*T_H, 45)
    for v in al:
        e = dict(aileron=float(v), tab=float(v) * 14 / 20); M = G.etat({"volet": 0, "train": 0, "amorti": 0, "roue": 0, **e}); p = pose(M, e)
        # chaque bout est porte par DEUX groupes : l'ecart entre les deux positions doit etre nul
        q1, q2 = A(M["SPOILER"], Q_H), A(p["COMMANDE_BIELLETTE"], Q_H); l1, l2 = A(p["COMMANDE_RENVOI"], L_H), A(p["COMMANDE_BIELLETTE"], L_H); L["boulon Q sur la ferrure"].append(np.linalg.norm(q1 - q2)); L["L sur le renvoi"].append(np.linalg.norm(l1 - l2)); L["biellette L-Q"].append(abs(np.linalg.norm(q1 - l1) - mm(BIELLETTE)))
        s1, s2 = A(p["COMMANDE_RENVOI"], ST), A(p["COMMANDE_MAILLON"], ST); t1 = A(p["COMMANDE_TAMBOUR"], TT); L["S sur le renvoi"].append(np.linalg.norm(s1 - s2)); L["petite biellette S-T"].append(abs(np.linalg.norm(s1 - t1) - mm(L_ST)))
        h, a_ = A(M["AILERON"], HB0), A(p["COMMANDE_RENVOI_E"], E0["A"]); L["poussoir A-H"].append(abs(np.linalg.norm(h - a_) - TIGE) + np.linalg.norm(A(p["COMMANDE_POUSSOIR"], HB0) - h)); k, b = A(p["COMMANDE_TAMBOUR_E"], E0["K"]), A(p["COMMANDE_RENVOI_E"], E0["B"]); L["bielle en I K-B"].append(abs(np.linalg.norm(k - b) - BIELLE_I) + np.linalg.norm(A(p["COMMANDE_BIELLE_I"], E0["B"]) - b))
        for i in (0, 1): L["tige %d" % (i + 1)].append(np.linalg.norm(A(M["TAB"], BOULONS[i]) - A(p["TAB_TIGE_%d" % (i + 1)], BOULONS[i])))
    r = {k: float(max(v)) * 25.4 for k, v in L.items()}
    if bavard:
        for k, v in r.items(): print("  %-26s ecart max %.6f mm sur %d positions" % (k, v, len(al)))
    return r


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True); print("O", O_CMD, "Q", Q_H, "L", L_H, "repos : renvoi %.1f, tambour %.1f deg" % (C0["renvoi"], C0["tambour"])); print("  aileron spoiler renvoi tambour | L (mm)   q (mm)   penche | psi  tambour E  A  B  K")
    for v in (-20, -10, 0, 3, 5, 7.5, 10, 12, 15):
        c = chaine_spoiler(G.loi_spoiler(v)); b = chaine_bout(v); z = _biellette(c)[:3, 2]; print("  %5.1f %7.2f %7.2f %7.2f |" % (v, G.loi_spoiler(v), c["renvoi"], c["tambour"]), c["L"], c["q"], "%.1f" % math.degrees(math.asin(z @ _U)), "| %.1f %.1f" % (b["psi"], b["om"]), b["A"], b["B"], b["K"])
    print("bielle poussante %.1f mm, bielle en I %.1f mm" % (TIGE * 25.4, BIELLE_I * 25.4)); controle()
    for t in (-14, 0, 14): print("  tab", t, [np.round(np.linalg.norm(G.applique(G.matrice(G.TAB_I, G.TAB_E, t), BOULONS[i]) - GUIDES[i]) * 25.4, 2) for i in (0, 1)], "mm entre guide et boulon")
