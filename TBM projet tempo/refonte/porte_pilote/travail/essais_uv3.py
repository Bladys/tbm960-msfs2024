import sys, os
sys.dont_write_bytecode = True
SF, src = sys.argv[sys.argv.index("--") + 1:][:2]; os.environ.setdefault("PP_CACHE", "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from essais_uv import *
def recouvre(u, res=420):
    """part de l'aire d'un ilot couverte plus d'une fois"""
    mi = u.reshape(-1, 2).min(0); et = u.reshape(-1, 2).max(0) - mi; k = res / max(et.max(), 1e-9); T = (u - mi) * k; B_ = np.zeros((int(et[1] * k) + 3, int(et[0] * k) + 3), np.int16); lo = np.floor(T.min(1)).astype(int); hi = np.ceil(T.max(1)).astype(int)
    for t, a, b in zip(T, lo, hi):
        x, y = np.meshgrid(np.arange(a[0], b[0] + 1) + .4142, np.arange(a[1], b[1] + 1) + .3217); f = lambda p, q: (q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0]); e0, e1, e2 = f(t[0], t[1]), f(t[1], t[2]), f(t[2], t[0]); B_[a[1]:b[1] + 1, a[0]:b[0] + 1] += ((e0 > 0) & (e1 > 0) & (e2 > 0)) | ((e0 < 0) & (e1 < 0) & (e2 < 0))
    return (B_ > 1).sum() / max((B_ > 0).sum(), 1)
def deplie3(o, doux=25.0, seuil=.55, bornes=(.86, 1.16), mauvais=.012, montre=False):
    me = o.data; n = len(me.polygons); t0 = time.time(); V, F_ = lit(o); D = C.DIRECTIONS / np.linalg.norm(C.DIRECTIONS, axis=1, keepdims=True) @ VERS_BLENDER[:3, :3].T; L, (i, j) = C._regions(V, F_, D, 60, 1.1)
    a, b, c = V[F_[:, 0]], V[F_[:, 1]], V[F_[:, 2]]; N = np.cross(b - a, c - a); A = np.linalg.norm(N, axis=1) / 2; N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
    l = np.array([np.linalg.norm(np.subtract(*V[list(set(F_[p]) & set(F_[q]))[:2]])) for p, q in zip(i, j)]); an = np.degrees(np.arccos(np.clip((N[i] * N[j]).sum(1), -1, 1))); ls = l * np.exp(-(an / doux) ** 2)
    for _ in range(12):
        lab = np.arange(n); m = L[i] == L[j]; p, q = i[m], j[m]
        while True:
            k = np.minimum(lab[p], lab[q]); l2 = lab.copy(); np.minimum.at(l2, p, k); np.minimum.at(l2, q, k); l2 = l2[l2]
            if (l2 == lab).all(): break
            lab = l2
        petit = np.bincount(lab, A, n)[lab] < seuil; w = (petit[i] | petit[j]) & (lab[i] != lab[j])
        if not w.any(): break
        vu = {}
        for u, v, x in zip(np.r_[i[w], j[w]], np.r_[j[w], i[w]], np.r_[ls[w], ls[w]] + 1e-4):
            if petit[u]: g = vu.setdefault(lab[u], {}); g[L[v]] = g.get(L[v], 0) + x
        for u, g in vu.items(): L[lab == u] = max(g, key=g.get)
    tmp = bpy.data.objects.new("tmp", bpy.data.meshes.new("tmp")); bpy.context.scene.collection.objects.link(tmp)
    def uv_(fs):
        s, inv = np.unique(F_[fs], return_inverse=True); m = bpy.data.meshes.new("t"); m.from_pydata(V[s].tolist(), [], inv.reshape(-1, 3).tolist()); v = tmp.data; tmp.data = m; bpy.data.meshes.remove(v); m.uv_layers.new(name="UVMap"); bm = bmesh.new(); bm.from_mesh(m)
        for e in bm.edges: e.seam = len(e.link_faces) != 2
        bm.to_mesh(m); bm.free(); bpy.ops.object.select_all(action="DESELECT"); tmp.select_set(True); bpy.context.view_layer.objects.active = tmp; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.unwrap(method="ANGLE_BASED", fill_holes=False, correct_aspect=False, margin=0.0); bpy.ops.object.mode_set(mode="OBJECT"); u = np.empty(6 * len(fs)); m.uv_layers.active.data.foreach_get("uv", u); u = u.reshape(-1, 3, 2)
        s1, s0, a_ = etir(V, F_[fs], u); mo = np.sqrt((s1 * s0 * a_).sum() / a_.sum()); u = u / mo; return u, s1 / mo, s0 / mo, a_
    def juge(fs):
        u, s1, s0, a_ = uv_(fs); S_ = a_.sum(); T = lambda s, q: (lambda t: s[t][min(np.searchsorted(np.cumsum(a_[t]) / S_, q), len(t) - 1)])(np.argsort(s)); lo, hi, ma = T(s0, .02), T(s1, .98), a_[(s0 < .7) | (s1 > 1.4)].sum() / S_
        if lo < bornes[0] or hi > bornes[1] or ma > mauvais: return False, (lo, hi, ma, 0)
        r = recouvre(u); return r < .004, (lo, hi, ma, r)
    lab = np.unique(lab, return_inverse=True)[1]; refus, nf, ne = {}, 0, 0
    while True:
        P = {}
        for p, q, x, y in zip(lab[i], lab[j], ls, l):
            if p != q: g = P.setdefault((min(p, q), max(p, q)), [0, 0]); g[0] += x; g[1] += y
        P = [(v[0], k) for k, v in P.items() if (v[0] > .5 or v[0] > .35 * v[1]) and k not in refus]
        if not P: break
        s, (p, q) = max(P); ne += 1; ok, inf = juge(np.nonzero((lab == p) | (lab == q))[0])
        if ok: lab[lab == q] = p; nf += 1; refus = {k: v for k, v in refus.items() if p not in k and q not in k}
        else: refus[(p, q)] = inf
        if montre: print("      %s %d+%d lisse %.1f in : %s" % ("oui" if ok else "non", p, q, s, np.round(inf, 2)))
    lab = np.unique(lab, return_inverse=True)[1]; U = np.zeros((n, 3, 2)); x0 = 0.0
    for k in range(lab.max() + 1): fs = np.nonzero(lab == k)[0]; u = uv_(fs)[0]; u -= u.reshape(-1, 2).min(0); u[:, :, 0] += x0; x0 = u[:, :, 0].max() + .5; U[fs] = u
    bpy.data.objects.remove(tmp)
    if not me.uv_layers: me.uv_layers.new(name="UVMap")
    me.uv_layers.active.data.foreach_set("uv", U.ravel()); me.update(); return lab, i, j, l, an, nf, ne, time.time() - t0
