import sys, os
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(ICI), "src", "fuselage"))
import bpy, numpy as np, cotes_fuselage as F, tolerie as T
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
noms = [n for n in ("pilote",) if n]; k = c = None
for n in noms:
    try: k, c = F.contour(n); print("contour", n, len(c)); break
    except Exception as e: print("non", n, repr(e)[:80])
if k is None:
    print([x for x in dir(F) if "ORTE" in x or "ontour" in x]); raise SystemExit
c = T.direct(c); X = k.point(c); i = np.argsort(X[:, 1]); print("etendue", X.min(0), X.max(0))
for q in X[::max(1, len(X) // 40)]: print(np.round(q, 2).tolist(), end=" ")
print()
def dist(P):
    a = c; b = np.roll(c, -1, 0); d = b - a; t = np.clip(((P[:, None] - a) * d).sum(2) / (d * d).sum(1), 0, 1); q = a + t[..., None] * d; e = np.linalg.norm(P[:, None] - q, axis=2); j = e.argmin(1); n = d[j]; w = P - a[j]; s = n[:, 0] * w[:, 1] - n[:, 1] * w[:, 0]; return np.where(s > 0, -1, 1) * e.min(1)
for o in bpy.data.objects:
    if o.type != "MESH" or not o.name.startswith(("PP_", "CABINE_PAROIS", "CABINE_PLANCHER", "MP_", "VITRE_PILOTE")): continue
    me = o.data; v = np.empty(3 * len(me.vertices)); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) / .0254; h = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1); h = h[(h[:, 0] > 15) & (h[:, 1] < 12)]
    if not len(h): continue
    P = k.de_points(h); N = k.normale(P); d = ((h - k.point(P)) * N).sum(1); g = (d > -.55) & (d < .0)
    if g.any():
        for nom, z in (("avant", h[:, 2] > -125), ("arriere", h[:, 2] < -138), ("bas", (h[:, 2] <= -125) & (h[:, 2] >= -138))):
            m = g & z
            if m.any(): e = dist(P[m]); print("%-24s %-8s n %5d  dehors du contour max %.2f  (d %.2f..%.2f)" % (o.name, nom, m.sum(), e.max(), d[m].min(), d[m].max()), "en", np.round(h[m][e.argmax()], 1).tolist())
