# projection sur N2PD (camera du contradicteur cam_n2.npy, pixels de seuil_n2pd.png) et sur l'agrandissement n2pd_seuil.png
import numpy as np, sys, os
from PIL import Image, ImageDraw
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
V = W + "fuselage/recherche/photos/vues/"
def rmat(w):
    t = np.linalg.norm(w); k = w / t; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
C0 = np.array([110., 752.]); Q = np.load(W + "relecture_fus/travail_cabine_contre/cam_n2.npy")
def proj(X, q=None):
    q = Q if q is None else q; R = rmat(q[:3]); Y = (np.asarray(X, float).reshape(-1, 3) - q[3:6]) @ R.T; f = np.exp(q[6]) * 1000; return np.c_[C0[0] + f * Y[:, 0] / Y[:, 2], C0[1] + f * Y[:, 1] / Y[:, 2]]
_f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reg_n2.npy")
def reg(nom="n2pd_seuil.png"):
    """similitude (echelle, dx, dy) entre seuil_n2pd.png et l'agrandissement, par correlation."""
    d = _f.replace(".npy", "_" + nom[:-4] + ".npy")
    if os.path.exists(d): return np.load(d)
    from scipy.signal import fftconvolve
    a = Image.open(V + "seuil_n2pd.png").convert("L"); b = Image.open(V + nom).convert("L"); best = None
    A = np.asarray(a, float)[60:, 40:]
    for s in np.arange(2.55, 2.95, .01):
        t = np.asarray(b.resize((int(b.width / s), int(b.height / s)), Image.LANCZOS), float)[12:, 14:]; t = t - t.mean(); n = np.sqrt((t ** 2).sum())
        c = fftconvolve(A - A.mean(), t[::-1, ::-1], mode="valid"); m = fftconvolve(A, np.ones_like(t), mode="valid") / t.size; e = fftconvolve(A ** 2, np.ones_like(t), mode="valid") - t.size * m ** 2; r = c / (n * np.sqrt(np.maximum(e, 1)))
        i, j = np.unravel_index(r.argmax(), r.shape)
        if best is None or r[i, j] > best[0]: best = (r[i, j], s, j + 40 - 14, i + 60 - 12)
    print(nom, "correlation %.3f echelle %.3f origine (%d, %d)" % best); np.save(d, np.array(best[1:])); return np.array(best[1:])
if __name__ == "__main__": print(reg()); print(reg("n2pd_rampe.png")); print(reg("n2pd_marches.png")); print("camera", Q[3:6], np.exp(Q[6]) * 1000)
