import time; from ras import *
t = time.time(); m = M("TBM960_MOTEUR_LOD0.gltf"); m.anim("MOTEUR_BOUCHON_HUILE", 1.0); c = M("TBM960_CAPOT_LOD0.gltf"); [c.anim(a["name"], 1.0) for a in c.j["animations"]]; ps = m.pieces() + c.pieces(); rendu(ps, (60, 30, -45), (7, 13, -62), 34, 900, 640, "r5_huile.png", "cache"); print(time.time() - t)
