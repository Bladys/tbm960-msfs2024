"""Jours entre mes formes basses et celles de `coque` : rien derriere = magenta. Vue depuis l'oeil vers un point (pouces H), champ en degres."""
import runpy, numpy as np, sys, io, contextlib, math, time
from PIL import Image
b = io.StringIO()
with contextlib.redirect_stdout(b): Q = runpy.run_path("verif.py", run_name="__main__")
S = Q["S"]; OUT = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
z = np.load("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail/nappes.npz", allow_pickle=True); TR, CL = [], []
rng = np.random.default_rng(4)
for f in z.files:
    if not f.endswith("_b_v"): continue
    i = f[:-4]; v = np.asarray(z[i + "_b_v"], float); q = np.asarray(z[i + "_b_q"], int)
    if not len(q): continue
    t = np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); TR.append(v[t]); c = np.array([170, 165, 150]) * (.75 + .25 * rng.random()); CL.append(np.tile(c, (len(t), 1)))
for n, (V, K) in S.items(): TR.append(V[K] / 25.4); c = np.array([60, 90, 130]) * (.7 + .6 * rng.random()); c = np.array([210, 60, 50]) if n == "DIS_COFFRET" else c; CL.append(np.tile(c, (len(K), 1)))
TR = np.concatenate(TR); CL = np.concatenate(CL)
def vue(oeil, vers, champ, nom, W=900, H=640):
    o = np.array(oeil, float); f = np.array(vers, float) - o; f /= np.linalg.norm(f); r = np.cross(np.array([0, 1.0, 0]), f); r /= np.linalg.norm(r); 
    # repere H : x a gauche, y haut, a vers le nez ; droite de l'oeil = -x quand on regarde +a
    d = np.cross(f, np.array([0, 1.0, 0])); d /= np.linalg.norm(d); d = d if (d @ np.array([-1.0, 0, 0])) * f[2] > 0 or abs(f[2]) < .2 and (d @ np.array([0, 0, 1.0])) * f[0] > 0 else -d; u = np.cross(d, f); u = u if u[1] > 0 else -u; k = W / 2 / math.tan(math.radians(champ / 2)); P = TR - o; X, Y, Z = P @ d, P @ u, P @ f; B = np.full((H, W), 1e9); I = np.zeros((H, W, 3), np.uint8); I[:] = (255, 0, 255); N = np.cross(TR[:, 1] - TR[:, 0], TR[:, 2] - TR[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]; om = np.abs((N * f).sum(1)) * .6 + .4
    ok = (Z > .3).all(1); x = W / 2 + k * X / np.maximum(Z, .3); y = H / 2 - k * Y / np.maximum(Z, .3); x0, x1, y0, y1 = np.floor(x.min(1)), np.ceil(x.max(1)), np.floor(y.min(1)), np.ceil(y.max(1)); ok &= (x1 >= 0) & (x0 < W) & (y1 >= 0) & (y0 < H); ar = (x[:, 1] - x[:, 0]) * (y[:, 2] - y[:, 0]) - (y[:, 1] - y[:, 0]) * (x[:, 2] - x[:, 0]); ok &= np.abs(ar) > 1e-9
    for i in np.nonzero(ok)[0]:
        a0, a1, b0, b1 = max(int(x0[i]), 0), min(int(x1[i]), W - 1), max(int(y0[i]), 0), min(int(y1[i]), H - 1); gx, gy = np.meshgrid(np.arange(a0, a1 + 1) + .5, np.arange(b0, b1 + 1) + .5); q = ((x[i, 1] - gx) * (y[i, 2] - gy) - (y[i, 1] - gy) * (x[i, 2] - gx)) / ar[i]; r_ = ((x[i, 2] - gx) * (y[i, 0] - gy) - (y[i, 2] - gy) * (x[i, 0] - gx)) / ar[i]; s = 1 - q - r_; m = (q >= -1e-6) & (r_ >= -1e-6) & (s >= -1e-6)
        if not m.any(): continue
        iz = q / Z[i, 0] + r_ / Z[i, 1] + s / Z[i, 2]; zz = np.where(m, 1 / np.maximum(iz, 1e-9), 1e9); D = B[b0:b1 + 1, a0:a1 + 1]; g = zz < D; D[g] = zz[g]; I[b0:b1 + 1, a0:a1 + 1][g] = np.clip(CL[i] * om[i], 0, 255).astype(np.uint8)
    Image.fromarray(I).save(OUT + nom); print(nom, "fond visible : %d px sur %d" % (int((B > 1e8).sum()), W * H)); yy, xx = np.nonzero(B > 1e8); D = f[None] + ((xx + .5 - W / 2) / k)[:, None] * d + ((H / 2 - yy - .5) / k)[:, None] * u; q = o + D * ((-115.28 - o[2]) / D[:, 2])[:, None]; m = (q[:, 0] < -20.5) & (q[:, 0] > -25) & (q[:, 1] < 2.5) & (q[:, 1] > -13) & (D[:, 2] > 0)
    if m.any():
        q = q[m]
        for y0 in np.arange(-12, 2.5, .5):
            s = (q[:, 1] >= y0) & (q[:, 1] < y0 + .5)
            if s.any(): print("   plan a -115,28 : y %5.1f a %5.1f : x de %6.2f a %6.2f  (%d px)" % (y0, y0 + .5, q[s, 0].min(), q[s, 0].max(), s.sum()))
    return B
if __name__ == "__main__":
    vue((11.4, 25.2, -135), (-21.5, -4, -118), 30, "jour_pil.png"); vue((-11.4, 25.2, -135), (-21.5, -4, -118), 60, "jour_cop.png"); vue((-6, 15, -128), (-21.5, -4, -117), 45, "jour_pres.png"); vue((-6, 10, -122), (-21.5, 0, -116.5), 30, "jour_coin.png")
