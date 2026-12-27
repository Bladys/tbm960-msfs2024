"""ecart en mm entre le contour du maillage construit et les gabarits : rail externe sur la photo redressee (bord clair-sombre), rail interne sur les traits de la figure 7.2.5 C"""
import sys; sys.dont_write_bytecode = True; sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile")
import numpy as np, mouv_aile_mecavolet as V; from PIL import Image; from scipy import ndimage as N
D = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/mecavolet/ref/"
def echant(C, pas):
    C = np.array([q[:2] for q in C], float); P = []; n = []
    for a, b in zip(C, np.roll(C, -1, 0)):
        l = np.linalg.norm(b - a); k = max(1, int(l // pas)); u = (b - a) / max(l, 1e-9)
        for i in range(k): P.append(a + (b - a) * (i + .5) / k); n.append((u[1], -u[0]))
    return np.array(P), np.array(n)
A = np.array(Image.open(D + "g_ext.png").convert("L")).astype(float); A = N.gaussian_filter(A, 1.2); T = lambda P: np.stack([1160 - 3 * P[:, 1], 850 + 3 * P[:, 0]])
def bord(C, nom, sens, port=7.0):
    P, n = echant(C, 4.0); w = np.arange(-port, port + .01, 1 / 6); L = np.stack([N.map_coordinates(A, T(P + n * d), order=1, mode="nearest") for d in w], 1); g = np.gradient(L, axis=1) * -sens; i = g.argmax(1); ok = g[np.arange(len(P)), i] > 6; e = w[i][ok]; print("%-22s %3d points nets sur %3d : ecart median %+.2f mm, |ecart| median %.2f, 90 %% sous %.2f mm" % (nom, ok.sum(), len(P), np.median(e), np.median(np.abs(e)), np.quantile(np.abs(e), .9)))
bord(V.RE["contour"], "E contour", 1); bord(V.RE["glissiere"], "E glissiere", -1)
for g, s, h, r in V.RE["trous"]:
    if r > 7: bord(V.rond(s, h, r, 48), "E trou %s %d,%d" % (g, s, h), -1, 5.0)
B = np.array(Image.open(D + "g_int.png").convert("RGB")).astype(int); m = (B.max(2) < 90) & (B.max(2) - B.min(2) < 12); m[:80] = False; dt = N.distance_transform_edt(~m) / 1.738; ti = lambda P: np.stack([1165 - 1.738 * P[:, 1], 696 + 1.738 * P[:, 0]])
for nom, C in (("I contour", V.RI["contour"]), ("I glissiere", V.RI["glissiere"]), ("I moyens et arriere", V.rond(150, 363, 8, 24) + V.rond(172, 347, 8, 24))):
    P, _ = echant(C, 4.0); e = N.map_coordinates(dt, ti(P), order=1); s = P[:, 0]
    for z, k in (("s > 60", s > 60), ("-60 < s < 60", (s > -60) & (s <= 60)), ("s < -60", s <= -60)):
        if k.sum() > 5: print("%-20s %-13s %3d points : distance au trait le plus proche mediane %.1f mm, 90 %% sous %.1f mm" % (nom, z, k.sum(), np.median(e[k]), np.quantile(e[k], .9)))
