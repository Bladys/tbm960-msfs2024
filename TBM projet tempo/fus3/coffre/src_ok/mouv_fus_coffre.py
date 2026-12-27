# -*- coding: utf-8 -*-
"""Mouvements du coffre avant et de la prise de parc, et cotes partagees avec pieces_fus_coffre.py (numpy seul, sans Blender).
Tout ce qui touche la porte se deduit de F.contour("soute") et de F.AXES["PORTE_SOUTE"] : si l'integrateur corrige ces cotes communes, le module suit.
La prise de parc est sur le capot, que tolerie.Carte ne connait pas : la classe Capot offre les memes services (point, normale, flanc) sur la vraie peau du capot."""
import math
import numpy as np
import cotes_fuselage as F
import tolerie as T

# ------------------------------------------------------------------ peau du capot, bas du flanc gauche : rayon (millieme de pouce) autour de (x 8, y -12), angles +5 a -85 deg par 2,5, stations s = 61,5 a 72 par 1,5 (a = -3,85 - s) ; tiree de pieces_capot, ecart < .01
_R = np.array([
    [16959, 16792, 16644, 16518, 16392, 16251, 16109, 15976, 15803, 15643, 15523, 15425, 15337, 15250, 15156, 15052, 14944, 14834, 14729, 14631, 14541, 14449, 14342, 14218, 14079, 13928, 13767, 13610, 13456, 13302, 13163, 13062, 12961, 12860, 12785, 12785, 12785],
    [17036, 16869, 16723, 16597, 16468, 16322, 16178, 16045, 15868, 15708, 15588, 15490, 15402, 15313, 15217, 15110, 14999, 14888, 14781, 14682, 14591, 14497, 14389, 14264, 14123, 13971, 13809, 13651, 13496, 13341, 13205, 13103, 13001, 12899, 12829, 12829, 12829],
    [17104, 16938, 16792, 16666, 16534, 16384, 16238, 16104, 15925, 15765, 15646, 15548, 15459, 15370, 15271, 15162, 15049, 14936, 14827, 14728, 14635, 14541, 14432, 14305, 14163, 14011, 13848, 13690, 13535, 13379, 13244, 13141, 13039, 12936, 12870, 12870, 12870],
    [17165, 17000, 16855, 16728, 16593, 16438, 16292, 16157, 15975, 15816, 15698, 15601, 15511, 15421, 15320, 15209, 15094, 14979, 14869, 14769, 14676, 14581, 14472, 14345, 14202, 14048, 13885, 13727, 13571, 13415, 13282, 13178, 13075, 12972, 12910, 12910, 12910],
    [17221, 17056, 16912, 16786, 16648, 16488, 16340, 16205, 16021, 15863, 15747, 15649, 15560, 15468, 15365, 15253, 15136, 15019, 14909, 14808, 14714, 14618, 14510, 14382, 14238, 14084, 13921, 13763, 13606, 13450, 13318, 13214, 13111, 13007, 12949, 12949, 12949],
    [17274, 17110, 16967, 16840, 16699, 16535, 16387, 16251, 16064, 15907, 15793, 15696, 15606, 15514, 15409, 15295, 15176, 15058, 14946, 14845, 14751, 14655, 14547, 14418, 14274, 14119, 13956, 13798, 13641, 13484, 13354, 13250, 13146, 13041, 12987, 12987, 12987],
    [17326, 17164, 17021, 16894, 16750, 16582, 16432, 16296, 16107, 15952, 15838, 15742, 15652, 15559, 15453, 15336, 15215, 15096, 14983, 14882, 14788, 14691, 14582, 14454, 14309, 14154, 13991, 13833, 13675, 13518, 13390, 13285, 13180, 13075, 13025, 13025, 13025],
    [17381, 17219, 17077, 16950, 16803, 16630, 16480, 16343, 16152, 15997, 15886, 15790, 15700, 15605, 15497, 15379, 15256, 15135, 15022, 14920, 14826, 14728, 14619, 14491, 14346, 14190, 14026, 13868, 13710, 13552, 13425, 13320, 13214, 13109, 13062, 13062, 13062]]) / 1000.0
_R = np.pad(_R, ((0, 0), (2, 2)), mode="reflect", reflect_type="odd"); _R = (_R[:, :-4] + 4 * _R[:, 1:-3] + 6 * _R[:, 2:-2] + 4 * _R[:, 3:-1] + _R[:, 4:]) / 16      # leger lissage : pas de facettes dans les reflets


