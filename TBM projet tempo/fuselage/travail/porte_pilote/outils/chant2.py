from pts25 import *
v = Q.MV.PENES["PP_PENE_AR"]; P = np.array(v["p"]); n = np.array(v["n"]); x = np.array(v["x"]); x = x - (x @ n) * n; x /= np.linalg.norm(x); y = np.cross(n, x); y /= np.linalg.norm(y)
J = np.stack([(p980((P + .05 * e)[None])[0] - p980((P - .05 * e)[None])[0]) / .1 for e in np.eye(3)], 1)
def coupe2(px, d):
    o, r = ray2("980", px); t = np.arange(48, 90, .01); Pt = o + t[:, None] * r; R = REL(Pt); ok = (np.abs(R[3]) < 6) & (R[2] > -6) & (R[2] < -.5); i = np.nonzero(ok)[0]; k = i[np.abs(R[2, i] - d).argmin()]; return Pt[k], s_ex(Pt[k]), float(R[3, k]), float(R[2, k])
for nom, S2 in (("photo haut .18", (33.4, 6.0)), ("photo bas .13", (34, 4.5)), ("mon rendu", (35.4, 9.6))):
    k = np.linalg.solve(J @ np.stack([y, n], 1), S2); h = np.hypot(*k); Y = (k[0] * y + k[1] * n) / h; Y *= np.sign(-Y[0]); A, B = REL((P + .3 * Y)[None])[:, 0], REL((P - .3 * Y)[None])[:, 0]
    print("%-15s y %.2f n %.2f h %.2f  vers la cabine : %s  de/d(-d) %.2f" % (nom, *k, h, Y.round(2), (A[3] - B[3]) / (B[2] - A[2])))
Yv = -y * np.sign(y[0]) ; A, B = REL((P + .3 * Yv)[None])[:, 0], REL((P - .3 * Yv)[None])[:, 0]; print("vrai cote de mon maillage : de/d(-d) %.2f" % ((A[3] - B[3]) / (B[2] - A[2])))
print("arete chant/face de la photo")
for px in ((228, 60), (220, 68), (212, 80), (205, 94), (200, 105), (195, 122), (191, 140), (187, 158), (183, 175), (180, 200), (176, 225)):
    print(px, " | ".join("d %.1f : s %6.2f e %5.2f (%.1f %.1f %.1f)" % (d, s, e, *Pt) for d in (-2.8, -3.1, -3.4, -3.7) for Pt, s, e, dd in [coupe2(px, d)]))
