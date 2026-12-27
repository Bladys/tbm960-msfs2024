from raster import *
def keys(s):
    q = np.round(s.X / 2e-4).astype(np.int64)
    v = (q[:, :, 0] * 1000003 + q[:, :, 1]) * 1000003 + q[:, :, 2]
    i = np.argmin(v, axis=1)
    r = np.stack([np.take_along_axis(v, ((i + k) % 3)[:, None], 1)[:, 0] for k in range(3)], 1)    # meme sens garde
    return [a.tobytes() + n.encode() for a, n in zip(r, s.node)]
r = Scene(refg()); n = Scene(newg())
FIX = ('FUSELAGE_MESH','EMPENNAGE_MESH','PORTES_MESH','CABINE_MESH')
for s in (r, n): s.node = np.where(np.isin(s.node, FIX), 'FIXE', s.node)
kn = set(keys(n)); m = np.array([k not in kn for k in keys(r)])
# seconde chance : meme centre a 0,3 mm
cn = {}
for c, nd, N in zip(np.round(n.X.mean(1) / 5e-4).astype(np.int64), n.node, n.N): cn.setdefault((tuple(c), nd), []).append(N)
idx = np.nonzero(m)[0]; cc = np.round(r.X.mean(1) / 5e-4).astype(np.int64)
for i in idx:
    for N in cn.get((tuple(cc[i]), r.node[i]), []):
        if np.dot(N, r.N[i]) > 0 and abs(np.linalg.norm(N) - np.linalg.norm(r.N[i])) < .05 * np.linalg.norm(r.N[i]) + 1e-9: m[i] = False; break
A = np.linalg.norm(r.N, axis=1) / 2
print("ref", len(r.X), "new", len(n.X), "retires", int(m.sum()), "aire", round(float(A[m].sum()), 2), "m2")
import collections
c = collections.Counter(); a = collections.Counter()
for mm, nd, ar in zip(r.mat[m], r.node[m], A[m]): c[mm] += 1; a[nd] += ar
print(c.most_common()); print([(k, round(float(v), 3)) for k, v in a.most_common(25)])
np.save("retire.npy", m)
