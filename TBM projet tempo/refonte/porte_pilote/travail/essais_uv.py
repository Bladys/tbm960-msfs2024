import sys, os
sys.dont_write_bytecode = True
SF, src = sys.argv[sys.argv.index("--") + 1:][:2]; os.environ.setdefault("PP_CACHE", "1")
for p in (os.path.dirname(SF), SF): sys.path.insert(0, p)
import bpy, bmesh, numpy as np, time
import fonte as C, pieces_fus_porte_pilote as M
from geo import VERS_BLENDER, IN
bpy.ops.wm.open_mainfile(filepath=src)
def lit(o):
    me = o.data; n = len(me.polygons); F_ = np.empty(n * 3, np.int32); me.loops.foreach_get("vertex_index", F_); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); return V.reshape(-1, 3) / IN, F_.reshape(-1, 3).astype(np.int64)
def etir(V, F_, u):
    a, b, c = V[F_[:, 0]], V[F_[:, 1]], V[F_[:, 2]]; e1, e2 = b - a, c - a; A = np.linalg.norm(np.cross(e1, e2), axis=1) / 2; l1 = np.maximum(np.linalg.norm(e1, axis=1), 1e-9); x2 = (e1 * e2).sum(1) / l1; y2 = np.sqrt(np.maximum((e2 * e2).sum(1) - x2 ** 2, 1e-12)); J1 = (u[:, 1] - u[:, 0]) / l1[:, None]; J2 = (u[:, 2] - u[:, 0] - J1 * x2[:, None]) / y2[:, None]
    p, q, r = (J1 * J1).sum(1), (J2 * J2).sum(1), (J1 * J2).sum(1); g = np.sqrt(np.maximum((p - q) ** 2 + 4 * r * r, 0)); return np.sqrt((p + q + g) / 2), np.sqrt(np.maximum((p + q - g) / 2, 0)), A
def iles(o):
    # ilots reels, par UV partagees
    me = o.data; n = len(me.polygons); V, F_ = lit(o); u = np.empty(6 * n); me.uv_layers.active.data.foreach_get("uv", u); u = u.reshape(-1, 3, 2); k = np.c_[F_.ravel(), np.round(u.reshape(-1, 2) * 1e6)].astype(np.int64); _, w = np.unique(k, axis=0, return_inverse=True); w = w.reshape(-1); ns = w.max() + 1; w3 = w.reshape(-1, 3); lab = np.arange(ns)
    while True:
        m = lab[w3].min(1); l2 = lab.copy(); [np.minimum.at(l2, w3[:, i], m) for i in range(3)]; l2 = l2[l2]
        if (l2 == lab).all(): break
        lab = l2
    return V, F_, u, lab[w3[:, 0]], ns
def essai(o, D, poids, tours, seuil, methode, trous, montre=False):
    me = o.data; V, F_ = lit(o); n = len(F_); L, (i, j) = C._regions(V, F_, D, tours, poids); a, b, c = V[F_[:, 0]], V[F_[:, 1]], V[F_[:, 2]]; A = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
    for _ in range(8):
        lab = np.arange(n); m = L[i] == L[j]; p, q = i[m], j[m]
        while True:
            k = np.minimum(lab[p], lab[q]); l2 = lab.copy(); np.minimum.at(l2, p, k); np.minimum.at(l2, q, k); l2 = l2[l2]
            if (l2 == lab).all(): break
            lab = l2
        petit = np.bincount(lab, A, n)[lab] < seuil; w = (petit[i] | petit[j]) & (lab[i] != lab[j])
        if not w.any(): break
        vu = {}
        for u, v in np.r_[np.c_[i[w], j[w]], np.c_[j[w], i[w]]]:
            if petit[u]: vu.setdefault(lab[u], []).append(L[v])
        for u, g in vu.items(): L[lab == u] = max(set(g), key=g.count)
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    for e in bm.edges: f = e.link_faces; e.seam = bool(len(f) != 2 or lab[f[0].index] != lab[f[1].index])
    bm.to_mesh(me); bm.free()
    if not me.uv_layers: me.uv_layers.new(name="UVMap")
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.unwrap(method=methode, fill_holes=trous, correct_aspect=False, margin=0.0); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode="OBJECT")
    V, F_, u, il, ns = iles(o); s1, s0, A = etir(V, F_, u); mo = np.sqrt((s1 * s0 * A).sum() / A.sum()); s1, s0 = s1 / mo, s0 / mo; T = lambda s, q: (lambda t: s[t][np.searchsorted(np.cumsum(A[t]) / A.sum(), q)])(np.argsort(s)); r = s1 / np.maximum(s0, 1e-6)
    print("%-18s p%.2f t%d s%.2f %-16s trous=%d : %3d ilots %5d sommets ; echelle %.2f a %.2f ; hors .7-1.4 %.1f %% ; hors .85-1.18 %.1f %%" % (o.name, poids, tours, seuil, methode, trous, len(np.unique(il)), ns, T(s0, .02), T(s1, .98), 100 * A[(s0 < .7) | (s1 > 1.4)].sum() / A.sum(), 100 * A[(s0 < .85) | (s1 > 1.18)].sum() / A.sum()), flush=True)
    if montre:
        X = []
        for k in np.unique(il): w = il == k; mau = A[w & ((s0 < .7) | (s1 > 1.4))].sum(); X.append((mau, A[w].sum(), w.sum(), s0[w].min(), s1[w].max(), (V[F_[w]].mean(1) * A[w][:, None]).sum(0) / A[w].sum()))
        for x in sorted(X, key=lambda x: -x[0])[:7]: print("      aire %.1f dont mauvais %.1f, %d tri, echelle %.2f a %.2f, centre H %s" % (x[1], x[0], x[2], x[3], x[4], np.round((VERS_BLENDER[:3, :3].T @ x[5]), 1)))
if __name__ == "__main__" and "essais_uv.py" in " ".join(sys.argv):
    R3 = VERS_BLENDER[:3, :3]; DA = C.DIRECTIONS / np.linalg.norm(C.DIRECTIONS, axis=1, keepdims=True) @ R3.T; DP = M.directions_() @ R3.T
    for nom in ("PP_GARNITURE_HAUT", "PP_GARNITURE_BAS", "PP_ACCOUDOIR"):
        o = bpy.data.objects[nom]; me0 = o.data
        for D, dn in ((DA, "axes"), (DP, "porte")):
            print(dn)
            for poids, tours, seuil in ((.55, 30, .4), (1.1, 60, .55)):
                for me, tr in (("ANGLE_BASED", True), ("ANGLE_BASED", False), ("MINIMUM_STRETCH", False), ("MINIMUM_STRETCH", True)): o.data = me0.copy(); essai(o, D, poids, tours, seuil, me, tr, me == "ANGLE_BASED" and tr)