if __name__ == "__main__":
    for nom, ca in (("PP_GARNITURE_HAUT", M.cache_haut), ("PP_GARNITURE_BAS", M.cache_bas), ("PP_ACCOUDOIR", M.cache_acc)):
        o = bpy.data.objects[nom]; me0 = o.data
        for bornes, mau in (((.86, 1.16), .012), ((.80, 1.24), .02)):
            o.data = me0.copy(); lab, i, j, l, an, nf, ne, dt = deplie3(o, bornes=bornes, mauvais=mau); V, F_, u, il, ns = iles(o); s1, s0, A = etir(V, F_, u); T = lambda s, q: (lambda t: s[t][np.searchsorted(np.cumsum(A[t]) / A.sum(), q)])(np.argsort(s)); H = V @ VERS_BLENDER[:3, :3]; ck = ca(H)[F_].all(1); vis = ~(ck[i] & ck[j]); cp = lab[i] != lab[j]; lis = cp & vis & (an < 25)
            print("%-18s %s : %3d ilots %5d sommets (%d fusions sur %d essais, %.1f s) ; echelle %.2f a %.2f ; hors .7-1.4 %.1f %% ; hors .85-1.18 %.1f %% ; coutures en zone lisse %.1f in, en pli %.1f in" % (nom, bornes, len(np.unique(il)), ns, nf, ne, dt, T(s0, .02), T(s1, .98), 100 * A[(s0 < .7) | (s1 > 1.4)].sum() / A.sum(), 100 * A[(s0 < .85) | (s1 > 1.18)].sum() / A.sum(), l[lis].sum(), l[cp & vis & ~lis].sum()), flush=True)
