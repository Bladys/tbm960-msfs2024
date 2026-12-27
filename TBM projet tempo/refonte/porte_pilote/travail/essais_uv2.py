import sys, os
sys.dont_write_bytecode = True
SF, src = sys.argv[sys.argv.index("--") + 1:][:2]; os.environ.setdefault("PP_CACHE", "1"); sys.argv = sys.argv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from essais_uv import *
def regions(V, F_, D, tours, poids, doux):
    a, b, c = V[F_[:, 0]], V[F_[:, 1]], V[F_[:, 2]]; N = np.cross(b - a, c - a); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]; S = N @ D.T
    E = np.sort(np.concatenate([F_[:, [0, 1]], F_[:, [1, 2]], F_[:, [2, 0]]]), 1); K = E[:, 0] * (F_.max() + 1) + E[:, 1]; o = np.argsort(K, kind="stable"); K = K[o]; fa = np.tile(np.arange(len(F_)), 3)[o]; d = np.nonzero(K[1:] == K[:-1])[0]; i, j = fa[d], fa[d + 1]
    l = np.linalg.norm(V[E[o][d, 0]] - V[E[o][d, 1]], axis=1); an = np.degrees(np.arccos(np.clip((N[i] * N[j]).sum(1), -1, 1))); w = l * np.maximum(np.exp(-(an / doux) ** 2), .08) if doux else l
    L = S.argmax(1); W = np.maximum(np.bincount(np.r_[i, j], np.r_[l, l], len(F_)), 1e-9)
    for _ in range(tours):
        H = np.zeros_like(S)
        for p, q in ((i, j), (j, i)): np.add.at(H, (p, L[q]), w)
        L2 = np.where(S > .12, S + poids * H / W[:, None], -9 + S).argmax(1)
        if (L2 == L).all(): break
        ch = np.nonzero(L2 != L)[0]; ch = ch[np.random.default_rng(_).random(len(ch)) < .7]; L = L.copy(); L[ch] = L2[ch]
    return L, i, j, l, an
def essai2(o, D, poids, tours, seuil, doux, cachee, montre=False):
    me = o.data; V, F_ = lit(o); n = len(F_); L, i, j, l, an = regions(V, F_, D, tours, poids, doux); a, b, c = V[F_[:, 0]], V[F_[:, 1]], V[F_[:, 2]]; A = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
    for _ in range(12):
        lab = np.arange(n); m = L[i] == L[j]; p, q = i[m], j[m]
        while True:
            k = np.minimum(lab[p], lab[q]); l2 = lab.copy(); np.minimum.at(l2, p, k); np.minimum.at(l2, q, k); l2 = l2[l2]
            if (l2 == lab).all(): break
            lab = l2
        aire = np.bincount(lab, A, n)[lab]; petit = aire < seuil; w = (petit[i] | petit[j]) & (lab[i] != lab[j])
        if not w.any(): break
        vu = {}
        for u, v, x in zip(np.r_[i[w], j[w]], np.r_[j[w], i[w]], np.r_[l[w], l[w]] * np.exp(-(np.r_[an[w], an[w]] / 25) ** 2) + 1e-4):
            if petit[u]: g = vu.setdefault(lab[u], {}); g[L[v]] = g.get(L[v], 0) + x
        t = min(vu, key=lambda u: A[lab == u].sum()) if False else None
        for u, g in vu.items(): L[lab == u] = max(g, key=g.get)
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    for e in bm.edges: f = e.link_faces; e.seam = bool(len(f) != 2 or lab[f[0].index] != lab[f[1].index])
    bm.to_mesh(me); bm.free()
    if not me.uv_layers: me.uv_layers.new(name="UVMap")
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.unwrap(method="ANGLE_BASED", fill_holes=False, correct_aspect=False, margin=0.0); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode="OBJECT")
    V, F_, u, il, ns = iles(o); s1, s0, A = etir(V, F_, u); mo = np.sqrt((s1 * s0 * A).sum() / A.sum()); s1, s0 = s1 / mo, s0 / mo; T = lambda s, q: (lambda t: s[t][np.searchsorted(np.cumsum(A[t]) / A.sum(), q)])(np.argsort(s))
    H = (V @ (VERS_BLENDER[:3, :3])); ca = cachee(H)[F_].all(1) if cachee else np.zeros(len(F_), bool); vis = ~(ca[i] & ca[j]); cp = lab[i] != lab[j]; lis = cp & vis & (an < 25)
    print("%-18s p%.2f t%d s%.2f doux%d : %3d ilots %5d sommets ; echelle %.2f a %.2f ; hors .7-1.4 %.1f %% ; hors .85-1.18 %.1f %% ; coutures en zone lisse %.1f in, en pli %.1f in" % (o.name, poids, tours, seuil, doux, len(np.unique(il)), ns, T(s0, .02), T(s1, .98), 100 * A[(s0 < .7) | (s1 > 1.4)].sum() / A.sum(), 100 * A[(s0 < .85) | (s1 > 1.18)].sum() / A.sum(), l[lis].sum(), l[cp & vis & ~lis].sum()), flush=True)
    return lab
if __name__ == "__main__":
    R3 = VERS_BLENDER[:3, :3]; DA = C.DIRECTIONS / np.linalg.norm(C.DIRECTIONS, axis=1, keepdims=True) @ R3.T; DP = M.directions_() @ R3.T
    for nom, ca in (("PP_GARNITURE_HAUT", M.cache_haut), ("PP_GARNITURE_BAS", M.cache_bas), ("PP_ACCOUDOIR", M.cache_acc)):
        o = bpy.data.objects[nom]; me0 = o.data
        for D, dn in ((DA, "axes"), (DP, "porte")):
            print(dn)
            for poids, tours, seuil, doux in ((1.1, 60, .55, 0), (1.1, 60, .55, 25), (2.0, 90, .8, 20), (3.0, 120, 1.0, 20), (3.0, 120, 1.0, 30), (5.0, 150, 1.5, 20)): o.data = me0.copy(); essai2(o, D, poids, tours, seuil, doux, ca)
