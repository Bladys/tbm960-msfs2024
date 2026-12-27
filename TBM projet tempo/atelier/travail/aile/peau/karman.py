"""raccord au karman : bord du karman (avion.blend) compare au bord de ma peau (peau.blend), dans le plan (a, y) de l'emplanture"""
import bpy, sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; IN = .0254
def bords(o, x0, tol):
    """aretes du bord libre d'un objet proches de |x| = x0"""
    me = o.data; M = np.array(o.matrix_world); V = np.array([v.co[:] for v in me.vertices]); V = (V @ M[:3, :3].T + M[:3, 3]) / IN; X = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1); n = {}
    for p in me.polygons:
        for k in p.edge_keys: n[k] = n.get(k, 0) + 1
    return X, [k for k, c in n.items() if abs(abs(X[k[0], 0]) - x0) < tol and abs(abs(X[k[1], 0]) - x0) < tol], n
bpy.ops.wm.open_mainfile(filepath=A[0]); K = []
for o in bpy.data.objects:
    if o.type != "MESH": continue
    X, E, n = bords(o, 29.6, .03); E = [e for e in E if X[e[0], 0] > 0]
    if len(E) > 5: a = np.array([[X[i], X[j]] for i, j in E]); print(o.name, len(E), "x %.3f..%.3f y %.2f..%.2f a %.2f..%.2f" % (a[..., 0].min(), a[..., 0].max(), a[..., 1].min(), a[..., 1].max(), a[..., 2].min(), a[..., 2].max()), "bord libre", sum(n[e] == 1 for e in E)); K.append((o.name, a))
np.save(A[2] + "/karman_bord.npy", np.concatenate([a for _, a in K])) if K else None
bpy.ops.wm.open_mainfile(filepath=A[1])
seg = np.concatenate([a for _, a in K])
def dist(q):
    a, b = seg[:, 0, 1:], seg[:, 1, 1:]; d = b - a; t = np.clip(((q - a) * d).sum(1) / np.maximum((d * d).sum(1), 1e-12), 0, 1); return np.linalg.norm(a + t[:, None] * d - q, axis=1).min()
for nom in ("AILE_EXTRADOS", "AILE_INTRADOS", "AILE_TALON"):
    o = bpy.data.objects[nom]; X, E, n = bords(o, 29.62, .004); E = [e for e in E if True]; S = np.array([[X[i], X[j]] for i, j in E]); D = []; W = []
    for s in S:
        for t in (0, .25, .5, .75, 1): q = s[0] + t * (s[1] - s[0]); D.append(dist(q[1:])); W.append(q)
    D, W = np.array(D), np.array(W)
    # on ne garde que l'arete exterieure (la plus proche du karman parmi peau et chant)
    from_skin = D < .11; d = D[from_skin]; w = W[from_skin]; i = np.argsort(-d)[:6]
    print(nom, len(E), "aretes ; ecart au bord du karman : max %.3f p95 %.3f moyenne %.3f in" % (d.max(), np.percentile(d, 95), d.mean()), "ecartes", int((~from_skin).sum())); print("   pires", [(round(float(d[k]), 3), np.round(w[k], 2).tolist()) for k in i])
