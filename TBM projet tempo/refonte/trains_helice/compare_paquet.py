"""Les modeles du projet (que j'ai examines) contre ceux du paquet d'essai : triangles par noeud, matieres, positions, animations, dates."""
import sys, os, time, glob; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/avion/src")
import numpy as np
from gltf_np import Modele
A = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/projet/model/"; B = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/essai/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Cockpit/attachments/Rays/"
def bilan(f):
    d = Modele(f); R = {}; j = d.j
    for n, (i, k), ma, X, I in d.morceaux(None): r = R.setdefault((n, ma.get("name", "")), [0, []]); r[0] += len(I); r[1].append(X[I].reshape(-1, 3))
    return {k: (v[0], np.concatenate(v[1])) for k, v in R.items()}, j
for m in sys.argv[1:]:
    fa = A + "TBM960_%s_LOD0.gltf" % m; fb = glob.glob(B + "*/model/TBM960_%s_LOD0.gltf" % m)[0]; a, ja = bilan(fa); b, jb = bilan(fb); d = lambda f: time.strftime("%d/%m %H:%M", time.localtime(os.path.getmtime(f)))
    print("=====", m, "projet", d(fa), sum(v[0] for v in a.values()), "tri | paquet", d(fb), sum(v[0] for v in b.values()), "tri"); 
    for k in sorted(set(a) | set(b)):
        x, y = a.get(k), b.get(k)
        if x is None or y is None: print("  ", k, "seulement", "paquet" if x is None else "projet", (y or x)[0]); continue
        if x[0] != y[0]: print("  ", k, x[0], "->", y[0]); continue
        e = np.abs(x[1] - y[1]).max(); 
        if e > 1e-6: print("  ", k, "meme nombre", x[0], "ecart de position max %.3f mm" % (1e3 * e))
    an = lambda j: {q["name"]: len(q["channels"]) for q in j.get("animations", [])}; print("   animations", "pareilles" if an(ja) == an(jb) else (an(ja), an(jb)), "| noeuds", len(ja["nodes"]), len(jb["nodes"]), "| extensions", sorted(set(jb.get("extensionsUsed", [])) ^ set(ja.get("extensionsUsed", []))), "| attributs", {t for q in ja["meshes"] for z in q["primitives"] for t in z["attributes"]} ^ {t for q in jb["meshes"] for z in q["primitives"] for t in z["attributes"]})
