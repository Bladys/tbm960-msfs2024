"""Camera de la photo XO125 (RIAT 2019) calee sur les centres de treize plaques rondes de l'aile gauche ; fleche de l'aile en vol comprise. Superpose les aretes du module."""
import sys; sys.dont_write_bytecode = True
sys.path[:0] = ["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile", "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"]
import numpy as np, cotes_aile as G
from PIL import Image, ImageDraw, ImageOps
from scipy.spatial.transform import Rotation as Ro
from scipy.optimize import least_squares
np.set_printoptions(suppress=True, precision=3, linewidth=170)
P = "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/TBM700A_XO125_RIAT2019_dessous_train_rentre_6720.jpg"; M = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/peau/"
im = Image.open(P); ex = im.getexif(); ifd = ex.get_ifd(0x8769); fo = ifd.get(37386); print("appareil", ex.get(272), "focale", fo, "equiv", ifd.get(41989))
e = lambda u, v: (1950 + u / 1.7, 1400 + v / 1.7); n = lambda u, v: (2150 + u / 1.7, 2150 + v / 1.7)
C = [((205.1, -152.3), e(332, 547)), ((190.0, -139.4), e(186, 700)), ((162.1, -138.9), e(322, 977)), ((149.9, -153.1), e(633, 1100)), ((136.1, -138.6), e(449, 1235)), ((124.9, -153.6), n(427, 71)), ((113.6, -137.9), n(212, 181)), ((93.1, -137.5), n(310, 384)), ((94.3, -154.3), n(594, 373)), ((75.1, -136.8), n(390, 560)), ((58.2, -136.5), n(470, 722)), ((41.4, -136.4), n(552, 886))]
xa = np.array([c[0] for c in C]); uv = np.array([c[1] for c in C]); X = np.stack([xa[:, 0], G.y_bas(xa[:, 0], xa[:, 1]), xa[:, 1]], 1)
F0 = float(fo) / 36.0 * 6720 if fo else 74000.0
def flex(X, k): X = np.atleast_2d(np.asarray(X, float)).copy(); d = np.maximum(X[:, 0] - 29.6, 0) / 200.0; X[:, 1] += k * d ** 2; return X
def proj(p, X, f): d = flex(X, p[6]) @ Ro.from_rotvec(p[:3]).as_matrix().T; z = np.exp(p[5]) + d[:, 2]; return np.stack([3360 + p[3] * 1000 + f * d[:, 0] / z * 1.0, 2240 + p[4] * 1000 + f * d[:, 1] / z], 1)
best = None
for f in ([F0] if fo else [30000, 74000, 150000]):
    for t in range(60):
        rg = np.random.default_rng(t); r0 = Ro.random(random_state=t).as_rotvec(); p0 = np.r_[r0, 0, 0, np.log(f / 10.0), 3.0]
        fun = lambda p: np.r_[(proj(p, X, f) - uv).ravel(), .15 * (p[6] - 4.0)]
        try: r = least_squares(fun, p0, max_nfev=300)
        except Exception: continue
        if best is None or r.cost < best[0]: best = (r.cost, r.x, f)
c, p, f = best; e_ = proj(p, X, f) - uv; rms = np.sqrt((e_ ** 2).mean()); print("cout", c, "rms px", rms, "f", f, "distance in", np.exp(p[5]), "fleche au bout (in)", p[6]); print(np.c_[xa, e_])
q = proj(p, X, f); s = np.linalg.norm(proj(p, X + [1, 0, 0], f) - q, axis=1), np.linalg.norm(proj(p, X + [0, 0, 1], f) - q, axis=1); print("echelle px/in : envergure", s[0].mean(), "corde", s[1].mean())
np.savez(M + "cam_riat.npz", p=p, f=f)
