import sys, numpy as np
sys.path[:0] = [".", "../src"]
import surface_fuselage as S
from scipy.optimize import least_squares
from calque import proj, calque
from cab import rot
from pil import contour
C = contour("pilote", .5); X = S.flanc(C[:, 1], C[:, 0], 1, 0); G0 = contour("vitre_pilote", .5); G = S.flanc(G0[:, 1], G0[:, 0], 1, 0)
# bord exterieur de la tole, porte ouverte (pixels de la mosaique p12 -> pixels de la photo)
F = np.array([(385, 151), (345, 143), (300, 160), (250, 200), (210, 255), (175, 330), (150, 400), (132, 480), (127, 600), (128, 700), (140, 800), (160, 930), (185, 1060), (210, 1180), (250, 1270), (300, 1330), (360, 1385), (425, 1420)], float) / (1500 / 380) + (1370, 930)
N = (np.array([(1112, 155), (1060, 180), (1010, 235), (965, 310), (930, 400), (905, 510), (885, 640), (880, 740), (881, 850), (887, 950), (900, 1060), (915, 1180), (945, 1262), (985, 1330), (1040, 1382)], float) - (714 - 4, 0)) / (1500 / 420) + (1570, 1050)
ar = (C[:, 0] < -127)                       # bord arriere, du haut au bas
def dist(P, Q):                             # distance signee de chaque point P a la polyligne Q (pixels)
    a, b = Q[:-1], Q[1:]; d = b - a; L = (d ** 2).sum(1); t = np.clip(((P[:, None] - a) * d).sum(2) / np.maximum(L, 1e-9), 0, 1); q = a + t[..., None] * d; e = np.linalg.norm(P[:, None] - q, axis=2); return e.min(1)
i = np.where(ar)[0]; k = np.argmax(np.diff(i) > 1) + 1 if (np.diff(i) > 1).any() else 0; i = np.roll(i, -k)
def res(p, tout=False):
    A = np.array([p[0], 7.8, p[1]]); B = np.array([p[2], -4.1, p[3]]); R = rot(X[i], A, B, p[4]); r = [dist(F, proj("fhahf651", R)), dist(N, proj("n960dh", R))]
    if tout: return r
    return np.concatenate(r + [(np.array(p[:4]) - (25.6, -114.4, 25.6, -115.5)) / 1.5 * .5])
s = least_squares(res, [25.6, -114.4, 25.6, -115.5, 120.], loss="soft_l1", f_scale=2.0); p = s.x; r = res(p, True)
print("axe haut (x %.2f, y 7.8, a %.2f)  bas (x %.2f, y -4.1, a %.2f)  angle %.1f deg ; ecarts px F %s N %s" % (*p, np.round(r[0], 1), np.round(r[1], 1)))
A = np.array([p[0], 7.8, p[1]]); B = np.array([p[2], -4.1, p[3]])
for ph, cadre, out in (("fhahf651", (1370, 930, 180, 380), "vues/p1.jpg"), ("n960dh", (1570, 1050, 200, 420), "vues/p2.jpg")): calque(ph, [(rot(X, A, B, p[4]), "#ff0000"), (rot(G, A, B, p[4]), "#ffff00")], cadre, out, taille=1500, gamma=1.3, ep=1)
from PIL import Image
a = [Image.open("vues/p%d.jpg" % i) for i in (1, 2)]; o = Image.new("RGB", (sum(i.size[0] for i in a), max(i.size[1] for i in a))); x = 0
for q in a: o.paste(q, (x, 0)); x += q.size[0]
o.save("vues/p12.jpg", quality=90)
