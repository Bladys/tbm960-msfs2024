# -*- coding: utf-8 -*-
"""Tour 5, bout d'aile : bord d'attaque sans ondulation, contour de la glace arrondi, fonds de joint jusqu'aux coins, bande du winglet partie du joint, depliage du pied du winglet, lentilles rondes."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); from fonctions import change
F = os.path.join(ICI, "..", "..", "atelier", "aile", "pieces_aile_saumon.py")
AV = '''
# Bord d'attaque total : la somme de deux tables mesurees ondulait de 1,4 mm entre q 233 et 239, assez pour briser les rayures de reflet au-dessus de la baie des feux. Il suit maintenant la droite de l'aile jusqu'a 237, puis la quitte
# en cube (q - 237)^3, a 1,6 mm au plus des memes mesures, et rejoint la table a partir de 242.
def _quitte(q): q = np.asarray(q, float); return S.a_ba(q) + float(_BA0(231.0) - S.a_ba(231.0)) - .0172 * np.maximum(q - 237.0, 0) ** 3
_gq = np.arange(229.0, 270.0, .25); _w = _doux(_gq, 240.2, 243.2); _BC = _souple(_gq, (1 - _w) * (_quitte(_gq) - _BA0(_gq)) + _w * _AV(_gq), .9)
def _av(q): q = np.asarray(q, float); return _BC(q) * _doux(q, 231.0, 233.0)
'''
ABAS = '''
_ab = S.pchip(np.array([230.7, 235.5, 238.0, 239.2, 240.1, 240.8]), np.array([-139.0, -139.05, -139.9, -140.85, -142.2, -143.3]))
def a_bas(q): return _ab(np.clip(np.asarray(q, float), 230.7, 240.8))      # bord arriere dessous [M] rangee des vis de N2PD, .45 in derriere ; courbe sans coin entre les mesures
'''
JO = '''
# joint exterieur de la glace, du coin de la marche (dessus) au coin de dessous, par le bord d'attaque [M] N2PD et F-HAHF (EB237651), deux cameras ajustees ensemble : ecart entre les deux photos .02 a .18 in de v -4 a v 6 ; dessus en arriere : rendu officiel. Les quatre premieres places arrondissent le coin arriere
_JO = [(239.84, -7.10), (239.89, -7.60), (240.05, -7.90), (240.35, -8.02), (240.75, -7.90), (241.3, -7.65), (242.5, -6.9), (243.7, -5.65), (244.47, -4.5), (245.02, -3.5), (245.5, -2.45), (245.75, -1.75), (245.9, -1.15), (245.99, -.55), (245.98, -.15), (245.87, .2), (245.72, .6), (245.48, 1.2), (245.23, 1.8), (244.9, 2.5), (244.37, 3.5), (243.73, 4.5), (242.99, 5.5), (242.45, 6.1), (241.8, 6.65), (241.25, 7.0)]
'''
COUV = '''
def _couv():
    """contour ferme ; le coin de la marche et celui de dessous sont de petits arrondis"""
    h = np.stack([_qh, v_a(_qh, A_ARR, "h")], 1); b = np.stack([_qb, v_a(_qb, a_bas(_qb), "b")], 1)[::-1]; P = np.concatenate([h, JO, b, tourv(Q_GLACE, float(v_a(Q_GLACE, a_bas(Q_GLACE), "b")[0]), float(v_a(Q_GLACE, A_ARR, "h")[0]))[1:-1]]); r = np.zeros(len(P)); r[len(h) - 1] = .30; r[len(h) + len(JO) - 1] = r[len(h) + len(JO)] = .45
    return np.array(adouci([tuple(p) for p in P], r, 20))
COUV = _couv()
'''
JOINTS = '''
def fonds_joints():
    """fonds des joints : filet noir tres fin partout, aussi autour de la glace et derriere la piece peinte [M] N960AH, F-HAHF (feu droit), N961PG : trait sombre et net sur toutes les peintures ; un mastic pale faisait un trait blanc sur l'avion noir. Les deux rubans noirs s'arretent ou la peau de l'aile s'arrete, a la baie de l'aileron : derriere, le bout d'aile montre sa tranche et sa nervure blanche [P] OE-EKZ"""
    def devant(L, a0):                                 # partie de la ligne en avant du bras a0, coupee juste a a0
        a = pt(L[:, 0], L[:, 1])[:, 2]; g = a >= a0; k = int(np.nonzero(g[1:] != g[:-1])[0][0]); return np.concatenate([L[:k + 1][g[:k + 1]], [L[k] + (a0 - a[k]) / (a[k + 1] - a[k]) * (L[k + 1] - L[k])], L[k + 1:][g[k + 1:]]])
    lh, lb = devant(LIM_H, -164.90), devant(LIM_B, -161.20)
    X = pt(LIM_H[:, 0], LIM_H[:, 1]); o = np.argsort(X[:, 2]); b = lin(-160.8, -162.4, 4); court = np.stack([np.interp(b, X[o, 2], LIM_H[o, k]) for k in (0, 1)], 1)      # meme ruban retourne vers le bas : par la fente de l'aileron on voyait le ciel
    p = [ruban(lh, -.066, .14), ruban(court, -.070, .14, sens=-1), ruban(lb, -.066, .14), ruban(COUV, -.054, .13, (1.0, 1.6), True)]
    for a, f in ((lambda q: A_ARR + 0 * q, "h"), (a_bas, "b")): q = lin(Q_BOUDIN - .05, Q_GLACE + .1, 5); p.append(ruban(np.stack([q, v_a(q, a(q), f)], 1), -.054, .12))
    vh, vb = (float(v_a(Q_BOUDIN, f(230.7) - .3, c)[0]) for f, c in ((G.BOUDIN_H, "h"), (G.BOUDIN_B, "b"))); p.append(ruban(tourv(Q_BOUDIN - .02, vh, vb), -.058, .18, (1.0, .6)))
    for a, b in ((LIM_H[-1, 1] - .16, vh + .12), (vb - .12, LIM_B[0, 1] + .16)): v = lin(a, b, 5); p.append(ruban(np.stack([np.full(5, Q_BOUDIN - .015), v], 1), -.062, .15))      # du boudin au coin de la limite : on voyait au travers sur 6 cm, dessus et dessous
    p = somme(p); p.sens = True; return p
'''
TW = '''
def tole_winglet(w):
    """bande rapportee du bord d'attaque du winglet : son joint, 20 mm derriere le nez, sur les deux faces ; il part du joint de la glace et suit la maille de la peau w"""
    L = []
    for s in (-1, 1): v = s * .79; d = JO[np.argsort(JO[:, 1])]; q0 = float(np.interp(v + np.linspace(-.14, .14, 15), d[:, 1], d[:, 0]).max()) + .045; q = np.r_[np.arange(q0, 250.4, .26), lin(250.5, 264.6, 15)]; L.append((uvq(np.stack([q, np.full(len(q), v)], 1)), "joint_tole", False))
    return RB.pose("TOLE_WINGLET", RB.faces_carte(w), Carte(True), L, leve=.004)


