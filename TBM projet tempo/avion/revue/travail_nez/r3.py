import time, sys; from ras import *
t = time.time(); print([a["name"] for a in M("TBM960_CAPOT_LOD0.gltf").j.get("animations", [])], [a["name"] for a in M("TBM960_MOTEUR_LOD0.gltf").j.get("animations", [])])
c = M("TBM960_CAPOT_LOD0.gltf")
for a in c.j["animations"]: c.anim(a["name"], 1.0)
m = M("TBM960_MOTEUR_LOD0.gltf"); f = M("TBM960_FUSELAGE_LOD0.gltf"); ps = c.pieces() + m.pieces(); nf = [p for p in f.pieces() if p[2][:, 2].max() > -80]; print(len(nf), [p[0] for p in nf][:30])
rendu(ps + nf, (95, 22, -38), (0, 0, -42), 46, 1300, 900, "r3_gauche.png", "cache"); print(time.time() - t, flush=True)
rendu(ps + nf, (-95, 22, -38), (0, 0, -42), 46, 1300, 900, "r3_droite.png", "cache"); print(time.time() - t, flush=True)
