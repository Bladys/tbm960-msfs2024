import bpy, sys, numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1]); IN = .0254
def pts(o):
    v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); M = np.array(o.matrix_world); v = (v @ M[:3, :3].T + M[:3, 3]) / IN
    # echantillonne aussi les aretes longues
    e = np.array([tuple(k.vertices) for k in o.data.edges]); A, B = v[e[:, 0]], v[e[:, 1]]; L = np.linalg.norm(B - A, axis=1); X = [v]
    for t in (.2, .4, .6, .8): X.append((A + (B - A) * t)[L > .5])
    v = np.vstack(X); return np.c_[v[:, 0], v[:, 2], -3.85 + v[:, 1]]
def corridor(p, a, b, r0, r1):
    a, b = np.array(a), np.array(b); d = b - a; t = np.clip(((p[:, :2] - a) @ d) / (d @ d), 0, 1); q = a + t[:, None] * d; return np.linalg.norm(p[:, :2] - q, axis=1) < r0 + (r1 - r0) * t
D, C, A = (4.4, .85), (7.2, 10.15), (13.45, 5.0)
for o in bpy.data.objects:
    if o.type != "MESH" or not len(o.data.vertices) or o.name in ("COURROIES", "DEMARREUR_GENERATEUR", "ALTERNATEUR_SECOURS", "COMPRESSEUR_CLIM", "BRAS_TENDEUR", "GAINES_ANTIFEU", "GAINES_ANNELEES", "TRESSES", "RUBANS_BATI", "BATI_MOTEUR", "TUBES_PRELEVEMENT", "COLLIERS_DURITES"): continue
    p = pts(o)
    for n, m in (("poulie", np.linalg.norm(p[:, :2] - np.array(D), axis=1) < 2.7), ("vers compresseur", corridor(p, D, C, 2.75, 2.6)), ("vers alternateur", corridor(p, D, A, 2.7, 1.6))):
        q = p[m]; q = q[(q[:, 2] > 58) & (q[:, 2] < 66)]
        if len(q): print("%-22s %-18s s %.2f a %.2f   (90e centile %.2f)  y %.1f..%.1f x %.1f..%.1f" % (o.name, n, q[:, 2].min(), q[:, 2].max(), np.percentile(q[:, 2], 90), q[:, 1].min(), q[:, 1].max(), q[:, 0].min(), q[:, 0].max()))
o = bpy.data.objects["BOITIER_ACCESSOIRES"]; p = pts(o)
for x0, y0 in ((4.4, .85), (6.5, 1.8), (7.8, 2.4), (8.4, 3.0), (5.0, 4.0), (5.6, 6.0), (2.5, 3.0), (6.5, -1.0)):
    q = p[np.linalg.norm(p[:, :2] - np.array((x0, y0)), axis=1) < .9]; print("AGB pres de (%.1f, %.1f) : s max %s" % (x0, y0, np.round(np.sort(q[:, 2])[-3:], 2) if len(q) else "-"))
