"""Tubulure droite : silhouettes de la vue de dessus officielle et des trois images de la video ; ajustement de l'axe en plan, des hauteurs et de la coupe de sortie."""
from droit_cam3 import *
from formes import souple, longueur, norme
import math
Q = json.load(open("droit_cam3.json")); IM = ("d1", "d2", "d4")
# --- vue de dessus officielle (image r3/ext/ech_d.jpg : colonne 2430 + X/10, ligne 265 + Y/10)
def plan(P): P = np.asarray(P, float); return np.stack([np.abs(2359.6 - P[:, 0]) / 5.781, -3.85 - (21.95 - (P[:, 1] - 77.5) / 5.781)], 1)      # (|x|, s)
DEH_D = plan([(2447, 275.5), (2455, 273), (2462, 271.8), (2467, 271.5), (2473, 272.5), (2480, 275.2), (2486, 279.5), (2492, 285.5), (2498, 293.5), (2504, 303.5), (2509, 313.5), (2513, 323), (2517, 335), (2520, 345.5)])
DED_D = plan([(2455, 318.0), (2460, 320), (2465, 322.7), (2468.5, 326.5), (2472, 332), (2478, 343), (2485, 357.5), (2490, 369), (2494, 380)])      # bord interieur, vu du dessus
BAS_D = plan([(2463, 341), (2470, 357), (2477, 373.5), (2484, 389.5), (2490, 402.5)])      # bord bas, interieur
SOR_D = plan([(2521, 350), (2518, 352), (2514, 354), (2510, 357.5), (2505.5, 362.5), (2501, 368.5), (2497.5, 375), (2495.5, 380), (2494, 387), (2493.5, 394), (2493.3, 401), (2493, 404)])
DEH_G = plan([(2275, 274), (2268, 274), (2262, 274.6), (2256, 276), (2250, 278.5), (2243, 282.5), (2235, 289), (2227, 298), (2220, 308), (2214, 317.5), (2208, 327), (2203.5, 334)])
DED_G = plan([(2258, 330.5), (2252, 336.5), (2245, 345.5), (2238, 356), (2231, 368.5), (2225, 379), (2220.5, 390)])
SOR_G = plan([(2202.5, 336), (2208, 342), (2213, 349), (2217, 357), (2219.3, 364), (2220, 370), (2219.8, 377), (2219.3, 384), (2219.8, 391)])
# --- images de la video (4K)
DESSUS = dict(d2=[(1775.6, 1343), (1960, 1335.9), (2081.7, 1328.1), (2152.3, 1320.2), (2199.4, 1328.1), (2230.8, 1361), (2240.2, 1408.1), (2234.7, 1470.9), (2199.4, 1518)], d4=[(322.3, 1420.3), (511.3, 1404), (711.5, 1379.5), (763.4, 1373.6), (815.3, 1392.9), (842, 1481.8), (807.9, 1585.6)], d1=[(2126.6, 1254.6), (2303.2, 1253), (2436.6, 1246), (2507.2, 1242.8), (2562.2, 1268.7), (2582.6, 1343.3), (2554.3, 1429.6)])
DESSOUS = dict(d2=[(1775.6, 1535.3), (1909, 1541.6), (2089.5, 1541.6)], d4=[(322.3, 1624.2), (570.6, 1619), (718.9, 1610.1)], d1=[(2126.6, 1440.6), (2342.4, 1459.5), (2499.4, 1454.8)])
GAUCHE = dict(d2=(1721.4, 1447.4), d4=(255.6, 1527.8), d1=(2068.5, 1355.1))      # point extreme du bord de sortie
def anneaux(axe, larg=PC.LARG_ECH, haut=PC.HAUT_ECH, pas=.8, n=48):
    P = np.array([(x, y, A_S - s) for x, s, y in axe]); S = souple(P, pas); L = longueur(S); out = []; t = np.linspace(0, 2 * math.pi, n, endpoint=False)
    for i in range(len(S)):
        d = norme(S[min(i + 1, len(S) - 1)] - S[max(i - 1, 0)]); up = np.array([0, 1.0, 0]); lat = norme(np.cross(up, d)); a, b, ex = np.interp(L[i], *larg), np.interp(L[i], *haut), 2 / np.interp(L[i], *PC.EXPO_ECH)
        out.append([S[i] + lat * a * np.sign(math.cos(u)) * abs(math.cos(u)) ** ex + up * b * np.sign(math.sin(u)) * abs(math.sin(u)) ** ex for u in t])
    return np.array(out)
def signe(R, M):
    """distance signee (positive dehors) des points M (m,2) au polygone R (n,2)"""
    A, B = R, np.roll(R, -1, 0); AB = B - A; t = np.clip(((M[:, None] - A) * AB).sum(2) / np.maximum((AB ** 2).sum(1), 1e-9), 0, 1); d = np.linalg.norm(M[:, None] - (A + t[..., None] * AB), axis=2).min(1)
    a, b = A[None], B[None]; m = M[:, None]; c_ = ((a[..., 1] > m[..., 1]) != (b[..., 1] > m[..., 1])) & (m[..., 0] < (b[..., 0] - a[..., 0]) * (m[..., 1] - a[..., 1]) / np.where(b[..., 1] == a[..., 1], 1e-9, b[..., 1] - a[..., 1]) + a[..., 0]); return np.where(c_.sum(1) % 2, -d, d)
def ecart(RR, M): return np.min([signe(r, M) for r in RR], 0)
def plan_an(A, c_=1): return np.stack([np.abs(A[..., 0]), A_S - A[..., 2]], -1)
if __name__ == "__main__":
    A = anneaux(PC.AXE_ECH); p = plan_an(A)
    print("gauche : modele / vue officielle, dehors", ecart(p, DEH_G).round(2), "dedans", ecart(p, DED_G).round(2))
    C = np.array(PC.COUPE_ECH); print("sortie gauche", pres(SOR_G, np.stack([np.interp(np.linspace(0, len(C) - 1, 400), np.arange(len(C)), C[:, k]) for k in (0, 1)], 1)).round(2)); print("sortie officielle g", SOR_G.round(2).tolist())
    print("droite, meme modele :", ecart(p, DEH_D).round(2), ecart(p, DED_D).round(2), ecart(p, BAS_D).round(2)); print("sortie officielle d", SOR_D.round(2).tolist())
    B = A * [-1, 1, 1]
    for im in IM:
        q = np.array(Q[im]); R = np.stack([cam(q, r)[0] for r in B]); e = 2620 / np.linalg.norm(np.array([-22, 0, -20]) - q[4:7]); print(im, "px/in %.1f" % e, "dessus", (ecart(R, np.array(DESSUS[im])) / e).round(2), "dessous", (ecart(R, np.array(DESSOUS[im])) / e).round(2))
