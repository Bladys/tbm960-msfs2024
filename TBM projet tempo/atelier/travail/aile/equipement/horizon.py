# F-HEGM : ligne d'horizon du capot et de l'aile, photo contre modèle (peau analytique et cylindre du capot), et bord de la langue
import os, sys, json, math, numpy as np
from PIL import Image
sys.path.insert(0, os.environ["FDW"]); sys.path.insert(0, os.environ["FDW"] + "/../commun")
import cotes_aile as G
norme = lambda v: np.asarray(v, float) / np.linalg.norm(v)
CABRE, ROULIS = math.radians(2.3), math.radians(7.5); UR = np.array([0.0, math.sin(CABRE), math.cos(CABRE)]); _e = np.array([-math.sin(ROULIS), math.cos(ROULIS), 0.0]); EY = norme(_e - (_e @ UR) * UR); EX = np.cross(EY, UR); M3 = np.stack([EX, EY, UR], 1); OR = np.array([178.0, -4.26, -129.35])
loc = lambda P: (np.atleast_2d(np.asarray(P, float)) - OR) @ M3; mon = lambda L: OR + np.atleast_2d(np.asarray(L, float)) @ M3.T
C = json.load(open("cams.json"))["hegm"]; R = np.array(C["R"]); POS = np.array(C["pos"]) + (0, .02, -.47)
def px(P): q = (np.atleast_2d(P) - POS) @ R.T; return np.stack([C["cx"] + C["f"] * q[:, 0] / q[:, 2], C["cy"] + C["f"] * q[:, 1] / q[:, 2]], 1)
yh = lambda x, a: np.asarray(G.y_haut(np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(a, float)))).ravel()
if __name__ == "__main__":
    im = np.asarray(Image.open("H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/TBM910_F-HEGM_2018-05-28_radome_boudin_cloison_5760.jpg").convert("L"), float)
    X, A = np.meshgrid(np.arange(174, 200, .1), np.linspace(-156, -134, 111)); Q = px(np.stack([X.ravel(), yh(X.ravel(), A.ravel()), A.ravel()], 1)); z = np.linspace(-14.2, 1, 153); ph = np.radians(np.linspace(-30, 60, 181)); PH, ZZ = np.meshgrid(ph, z); T = px(mon(np.stack([5.9 * np.sin(PH.ravel()), 5.9 * np.cos(PH.ravel()), ZZ.ravel()], 1)))
    print("colonne : horizon photo | peau modèle (écart px) | cylindre du capot (écart px)")
    for x in range(3180, 3860, 40):
        col = im[1130:1290, x - 1:x + 2].mean(1); g = np.convolve(col, [1, 1, 1, 0, -1, -1, -1], "valid"); y0 = 1130 + 3 + g[:].argmax() if g.max() > 0 else np.nan
        s = Q[np.abs(Q[:, 0] - x) < 6]; t = T[np.abs(T[:, 0] - x) < 6]; ys = s[:, 1].min() if len(s) else np.nan; yt = t[:, 1].min() if len(t) else np.nan
        b = mon(np.stack([5.9 * np.sin(PH.ravel()), 5.9 * np.cos(PH.ravel()), ZZ.ravel()], 1))[np.abs(T[:, 0] - x) < 6]; ab = b[t[:, 1].argmin()] if len(t) else (np.nan,) * 3
        print("%d  %.0f | %.1f (%.1f) | %.1f (%.1f)  crête en a %.1f" % (x, y0, ys, ys - y0, yt, yt - y0, ab[2]))
    print("échelle : px par pouce en y au bout de la langue", np.round((px(np.array([[178, 1.6, -141.0]])) - px(np.array([[178, 1.5, -141.0]]))) * 10, 1))
