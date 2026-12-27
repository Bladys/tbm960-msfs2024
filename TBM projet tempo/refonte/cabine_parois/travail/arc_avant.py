import sys, os; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from bords_panneau import *
def au_plan(ph, uv, A): o, D = rayon(PHO[ph][1], np.array(uv, float) * ech(ph)); t = (A - o[2]) / D[:, 2]; return np.round(o + t[:, None] * D, 2)[:, :2]
def a_y(ph, uv, y): o, D = rayon(PHO[ph][1], np.array(uv, float) * ech(ph)); t = (y - o[1]) / D[:, 1]; return np.round(o + t[:, None] * D, 2)
# arc avant du panneau : photo 01 (de l'arriere) et photo 05 (de l'avant), photo 02 (de cote)
A01 = [(575, 752), (640, 735), (700, 725), (760, 720), (824, 719), (890, 721), (950, 726), (1010, 734), (1058, 740)]
A05 = [(308, 126), (350, 113), (400, 107), (450, 104.5), (500, 104), (550, 105.5), (600, 110), (640, 117), (680, 126)]
A02 = [(355, 300), (400, 311), (450, 326), (500, 345), (550, 365), (600, 387), (650, 414), (690, 437), (715, 450)]
print("01 au plan -170.9\n", au_plan("01", A01, -170.9).tolist()); print("05\n", au_plan("05", A05, -170.9).tolist()); print("02\n", au_plan("02", A02, -170.9).tolist())
# joint en S entre le plafond d'entree et les garnitures, sur la surface d = -2.6
def y_toit(x, a, d):
    x, a = np.broadcast_arrays(np.atleast_1d(np.asarray(x, float)), np.asarray(a, float)); u = np.clip(x, -24, 24).copy()
    for _ in range(4): P = np.asarray(S.toit(u, a, d)); u = np.clip(u + x - P[:, 0], -25, 25)
    return np.asarray(S.toit(u, a, d))[:, 1]
AT_ = np.arange(-245., -139., 3.0); XT_ = np.linspace(-20, 20, 41); GT = {}
def table(d):
    if d not in GT: xx, aa = np.meshgrid(XT_, AT_); GT[d] = y_toit(xx.ravel(), aa.ravel(), d).reshape(xx.shape)
    return GT[d]
from scipy.ndimage import map_coordinates
def yt(x, a, d): return map_coordinates(table(d), [(np.asarray(a) - AT_[0]) / 3.0, (np.asarray(x) - XT_[0]) / 1.0], order=3, mode="nearest")
def sur_toit(ph, uv, d=-2.6):
    o, D = rayon(PHO[ph][1], np.array(uv, float) * ech(ph)); n = len(D); a, b = np.full(n, 5.0), np.full(n, 140.0); f = lambda t: o[1] + t * D[:, 1] - yt(np.clip(o[0] + t * D[:, 0], -20, 20), np.clip(o[2] + t * D[:, 2], -244, -140), d); fa = f(a)
    for _ in range(40): m = .5 * (a + b); fm = f(m); g = (fm > 0) == (fa > 0); a = np.where(g, m, a); b = np.where(g, b, m)
    return [tuple(float(round(v, 2)) for v in o + t * w) for t, w in zip(a, D)]
S01g = [(575, 752), (585, 775), (590, 795), (588, 812), (600, 832), (620, 858), (640, 890)]; S01d = [(1058, 742), (1050, 770), (1052, 795), (1062, 812)]
S02 = [(352, 290), (325, 297), (300, 302), (275, 309), (250, 314), (225, 319), (200, 324), (165, 332)]; S02d = [(716, 449), (700, 452), (680, 460), (660, 472), (645, 485)]
S05d = [(680, 128), (700, 117), (720, 109), (750, 97), (780, 88), (820, 77), (860, 69), (900, 62), (950, 52), (1000, 46)]; S05g = [(308, 128), (290, 120), (270, 112), (250, 104)]
for n, ph, q in (("S01g", "01", S01g), ("S01d", "01", S01d), ("S02g", "02", S02), ("S02d", "02", S02d), ("S05d (x>0)", "05", S05d), ("S05g", "05", S05g)): print(n, sur_toit(ph, q))
# creux du plafond d'entree (photo 02) et grille du haut-parleur, plafonnier, sur un plafond a d = -1.6
print("creux", sur_toit("02", [(200, 355), (260, 375), (190, 372), (275, 372), (515, 462), (575, 480), (520, 470), (540, 455)], -1.6)); print("grille", sur_toit("02", [(340, 404), (400, 401), (470, 440), (400, 440)], -1.6)); print("plafonnier", sur_toit("02", [(355, 334), (629, 439)], -1.6), sur_toit("01", [(654, 767), (983, 757)], -1.6), sur_toit("05", [(300, 78), (690, 77)], -1.6))