class Capot:
    """Carte (u, a) de la peau du capot : u longueur d'arc, nulle a l'angle -35 deg, croissante vers le haut ; memes noms de fonctions que tolerie.Carte."""
    PH = np.radians(5.0 - 2.5 * np.arange(_R.shape[1])); X0 = np.array([8.0, -12.0])

    def __init__(self):
        P = self.X0 + _R[..., None] * np.stack([np.cos(self.PH), np.sin(self.PH)], 1); L = np.concatenate([np.zeros((len(_R), 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), axis=1)], 1); self.L = L[:, [16]] - L; self.Y = P[..., 1]

    def _st(self, a): k = np.clip((-3.85 - np.asarray(a, float) - 61.5) / 1.5, 0, len(_R) - 1.0001); i = k.astype(int); return i, k - i

    def _indice(self, T_, v, a):
        """rang (reel) de l'angle ou la table decroissante T_ vaut v, a la station a."""
        i, f = self._st(a); L = T_[i] * (1 - f)[:, None] + T_[i + 1] * f[:, None]; j = np.clip((L > np.asarray(v)[:, None]).sum(1) - 1, 0, L.shape[1] - 2); n = np.arange(len(j)); return j + (L[n, j] - v) / (L[n, j] - L[n, j + 1])

    def _xy(self, j, a):
        i, f = self._st(a); j = np.clip(j, 0, _R.shape[1] - 1.0001); b = j.astype(int); g = j - b; r = (_R[i, b] * (1 - g) + _R[i, b + 1] * g) * (1 - f) + (_R[i + 1, b] * (1 - g) + _R[i + 1, b + 1] * g) * f; t = np.radians(5.0 - 2.5 * j); return np.stack([8.0 + r * np.cos(t), -12.0 + r * np.sin(t), np.asarray(a, float)], 1)

    def _n(self, j, a):
        u = self._xy(j - .7, a) - self._xy(j + .7, a); v = self._xy(j, a + .5) - self._xy(j, a - .5); n = np.cross(u, v); return n / np.linalg.norm(n, axis=1, keepdims=True)

    def flanc(self, P):
        """(a, y) -> (u, a)"""
        P = np.asarray(P, float).reshape(-1, 2); j = self._indice(self.Y, P[:, 1], P[:, 0]); i, f = self._st(P[:, 0]); L = self.L[i] * (1 - f)[:, None] + self.L[i + 1] * f[:, None]; b = np.clip(j.astype(int), 0, L.shape[1] - 2); g = j - b; n = np.arange(len(b)); return np.stack([L[n, b] * (1 - g) + L[n, b + 1] * g, P[:, 0]], 1)

    def point(self, P, d=0.0):
        P = np.asarray(P, float).reshape(-1, 2); j = self._indice(self.L, P[:, 0], P[:, 1]); X = self._xy(j, P[:, 1]); d = np.asarray(d, float); return X if d.ndim == 0 and d == 0 else X + (d[:, None] if d.ndim else d) * self._n(j, P[:, 1])

    def normale(self, P): P = np.asarray(P, float).reshape(-1, 2); return self._n(self._indice(self.L, P[:, 0], P[:, 1]), P[:, 1])


CAPOT = Capot()


# ------------------------------------------------------------------ porte du coffre
KS, CS = F.contour("soute"); _B = KS.point(T.serre(CS, .4, .4)); AXE_A, AXE_B, OUVERTURE = F.AXES["PORTE_SOUTE"]


def bord(y, avant=True):
    """abscisse a du bord avant ou arriere de la porte (milieu du joint) a la hauteur y."""
    m = _B[:, 2] > _B[:, 2].mean(); P = _B[m if avant else ~m]; P = P[np.argsort(P[:, 1])]; return float(np.interp(y, P[:, 1], P[:, 2]))


L_LOQUET, H_LOQUET = 2.02, .62                                                   # loquets affleurants : longueur, hauteur de la gachette [M] [R]
A_LOQ_AV, Y_LOQ_AV = bord(-9.20) - 1.08 - L_LOQUET / 2, -9.20                    # ecarts aux bords de la porte mesures sur F-HAHF et N330KT [M]
A_LOQ_AR, Y_LOQ_AR = bord(-9.53, False) + 1.20 + L_LOQUET / 2, -9.53
A_CLE, Y_CLE = bord(-9.46, False) + 4.27, -9.46                                  # barillet de serrure [M]


