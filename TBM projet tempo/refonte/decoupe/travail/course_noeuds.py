# taille et course (deplacement par rapport au pere, porte ouverte) de chaque noeud mobile du niveau 0 ; et s'il existe encore aux niveaux 2 et 3
import sys; sys.path.insert(0, "refonte/avion/src"); import numpy as np, decoupe as DC
from gltf_np import Modele
D = "refonte/avion/projet/model/"; L = []
for m in DC.MODELES:
    g = Modele(D + m + "_LOD0.gltf"); W0 = g.mondes(); pere = {c: i for i, n in enumerate(g.N) for c in n.get("children", [])}; bouts = {a["name"]: max(float(g.lit(s["input"])[-1]) for s in a["samplers"]) for a in g.j.get("animations", [])}; reste = {q: {n["name"] for n in Modele(D + "%s_LOD%d.gltf" % (m, q)).N if "mesh" in n} for q in (2, 3)}
    for i, n in enumerate(g.N):
        if "mesh" not in n or i not in pere: continue
        P = np.concatenate([g.lit(p["attributes"]["POSITION"]).astype(float) for p in g.j["meshes"][n["mesh"]]["primitives"]]); H = np.c_[P, np.ones(len(P))]; pp = pere.get(pere[i]);
        if pp is None: continue
        c = 0
        for a, t in bouts.items():
            for f in (.5, 1):
                W = g.mondes({a: f * t}); R0 = np.linalg.inv(W0[pp]) @ W0[i]; R1 = np.linalg.inv(W[pp]) @ W[i]; c = max(c, np.linalg.norm((H @ (R1 - R0).T)[:, :3], axis=1).max())
        L.append((m[7:], n["name"], g.N[pp]["name"], np.linalg.norm(P.max(0) - P.min(0)) / .0254, c / .0254, n["name"] in reste[2], n["name"] in reste[3]))
print("%-10s %-28s %-22s %8s %8s  niveau 2  niveau 3" % ("module", "maillage", "pere du noeud", "taille", "course")); [print("%-10s %-28s %-22s %6.1f in %6.1f in  %-8s  %s" % (*x[:5], "oui" if x[5] else "fondu", "oui" if x[6] else "fondu")) for x in sorted(L, key=lambda x: (x[0], -x[4]))]
