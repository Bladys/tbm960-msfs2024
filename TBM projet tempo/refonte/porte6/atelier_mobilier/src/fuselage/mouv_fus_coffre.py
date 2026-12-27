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
    [16958, 16790, 16644, 16518, 16391, 16250, 16108, 15975, 15801, 15639, 15520, 15421, 15332, 15244, 15149, 15045, 14935, 14824, 14714, 14608, 14508, 14401, 14258, 14076, 13872, 13670, 13487, 13285, 13107, 12960, 12821, 12691, 12603, 12553, 12525, 12507, 12510],
    [17036, 16868, 16723, 16596, 16467, 16322, 16177, 16044, 15867, 15706, 15587, 15489, 15400, 15312, 15215, 15108, 14997, 14884, 14774, 14669, 14570, 14466, 14330, 14158, 13963, 13769, 13587, 13389, 13212, 13066, 12927, 12797, 12705, 12650, 12616, 12591, 12589],
    [17103, 16936, 16792, 16666, 16534, 16383, 16238, 16104, 15924, 15764, 15646, 15547, 15458, 15369, 15270, 15161, 15047, 14933, 14823, 14718, 14621, 14518, 14390, 14227, 14042, 13855, 13678, 13481, 13307, 13163, 13025, 12893, 12799, 12738, 12697, 12666, 12658],
    [17165, 16998, 16854, 16728, 16593, 16438, 16291, 16157, 15975, 15815, 15697, 15599, 15510, 15420, 15319, 15208, 15092, 14976, 14865, 14762, 14666, 14566, 14447, 14296, 14126, 13951, 13779, 13588, 13416, 13274, 13137, 13006, 12907, 12840, 12790, 12750, 12733],
    [17220, 17055, 16912, 16785, 16647, 16488, 16340, 16205, 16021, 15862, 15745, 15648, 15558, 15467, 15364, 15251, 15133, 15016, 14905, 14803, 14709, 14611, 14500, 14361, 14206, 14044, 13878, 13691, 13523, 13384, 13249, 13117, 13015, 12942, 12882, 12833, 12808],
    [17274, 17109, 16966, 16840, 16699, 16535, 16387, 16251, 16064, 15907, 15791, 15694, 15604, 15512, 15407, 15292, 15173, 15055, 14943, 14841, 14748, 14652, 14545, 14413, 14265, 14111, 13950, 13765, 13599, 13462, 13327, 13196, 13093, 13015, 12950, 12896, 12866],
    [17326, 17162, 17021, 16894, 16750, 16582, 16432, 16296, 16107, 15951, 15837, 15740, 15650, 15557, 15450, 15334, 15213, 15093, 14980, 14878, 14784, 14688, 14581, 14451, 14302, 14147, 13988, 13801, 13636, 13499, 13363, 13233, 13130, 13053, 12987, 12932, 12903],
    [17380, 17218, 17077, 16949, 16803, 16630, 16480, 16343, 16152, 15997, 15884, 15787, 15697, 15603, 15494, 15376, 15253, 15132, 15018, 14916, 14822, 14725, 14618, 14488, 14339, 14182, 14024, 13835, 13670, 13535, 13397, 13267, 13164, 13088, 13021, 12967, 12938]]) / 1000.0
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
    # le levier se rabat dans la trappe des qu'on la bascule : il ne depasse plus dessous quand elle pend
    k = F.chrono("gpu", e["gpu"]); g, l = temps_loquet(k["loquet"]); Q = F.matrice(GPU_A, GPU_B, -GPU_OUVERTURE * k["porte"]); D["GPU_TRAPPE"] = Q      # l'axe A -> B va vers l'arriere : signe inverse de celui de l'axe a
    D["GPU_LOQUET"] = Q @ F.matrice(*_axe(R_GPU, PIVOT_GPU), LEVIER * l * (1 - F.doux((k["porte"] - .03) / .20))); D["GPU_GACHETTE"] = Q @ F.matrice(*_axe(R_GPU, PIVOT_GPU_GACHETTE), GACHETTE * g); return D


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
