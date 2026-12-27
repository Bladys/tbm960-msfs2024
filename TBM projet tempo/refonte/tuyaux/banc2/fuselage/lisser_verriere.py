# adoucit la table du pare-brise autour de ses coins mesures : l'ajustement y laissait un petit pincement (courbure 10 a 20 deg/po), visible dans les reflets.   python lisser_verriere.py <dossier src> [sigma_po]
import sys, os, numpy as np
from scipy.ndimage import gaussian_filter1d as g
D = sys.argv[1]; s = float(sys.argv[2]) if len(sys.argv) > 2 else 1.6; Y0 = 3.0
f = os.path.join(D, "verriere.npz"); z = dict(np.load(f)); T, A, R = z["th"], z["a"], z["R"]; r0 = 25.0; pt, pa = (T[1] - T[0]) * r0, A[1] - A[0]
COINS = [(2.6, 19.63, -96.65), (2.7, 32.2, -122.0), (19.2, 28.1, -128.2), (24.9, 15.1, -107.05)]; u = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
E = np.pad(R, ((40, 0), (0, 0)), mode="reflect"); L = g(g(E, s / pt, axis=0, mode="nearest"), s / pa, axis=1, mode="nearest")[40:]
w = np.zeros(R.shape)
for x, y, a in COINS: t = np.arctan2(x, y - Y0); d = np.hypot((T[:, None] - t) * r0, A[None] - a); w = np.maximum(w, u((7.0 - d) / 5.0))
couture = np.interp(T, z["sth"], z["sa"])[:, None] - A[None]; w *= np.where(T[:, None] <= z["sth"][-1] + .02, u((couture - .5) / 3.0), 1.0)      # rien a la couture basse du cadre : la surface y rejoint le nez
N = R + (L - R) * w; d = N - R; i, j = np.unravel_index(np.abs(d).argmax(), d.shape); print("ecart le plus grand %.3f po a theta %.0f, a %.1f" % (d[i, j], np.degrees(T[i]), A[j])); z["R"] = N; np.savez_compressed(f, **z)