def repere_porte(a, y, d=0.0, sens=(0, 1)):
    """4x4 sur la peau de la porte : Z sortant, X suivant sens dans le plan (u, a)."""
    return T.reperes(KS, KS.flanc([(a, y)]), d, sens)[0]


R_AV, R_AR = repere_porte(A_LOQ_AV, Y_LOQ_AV, 0, (0, 1)), repere_porte(A_LOQ_AR, Y_LOQ_AR, 0, (0, -1))      # X vers le bord de la porte : les deux loquets sont en miroir
PIVOT_LEVIER, PIVOT_GACHETTE = (.90, 0, -.15), (-.90, 0, -.13)                   # dans le repere du loquet ; [E] sauf le sens (manuel et photos)
MANIVELLE, CALAGE = .3655, 10.0                                                  # bras du levier qui tire le pene : rayon, angle de depart sous le pivot (degres vers le bord de la porte) [E]
LEVIER, GACHETTE = 70.0, 13.0                                                    # degres
VERIN_CADRE = np.array([24.30, -3.90, bord(-4.0) - .66])                         # rotule basse, sur la cloison juste derriere la levre avant [M] : les deux rotules sont ajustees ensemble sur LVYd et LVY1
VERIN_PORTE = np.array([23.50, 5.05, bord(5.05) - 2.90])                         # rotule haute, sur la porte [M] ; entraxe 9,3 ferme, 13,1 ouvert (rapport : 9,1 et 12,6 [R])

# ------------------------------------------------------------------ prise de parc : trappe sur le capot, releve concordant sur F-HAHF, N330KT (fermee) et LVYd (ouverte) [M]
A_TRAPPE = (-67.10, -71.50); U_BAS, U_HAUT = float(CAPOT.flanc([(-69.3, -23.10)])[0, 0]), float(CAPOT.flanc([(-69.3, -18.20)])[0, 0]); A_MIL = sum(A_TRAPPE) / 2
GPU_A = CAPOT.point([(U_BAS, A_TRAPPE[0] - .25)], .055)[0]; GPU_B = CAPOT.point([(U_BAS, A_TRAPPE[1] + .25)], .055)[0]; GPU_OUVERTURE = -136.0      # charniere au bord BAS ; la trappe ouverte pend a la verticale [M]
U_LOQ = (float(CAPOT.flanc([(-69.3, -18.50)])[0, 0]) + float(CAPOT.flanc([(-69.3, -19.97)])[0, 0])) / 2; R_GPU = T.reperes(CAPOT, [(U_LOQ, -69.32)], 0, (1, 0))[0]      # loquet vertical, X vers le bord haut
L_GPU, H_GPU = 1.86, .42; PIVOT_GPU, PIVOT_GPU_GACHETTE = (.84, 0, -.12), (-.86, 0, -.10)


def course(l):
    """recul du pene (pouces) quand le levier est leve de l (0 a 1) : celui du bout de la manivelle."""
    a = math.radians(CALAGE); return MANIVELLE * (math.sin(a) - math.sin(a - math.radians(LEVIER) * l))


def _axe(R, p): p = R[:3, 3] + R[:3, :3] @ np.asarray(p, float); return p, p + R[:3, 1]
def _glisse(v): M = np.eye(4); M[:3, 3] = v; return M


def temps_loquet(c):
    """la gachette s'enfonce, le levier se releve et tire le pene, puis la gachette revient : (gachette, levier)"""
    return F.doux(c / .30) * (1 - F.doux((c - .65) / .30)), F.doux((c - .22) / .78)


GROUPES = {}
for _c, _r in (("AV", R_AV), ("AR", R_AR)):
    GROUPES["SOUTE_LOQUET_" + _c] = dict(anim="soute", parent="PORTE_SOUTE", origine=tuple(_axe(_r, PIVOT_LEVIER)[0])); GROUPES["SOUTE_GACHETTE_" + _c] = dict(anim="soute", parent="PORTE_SOUTE", origine=tuple(_axe(_r, PIVOT_GACHETTE)[0])); GROUPES["SOUTE_PENE_" + _c] = dict(anim="soute", parent="PORTE_SOUTE", origine=tuple(_r[:3, 3]))
