# compare un export sans ses faces cachees a l'export complet, depuis des points tires au hasard : pixels ou il manque une face. usage : trous_faces.py <model complet> <model allege> <niveau> <points> <graine>
import sys, numpy as np, time
from gl import *; from rast import *
A, B, l, n, g = sys.argv[1] + "/", sys.argv[2] + "/", int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); R = np.random.default_rng(g); IN = .0254
F = {k: 0.0 for k in ('PORTE_CABINE', 'PORTE_PILOTE', 'TRAPPE_GPU', 'ISSUE_SECOURS', 'TRAPPE_OXYGENE', 'PORTE_COFFRE')}; F.update(GOUVERNE_DIRECTION=.5, GOUVERNE_PROFONDEUR=.5, COMPENSATEUR_DIRECTION=.5, COMPENSATEUR_PROFONDEUR=.5)
O = dict(F, **{k: 1.0 for k in ('PORTE_CABINE', 'PORTE_PILOTE', 'TRAPPE_GPU', 'TRAPPE_OXYGENE', 'PORTE_COFFRE')})
ga, gb = G('FUSELAGE', l, A), G('FUSELAGE', l, B); t0 = time.time(); tot = []
def points(genre):
    if genre == "cabine": return np.array([R.uniform(-15, 15), R.uniform(-2, 30), R.uniform(-262, -122)]) , F
    if genre == "dehors":
        u = R.normal(size=3); u /= np.linalg.norm(u); return np.array([0, 5, -215.]) + u * np.array([110, 100, 230.]) * R.uniform(.75, 1.6), F
    k = R.integers(3); c = [np.array([26, 6, -217.]), np.array([26, 6, -128.]), np.array([24, -2, -85.])][k]; return c + np.array([R.uniform(-6, 70), R.uniform(-35, 45), R.uniform(-45, 45)]), O
for genre in ("cabine", "dehors", "ouvert"):
    pose = F if genre != "ouvert" else O; pa, pb = ga.prims(pose, lambda n: not n.startswith('GPU_CABLE')), gb.prims(pose, lambda n: not n.startswith('GPU_CABLE'))
    for k in range(n):
        p, _ = points(genre); cible = np.array([R.uniform(-10, 10), R.uniform(-5, 25), np.clip(p[2] + R.uniform(-60, 60), -380, -75)]) if genre != "cabine" else p + R.normal(size=3)
        c = cam(p * IN, cible * IN, 75, 420, 420); a = rendre(pa, c, mode='z' if False else 'tex', tt=64, dos=TEX); b = rendre(pb, c, tt=64)
        za, zb = a[2].reshape(420, 420), b[2].reshape(420, 420); m = zb > za + .0008; m &= np.isfinite(za); s = int(m.sum()); tot.append((genre, s))
        if s > 60:
            yx = np.argwhere(m); y, x = np.median(yx, 0).astype(int); y, x = yx[np.argmin(np.abs(yx - [y, x]).sum(1))]; z = za[y, x]; w = c['o'] + z * (c['f'] + c['r'] * (x + .5 - 210) / c['foc'] - c['u'] * (y + .5 - 210) / c['foc']); print("%-7s oeil %s : %5d pixels sans face, vers %s po" % (genre, np.round(p).astype(int), s, np.round(w / IN, 1)), flush=True)
for q in ("cabine", "dehors", "ouvert"):
    v = np.array([s for g_, s in tot if g_ == q]); print("%s : %d points, mediane %d, moyenne %.0f, maxi %d pixels sur 176400" % (q, len(v), np.median(v), v.mean(), v.max()))
print("%.0f s" % (time.time() - t0))
