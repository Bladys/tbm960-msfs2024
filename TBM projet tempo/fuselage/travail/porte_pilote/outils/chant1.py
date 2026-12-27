"""orientation du chant arriere haut d'apres la fente du pene (t980) : le grand cote suit le contour, le petit cote donne la pente ; puis arete chant/face relevee sur la photo"""
from pts25 import *
v = Q.MV.PENES["PP_PENE_AR"]; P = np.array(v["p"]); n = np.array(v["n"]); x = np.array(v["x"]); x = x - (x @ n) * n; x /= np.linalg.norm(x); y = np.cross(n, x); y /= np.linalg.norm(y)
J = np.stack([(np.array(p980(P + .05 * e)) - np.array(p980(P - .05 * e))) / .1 for e in np.eye(3)], 1).reshape(2, 3) if np.ndim(p980(P)) == 1 else np.stack([(p980((P + .05 * e)[None])[0] - p980((P - .05 * e)[None])[0]) / .1 for e in np.eye(3)], 1)
print("centre projete", p980(P[None]) if np.ndim(p980(P)) != 1 else p980(P)); print("J", J.round(1).tolist())
s0, e0, d0 = s_ex(P), REL(P[None])[3, 0], REL(P[None])[2, 0]; print("fente : s %.2f e %.2f d %.2f" % (s0, e0, d0))
for nom, S2, L2 in (("photo", (34, 5.3), (-14.8, 78)), ("mon rendu", (36.4, 13.3), (-13.5, 79.8))):
    k = np.linalg.solve(J @ np.stack([y, n], 1), S2); h = np.hypot(*k); a = np.degrees(np.arctan2(k[1], k[0])); L = np.linalg.lstsq(J @ np.stack([x, y], 1), np.array(L2), rcond=None)[0]; Y = (k[0] * y + k[1] * n) / h
    print(nom, "petit cote : composantes sur y, n", k.round(2), "h %.2f angle %.1f deg ; grand cote sur x, y %s" % (h, a, L.round(2)))
    g = np.array([REL((P + .3 * Y * np.sign(-Y[0]) * -1)[None])[[3, 2], 0], REL((P - .3 * Y * np.sign(-Y[0]) * -1)[None])[[3, 2], 0]]); print("   pente de/dd du petit cote : %.2f" % ((g[1, 0] - g[0, 0]) / (g[1, 1] - g[0, 1])))
for px in ((228, 60), (220, 68), (212, 80), (205, 94), (200, 105), (195, 122), (191, 140), (187, 158), (183, 175), (180, 200), (176, 225)):
    o = []
    for d in (-3.0, -3.3, -3.6): Pt, s, e, dd, _ = coupe_d(px, d, "980"); o.append("d %.1f : s %6.2f e %5.2f (%.1f %.1f %.1f)" % (d, s, e, *Pt))
    print(px, " | ".join(o))
