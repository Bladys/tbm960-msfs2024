import sys; sys.dont_write_bytecode = True
from rayon_np import *
T, N = charge([f + "_LOD0.gltf" for f in ("TBM960_CAPOT", "TBM960_MOTEUR", "TBM960_PORTES", "TBM960_FUSELAGE", "TBM960_HELICE")])
T = np.stack([T[..., 0] / .0254, T[..., 1] / .0254, -T[..., 2] / .0254 - 3.85], -1)                       # pouces, station
def rayon(o, d, sauf=()):
    a, b, c = T[:, 0], T[:, 1], T[:, 2]; e1, e2 = b - a, c - a; h = np.cross(d, e2); D = (e1 * h).sum(1); D = np.where(np.abs(D) < 1e-12, np.nan, D); s = o - a; u = (s * h).sum(1) / D; q = np.cross(s, e1); v = (q @ d) / D; t = (e2 * q).sum(1) / D
    with np.errstate(invalid="ignore"): ok = (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-4)
    k = np.nonzero(ok)[0]; k = k[np.argsort(t[k])]; return [(round(float(t[i]), 2), N[i][:26]) for i in k[:6]]
print(len(T))
for x, y in ((16.5, 2.5), (17.3, 2.5), (15.7, 2.5), (16.5, 3.3), (16.5, 1.7), (17.5, 2.6), (18.3, 2.6), (15.0, 2.5), (16.5, 6), (16.5, -2)):
    print("vers l'avant depuis", (x, y, 40), [(round(40 - t, 2), n) for t, n in rayon(np.array([x, y, 40.0]), np.array([0, 0, -1.0]))])
for s in (25, 27, 29, 30, 31, 32, 34, 36): print("vers la gauche a s", s, [(round(t, 2), n) for t, n in rayon(np.array([0, 2.5, s * 1.0]), np.array([1.0, 0, 0]))])
