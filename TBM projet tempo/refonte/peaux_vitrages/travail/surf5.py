import sys, os, time, numpy as np
sys.dont_write_bytecode = True
SF = sys.argv[1]; SORT = sys.argv[2]; sys.path[:0] = [SF, os.path.dirname(SF)]
import surface_fuselage as S, surface_lisse as SL
from PIL import Image
t0 = time.time(); z = np.load(os.path.join(SORT, "surf_S.npz")); th, a = z["th"], z["a"]; TH, A = np.meshgrid(th, a, indexing="ij"); r = SL.rayon(TH, A); print("rayon %.1f s" % (time.time() - t0)); P = np.stack([r * np.sin(TH), S.YC(A) + r * np.cos(TH), A], -1); E = (np.linalg.norm(P - z["P"], axis=2)) * np.sign(np.linalg.norm(P[..., :2], axis=2) - np.linalg.norm(z["P"][..., :2], axis=2)) * 25.4
N = SL.normale(TH, A); np.savez(os.path.join(SORT, "surf_L.npz"), th=th, a=a, P=P.astype(np.float32), N=N.astype(np.float32)); print("%.1f s" % (time.time() - t0))
for (t0_, t1_), (a0, a1) in [((0, 74), (-73, -96)), ((74, 100), (-73, -96)), ((100, 125), (-73, -96)), ((125, 180), (-73, -100)), ((0, 74), (-96, -156)), ((74, 125), (-96, -156)), ((125, 146), (-100, -156)), ((146, 180), (-100, -170)), ((0, 180), (-156, -175)), ((0, 180), (-175, -364))]:
    m = (th >= np.radians(t0_)) & (th <= np.radians(t1_)); n = (a <= a0) & (a >= a1); e = E[np.ix_(m, n)]; print("theta %3d-%3d a %4d..%4d : ecart max %.2f mm, p95 %.2f, moyen %.3f" % (t0_, t1_, a0, a1, np.abs(e).max(), np.percentile(np.abs(e), 95), np.abs(e).mean()))
v = np.clip(E[::2, ::4] / 1.0, -1, 1); I = np.stack([np.clip(1 + np.minimum(v, 0), 0, 1), 1 - np.abs(v), np.clip(1 - np.maximum(v, 0), 0, 1)], -1); Image.fromarray((I * 255).astype(np.uint8)).resize((1160, 720), 0).save(os.path.join(SORT, "ecart_L_S.png"))
