import time; from ras import *
t = time.time(); ps0 = M("TBM960_CAPOT_LOD0.gltf").pieces(); mo = M("TBM960_MOTEUR_LOD0.gltf").pieces(); print(time.time() - t)
for q, fr in (("bas", 0.0), ("mi", .3), ("haut", 1.0)):
    h = M("TBM960_HELICE_LOD0.gltf"); h.anim("PROPELLER_PITCH", fr); ps = h.pieces(sans=("CONE_OMBRE", "PROP_ROTATION_MESH")); rendu(ps + ps0, (16, 12, 52), (2, 5, -1), 34, 1300, 900, "r1_%s.png" % q, "dos"); print(q, time.time() - t, flush=True)
