"""maille_saine.py [fichier] : faces qui font tomber Blender dans les normales : sommet repete dans une face, face en double, valeur absente, arete a plus de deux faces"""
import sys, json, numpy as np, collections
f = sys.argv[1] if len(sys.argv) > 1 else "nappes.npz"; z = np.load(f); I = json.loads(bytes(z["info"]).decode())
for cle in "bh":
    G = {}
    for k, n in enumerate(I):
        if "%d_%s_v" % (k, cle) in z.files: a = G.setdefault(n["noeud"], [[], [], [], 0]); v, q = z["%d_%s_v" % (k, cle)], z["%d_%s_q" % (k, cle)]; a[0].append(v); a[1].append(q + a[3]); a[2] += [n["ile"]] * len(q); a[3] += len(v)
    for no, (V, Q, il, _) in G.items():
        V = np.concatenate(V).astype(float); Q = np.concatenate(Q); nan = int((~np.isfinite(V)).any(1).sum()); r = np.unique(np.round(V * .0254 / 2e-6).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); Q = r[Q]; rep, dbl, vu = [], [], {}
        for j, q in enumerate(Q.tolist()):
            u = [a for i, a in enumerate(q) if a != q[i - 1]]
            if len(set(u)) < 3: continue
            if len(set(u)) != len(u): rep.append((il[j], V[np.flatnonzero(r == u[0])[0]].round(2).tolist()))
            c = tuple(sorted(set(u)))
            if c in vu: dbl.append((il[j], vu[c]))
            vu[c] = il[j]
        if nan or rep or dbl: print(f, cle, no, "nan", nan, "| sommet repete", len(rep), rep[:3], "| doubles", len(dbl), dbl[:3])