GROUPES["SOUTE_VERIN_CORPS"] = dict(anim="soute", parent="PORTE_SOUTE", origine=tuple(VERIN_PORTE)); GROUPES["SOUTE_VERIN_TIGE"] = dict(anim="soute", parent="FUSELAGE", origine=tuple(VERIN_CADRE))
GROUPES["GPU_TRAPPE"] = dict(anim="gpu", parent="FUSELAGE", origine=tuple(GPU_A)); GROUPES["GPU_LOQUET"] = dict(anim="gpu", parent="GPU_TRAPPE", origine=tuple(_axe(R_GPU, PIVOT_GPU)[0])); GROUPES["GPU_GACHETTE"] = dict(anim="gpu", parent="GPU_TRAPPE", origine=tuple(_axe(R_GPU, PIVOT_GPU_GACHETTE)[0]))


def pose(M, e):
    P = M["PORTE_SOUTE"]; g, l = temps_loquet(F.chrono("soute", e["soute"])["loquets"]); D = {}
    for c, r in (("AV", R_AV), ("AR", R_AR)): D["SOUTE_LOQUET_" + c] = P @ F.matrice(*_axe(r, PIVOT_LEVIER), LEVIER * l); D["SOUTE_GACHETTE_" + c] = P @ F.matrice(*_axe(r, PIVOT_GACHETTE), GACHETTE * g); D["SOUTE_PENE_" + c] = P @ _glisse(-course(l) * r[:3, 0])
    H = F.applique(P, VERIN_PORTE); D["SOUTE_VERIN_CORPS"] = F.vise(VERIN_PORTE, VERIN_CADRE, H, VERIN_CADRE); D["SOUTE_VERIN_TIGE"] = F.vise(VERIN_CADRE, VERIN_PORTE, VERIN_CADRE, H)
    k = F.chrono("gpu", e["gpu"]); g, l = temps_loquet(k["loquet"]); Q = F.matrice(GPU_A, GPU_B, -GPU_OUVERTURE * k["porte"]); D["GPU_TRAPPE"] = Q      # l'axe A -> B va vers l'arriere : signe inverse de celui de l'axe a
    D["GPU_LOQUET"] = Q @ F.matrice(*_axe(R_GPU, PIVOT_GPU), LEVIER * l); D["GPU_GACHETTE"] = Q @ F.matrice(*_axe(R_GPU, PIVOT_GPU_GACHETTE), GACHETTE * g); return D


NOEUD = (.135, -.103, .100)                                                      # charniere a piano, dans une section du bord haut de la porte : axe a .135 au-dessus du milieu du joint et .103 sous la peau, rayon .100 ; elle affleure entre le joint de la porte et le trait fin .24 plus haut (F-HAHF et N330KT : .24 a .26 d'un trait a l'autre) [M]


def axe_ideal():
    """axe de charniere que demandent la peau et le contour de la porte : celui de la broche (NOEUD). Sert a controler F.AXES."""
    C = T.serre(CS, .4, .4); W = T._dehors(C, True); m = W[:, 0] > .97; Q = KS.point(C[m] + NOEUD[0] * W[m], NOEUD[1]); c = Q.mean(0); u = np.linalg.svd(Q - c)[2][0]; u = u if u[2] < 0 else -u; return c + u * ((-79.0 - c[2]) / u[2]), c + u * ((-90.6 - c[2]) / u[2])


if __name__ == "__main__":
    r = lambda v: np.round(v, 3).tolist(); print("axe commun", AXE_A, AXE_B, " axe ideal", *map(r, axe_ideal())); print("loquets a", round(A_LOQ_AV, 2), round(A_LOQ_AR, 2), "barillet", round(A_CLE, 2)); print("trappe u", round(U_BAS, 2), round(U_HAUT, 2), "axe", r(GPU_A), r(GPU_B))
    for u in (U_BAS, U_HAUT): print("   bord u %.2f :" % u, r(CAPOT.point([(u, A_TRAPPE[0]), (u, A_MIL), (u, A_TRAPPE[1])])))
    P0 = CAPOT.point([(U_HAUT, A_MIL)])[0]
    for t in (0, .15, .5, 1): k = F.chrono("gpu", t)["porte"]; print("   trappe t %.2f : bord libre" % t, r(F.applique(F.matrice(GPU_A, GPU_B, -GPU_OUVERTURE * k), P0)))
    for t in (0, .18, .4, .7, 1): M = F.etat(soute=t)["PORTE_SOUTE"]; H = F.applique(M, VERIN_PORTE); print("   porte t %.2f : verin %.2f" % (t, np.linalg.norm(H - VERIN_CADRE)), r(H))