def deplie_winglet(o):
    """UV du winglet refaites en trois ilots a l'echelle vraie : dessus et dessous vus a plat (le bord d'attaque avance de 3 a 4 in par pouce d'envergure dans le coude : la carte (q, v) y etirait la peinture trois a sept fois), et le nez deroule
    autour de sa propre ligne. A faire apres les bandes, qui lisent encore la carte."""
    me = o.data; n = len(me.loops); U = np.zeros(2 * n, np.float32); me.uv_layers[0].data.foreach_get("uv", U); U = U.reshape(-1, 2).astype(float); st, tt = np.zeros(len(me.polygons), int), np.zeros(len(me.polygons), int); me.polygons.foreach_get("loop_start", st); me.polygons.foreach_get("loop_total", tt); f = np.repeat(np.arange(len(st)), tt)
    peau = np.maximum.reduceat(np.abs(U).max(1), st) < 1000; m = np.stack([np.add.reduceat(U[:, i], st) / tt for i in (0, 1)], 1); q, v = -U[:, 0], U[:, 1]; w = RV[5] * kv(-m[:, 0]); zone = np.where(m[:, 1] < -w, 0, np.where(m[:, 1] > w, 1, 2))[f]; g = peau[f]
    gq, gv = np.arange(238.0, 266.9, .1), np.arange(-3.0, 3.001, .02); P = pt(gq[:, None], gv[None]); k0 = len(gv) // 2; E = P[:, k0]; T_ = np.gradient(E, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]
    A = L[:, None] + ((P - E[:, None]) * T_[:, None]).sum(2); d = np.diff(P, axis=1); d = d - (d * T_[:, None]).sum(2, keepdims=True) * T_[:, None]; B = np.concatenate([np.zeros((len(gq), 1)), np.cumsum(np.linalg.norm(d, axis=2), 1)], 1); B -= B[:, k0:k0 + 1]
    x, y = np.clip((q - gq[0]) / .1, 0, len(gq) - 1.001), np.clip((v - gv[0]) / .02, 0, len(gv) - 1.001); i, j = x.astype(int), y.astype(int); x, y = x - i, y - j; lit = lambda M: (M[i, j] * (1 - x) + M[i + 1, j] * x) * (1 - y) + (M[i, j + 1] * (1 - x) + M[i + 1, j + 1] * x) * y
    N = np.where(zone[:, None] == 0, np.stack([-q, ba(q) + v], 1), np.where(zone[:, None] == 1, np.stack([-q + 80, v - ba(q)], 1), np.stack([-lit(A) + 200, lit(B)], 1))); U[g] = N[g]; me.uv_layers[0].data.foreach_set("uv", U.astype(np.float32).ravel()); me.update(); return o
'''
change(F, {"_av": AV, "a_bas": ABAS, "_JO": JO, "COUV": COUV, "fonds_joints": JOINTS, "tole_winglet": TW}, textes=[
    ("lin(Q_GLACE, Q_MARCHE, 7)]", "lin(Q_GLACE, Q_MARCHE, 7)]"), ("np.r_[lin(Q_GLACE, 240.7, 9)]", "np.r_[lin(Q_GLACE, 240.7, 15)]"),
    ("    a(p=wi, nom=\"SAUMON_WINGLET\"", "    a(p=deplie_winglet(wi), nom=\"SAUMON_WINGLET\""),
    ("(-3.0 * MM, 0)], 12, fins=f); mi", "(-3.0 * MM, 0)], 16, fins=f); mi"), ("(-3.6 * MM, 0)], 12, fins=f)\n", "(-3.6 * MM, 0)], 16, fins=f)\n"),
    ("    for l in (cl, mi): l.m = [\"lentille_phare\" if a == \"joint_blanc\" and k % 2 else a for k, a in enumerate(l.m)]      # optiques a facettes : une sur deux renvoie la lumiere\n", "")],
    essai="essai" in sys.argv)
