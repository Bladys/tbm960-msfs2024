import geo as G, numpy as np, os
np.set_printoptions(precision=5, suppress=True)
m = G.Modele(os.path.join(G.MOD, "TBM960_FUSELAGE_LOD0.gltf"))
for a in m.j["animations"]:
    if a["name"] != "PORTE_PILOTE": continue
    print(a["name"], [(m.N[c["target"]["node"]]["name"], c["target"]["path"]) for c in a["channels"]])
    for c in a["channels"]:
        n = m.N[c["target"]["node"]]
        if n["name"] == "PORTE_PILOTE":
            s = a["samplers"][c["sampler"]]; T, V = m.lit(s["input"]), m.lit(s["output"]); print(c["target"]["path"], s.get("interpolation"), len(T), T[0], T[-1], "\n", V[::max(1, len(V) // 12)], V[-1]); print("parent :", m.ancetres(c["target"]["node"]), n.get("translation"), n.get("rotation"))
