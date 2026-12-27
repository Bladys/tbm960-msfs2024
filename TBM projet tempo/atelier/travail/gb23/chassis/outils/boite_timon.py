# emprise du timon dresse et baisse, dans H et en mm, avec la matrice de la famille (cotes_gb23) ; bl boite_timon.py <commun>
import sys; sys.dont_write_bytecode = True
i = sys.argv.index("--"); CO = sys.argv[i + 1]; sys.path.insert(0, CO)
import chemin, famille as FA, numpy as np, importlib, bpy
G = importlib.import_module("cotes_gb23"); P = importlib.import_module("pieces_gb23_chassis"); L = {d["nom"]: d for d in P.pieces()}
def som(d):
    p = d["p"]
    if hasattr(p, "data"): B = np.array([p.matrix_world @ v.co for v in p.data.vertices]) / .0254; return np.stack([B[:, 0], B[:, 2], -B[:, 1]], 1)      # objet Blender : metres, axes (x, -a, h)
    return np.asarray(p.v)
S = {n: som(L[n]) for n in L if n.startswith("CHA_TIMON")}
for n, d in L.items():
    if n.startswith("CHA_TIMON"): print(n, d["os_"], "objet" if hasattr(d["p"], "data") else "piece", (S[n].min(0) * 25.4).round(1), (S[n].max(0) * 25.4).round(1))
for t in (0.0, 1.0):
    e = {k: 0.0 for k in FA.ANIMS}; e["timon"] = t; M = G.etat(e)["TIMON"]
    for lot, noms in (("timon entier (groupe TIMON)", [n for n in S if L[n]["os_"] == "TIMON"]), ("poignee", ["CHA_TIMON_POIGNEE"])):
        V = np.concatenate([S[n] for n in noms]); W_ = (np.c_[V, np.ones(len(V))] @ np.asarray(M, float).T)[:, :3] * 25.4
        print("timon=%.0f  %-28s x %.0f..%.0f  h %.0f..%.0f  a %.0f..%.0f" % (t, lot, W_[:, 0].min(), W_[:, 0].max(), W_[:, 1].min(), W_[:, 1].max(), W_[:, 2].min(), W_[:, 2].max()))
print("axe", G.AXE_TIMON[0] * 25.4, G.AXE_TIMON[1] * 25.4, "course", G.TIMON_BAISSE)
