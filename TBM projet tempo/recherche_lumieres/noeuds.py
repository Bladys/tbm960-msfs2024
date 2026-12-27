import json, sys, glob, numpy as np
def M(n):
    if "matrix" in n: return np.array(n["matrix"]).reshape(4, 4).T
    x, y, z, w = n.get("rotation", (0, 0, 0, 1)); R = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]]); m = np.eye(4); m[:3, :3] = R * np.array(n.get("scale", (1, 1, 1))); m[:3, 3] = n.get("translation", (0, 0, 0)); return m
for d in sys.argv[1:]:
    for f in sorted(glob.glob(d + "/*_LOD0.gltf") + glob.glob(d + "/*_LOD00.gltf")):
        J = json.load(open(f, encoding="utf8")); P = {c: i for i, n in enumerate(J["nodes"]) for c in n.get("children", [])}
        for i, n in enumerate(J["nodes"]):
            if n.get("name", "").startswith(("LUM_", "PHARE_TRAIN_LUMIERE")):
                m = M(n); k = i
                while k in P: k = P[k]; m = M(J["nodes"][k]) @ m
                print(f.split("/")[-1][:34].split("\\")[-1], n["name"], "pos", m[:3, 3].round(2), "+Z", m[:3, 2].round(2), "+Y", m[:3, 1].round(2))
        for q in J["materials"]:
            if any(s in q["name"] for s in ("PHARE", "ROULAGE", "NAV", "ECLAT", "RECON", "FEU", "LIGHT", "LAMPE")): print("   mat", q["name"], "emissif", q.get("emissiveFactor"), q.get("extensions", {}).get("KHR_materials_emissive_strength") or [v for k, v in q.get("extensions", {}).items() if "mis" in k.lower()], "tex" if "emissiveTexture" in q else "")
