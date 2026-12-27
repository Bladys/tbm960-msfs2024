# -*- coding: utf-8 -*-
"""Attributs, matieres et tailles de texture des pieces de porte."""
import sys, json, os
sys.dont_write_bytecode = True
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0, T + "avion/src")
from gltf_np import Modele, CT, NC
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
P = T + "cockpit_d/integration/projet/"
for mod, motifs in (("FUSELAGE", ("PORTE_CABINE_MESH", "FUSELAGE_MESH", "CABINE_MESH")), ("COCKPIT", ("POR_013",))):
    d = Modele(P + "model/TBM960_%s_LOD0.gltf" % mod); j = d.j
    for n in d.N:
        if n["name"] in motifs and "mesh" in n:
            for p in j["meshes"][n["mesh"]]["primitives"]:
                a = {k: (j["accessors"][v]["type"], j["accessors"][v]["componentType"], j["accessors"][v].get("normalized"), j["accessors"][v]["count"]) for k, v in p["attributes"].items()}
                m = j["materials"][p["material"]]; print(mod, n["name"], m["name"], a)
    vu = set()
    for m in j["materials"]:
        if m["name"] in ("OUVRANTS", "CABINE", "FUSELAGE_AR", "FUSELAGE_AV", "ETIQUETTES", "CKP_COQUE", "CKP_GRAVURES", "EMPENNAGE") or any(k in m["name"] for k in ("OUVRANTS", "TBM960_CABINE", "FUSELAGE_A", "ETIQUETTES", "CKP_COQUE", "CKP_GRAV")):
            print("MAT", json.dumps(m)[:900])
for f in ("TBM960_OUVRANTS", "TBM960_CABINE", "TBM960_FUSELAGE_AR", "TBM960_FUSELAGE_AV", "TBM960_ETIQUETTES", "CKP_COQUE", "CKP_GRAVURES", "TBM960_EMPENNAGE"):
    for s in ("ALBD", "COMP", "NORM"):
        for dos in ("texture", "texture.RAYSTUDIO_N530VX"):
            q = P + dos + "/" + f + "_" + s + ".png"
            if os.path.exists(q): im = Image.open(q); print("TEX", dos, f, s, im.size, im.mode)
