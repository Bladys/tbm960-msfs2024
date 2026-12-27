import time; from ras import *
t = time.time(); m = M("TBM960_MOTEUR_LOD0.gltf"); R = []
for fr in (0.0, .5, 1.0):
    m.anim("MOTEUR_BOUCHON_HUILE", fr); p = [q for q in m.pieces() if q[0] == "BOUCHON_HUILE_MESH"][0]; print(fr, p[2].min(0).round(2), p[2].max(0).round(2)); R.append(p[2].mean(0))
c = M("TBM960_CAPOT_LOD0.gltf"); [c.anim(a["name"], 1.0) for a in c.j["animations"]]; k = R[0]; m.anim("MOTEUR_BOUCHON_HUILE", 1.0); ps = m.pieces() + c.pieces(); rendu(ps, k + np.array([16, 9, 12]) * (1 if k[0] > -2 else [-1, 1, 1]), k, 40, 800, 600, "r4_huile.png", "cache"); print(time.time() - t)
