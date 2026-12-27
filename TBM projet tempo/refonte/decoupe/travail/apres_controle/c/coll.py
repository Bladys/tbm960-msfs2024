from com import *
S = W + "/avion/projet/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays/TBM960_Fuselage/model"
def col(gs):
    out = {}
    for g in gs:
        memo = {}
        for i, n in enumerate(g.nodes):
            if not g.name(i).startswith("TBM960_COL_") or "mesh" not in n: continue
            W_ = world(g, i, None, memo)
            X = np.concatenate([(g.acc(p["attributes"]["POSITION"])[:, :3] @ W_[:3, :3].T + W_[:3, 3])[g.tri(p)] for p in g.prims(i)])
            A = np.linalg.norm(np.cross(X[:,1]-X[:,0], X[:,2]-X[:,0]), axis=1).sum()/2
            out[g.name(i)] = (os.path.basename(g.path)[7:-10], g.pname(i), len(X), round(float(A),2), X.min((0,1)).round(2).tolist(), X.max((0,1)).round(2).tolist())
    return out
for k in (0,):
    a = col([G(S + "/TBM960_FUSELAGE_LOD%d.gltf" % k)]); b = col([lod(m, k, PK + "/attachments/Rays/TBM960_%s/model" % m.capitalize()) for m in MODS])
    for n in sorted(set(a)|set(b)): print(n, "\n   stable", a.get(n), "\n   new   ", b.get(n))
