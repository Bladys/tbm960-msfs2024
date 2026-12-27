import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from mes8 import *
def ray(n, uv): o, d = rayon(n, [uv]) if n in "EBDAF" else cales.rayon2(n, [uv]); return np.asarray(o, float), d[0] / np.linalg.norm(d[0])
def tr(n1, u1, n2, u2):
    o1, d1 = ray(n1, u1); o2, d2 = ray(n2, u2); A = np.stack([d1, -d2], 1); s = np.linalg.lstsq(A, o2 - o1, rcond=None)[0]; p, q = o1 + s[0] * d1, o2 + s[1] * d2; return (p + q) / 2, np.linalg.norm(p - q) * MM
def L(P): d = (np.asarray(P) - O) * MM; return np.array([d[0], d @ E_V, d @ E_N]).round(1)
def T2(t, *a): P, g = tr(*a); print("%-34s H %s  pont (x,v,n) %s  ecart %.1f" % (t, P.round(2), L(P), g))
j = lambda u, v: (280 + u / 2.3, v / 2.3); z = lambda u, v: (280 + u / 2.3, 150 + v / 2.3)
T2("palette haut J/B", "J", j(930, 127), "B", (3630, 2140)); T2("palette bas J/B", "J", j(903, 235), "B", (3630, 2385)); T2("palette bas g J/B", "J", j(882, 232), "B", (3513, 2365)); T2("palette bas d J/B", "J", j(957, 210), "B", (3742, 2365)); T2("creux J/B", "J", j(930, 190), "B", (3630, 2290))
T2("palette haut J/D", "J", j(930, 127), "D", (2681.9, 2564)); T2("palette bas J/D", "J", j(903, 235), "D", (2682, 2625))
print("J : porte, points du pont", dk2("J", [j(903, 240), j(925, 238), j(968, 265), j(965, 297), j(945, 296), j(920, 255)]).tolist())
print("Z : porte", dk2("Z", [z(975, 795), z(1045, 820), z(1035, 850), z(1010, 885), z(985, 925), z(975, 960), z(880, 1038), z(855, 1028), z(850, 1010), z(930, 940)]).tolist())
print("Z : palette (TO) sur hauteurs", {h: dk2("Z", [z(850, 850), z(885, 805), z(985, 880), z(960, 930), z(905, 865)], h).tolist() for h in (10, 20, 30)})
print("V : porte", dk2("V", [(130 + u / 2.4, v / 2.4) for u, v in [(1060, 510), (1095, 505), (1110, 545), (1140, 570), (1148, 635), (1125, 640), (1110, 600), (1075, 570)]]).tolist())
