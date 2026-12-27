# essai rapide : niveaux 1 a 4 sans exporter. blender ... --python essai.py -- <projet> <cache> <sortie.pkl> <niveaux>
import sys, os, pickle, time
S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr2/niveaux/src/fuselage/"
sys.path.insert(0, S); A = sys.argv[sys.argv.index("--") + 1:]; SORTIE, NIVEAUX = A[2], [int(x) for x in A[3]]
t = open(S + "exporter_fus.py", encoding="utf-8").read(); i = t.index("for q in range(5):\n"); g = globals(); g["__file__"] = S + "exporter_fus.py"
exec(compile(t[:i], S + "exporter_fus.py", "exec"), g)
def vide_tmp():
    for x in list(E.TMP.objects): bpy.data.objects.remove(x)
R = {}
def aire(me): return sum(p.area for p in me.polygons) / IN ** 2
R["aire0"] = {n: aire(o.data) for n, o in SRC.items()}; R["vis"] = {n: float(lis(o.data.polygons, "area", 1)[E.VIS[n]].sum() / IN ** 2) for n, o in SRC.items()}; R["os"] = {n: o["os"] for n, o in SRC.items()}; R["atlas"] = {n: o["atlas"] for n, o in SRC.items()}
for q in NIVEAUX:
    t0 = time.time(); L = []; E.abimes = 0; nt = 0; ns = 0; ab = {}
    porteur = {n: k for k, Lk in LOTS.items() for n in Lk}; FU = fusion(q)
    for n, o in SRC.items():
        if n not in porteur or n.startswith("GPU_CABLE") or (q > 1 and n.startswith("ETIQUETTE")) or (o["atlas"] == "I" and q > 3): continue
        k = porteur[n]; niv = NIV_VIT if o["atlas"] == "V" else NIV_FEU if o["atlas"] == "L" else NIV_CAB if o["atlas"] == "C" and k is None else NIV
        a0 = E.abimes
        for x in E.morceau(n, q, niv):
            me = x.data
            if not len(me.polygons): continue
            T = tris(me); P = lis(me.vertices, "co", 3)[lis(me.loops, "vertex_index", 1, np.int32)[T]].reshape(-1, 3); N = np.zeros(3 * len(me.loops), np.float32); me.corner_normals.foreach_get("vector", N); N = N.reshape(-1, 3)[T].reshape(-1, 3); U = uvs(me)[T].reshape(-1, 2).copy(); U[:, 1] = 1 - U[:, 1]
            f = lambda v: np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1); _, inv = np.unique(np.round(np.c_[f(P) * 1e5, f(N) * 1e3, U * 65536]).astype(np.int64), axis=0, return_index=True)
            nt += len(T); ns += len(inv); L.append(dict(noeud=n, porteur=FU[k] if k else None, mat=me.materials[0].name if me.materials else None, P=f(P).astype(float), N=f(N).astype(float), uv=U, I=np.arange(len(P)).reshape(-1, 3), som=len(inv), pos=len(me.vertices)))
        if E.abimes > a0: ab[n] = E.abimes - a0
        vide_tmp()
    R[q] = L; print("ESSAI LOD%d : %d triangles, %d sommets, %d UV repares, %.0f s ; %s" % (q, nt, ns, E.abimes, time.time() - t0, sorted(ab.items(), key=lambda z: -z[1])[:14]), flush=True)
pickle.dump(R, open(SORTIE, "wb"))
