import time, sys; from ras import *
t = time.time()
for q, fr in (("bas", 0.0), ("haut", 1.0)):
    h = M("TBM960_HELICE_LOD0.gltf"); h.anim("PROPELLER_PITCH", fr); ps = h.pieces(sans=("CONE_OMBRE", "PROP_ROTATION_MESH")); rendu(ps, (14, 12, 40), (2, 6, -1), 34, 900, 700, "r2_%s.png" % q, "dos"); print(q, time.time() - t, flush=True)
h = M("TBM960_HELICE_LOD0.gltf"); a = [a for a in h.j["animations"]][0]; print("duree", h.g.acc(a["samplers"][0]["input"]).ravel()[[0, -1]]); 
for i in (3,):
    r = [h.g.acc(a["samplers"][c["sampler"]]["output"]) for c in a["channels"] if c["target"]["node"] == i and c["target"]["path"] == "rotation"][0].astype(float); print("angle total", np.degrees(2 * np.arccos(min(1, abs(r[0] @ r[-1])))), len(r))
