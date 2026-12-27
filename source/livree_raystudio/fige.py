# -*- coding: utf-8 -*-
"""Copie figee des modeles du projet (niveaux 0 a 2) dans travail/modeles, avec empreintes ; 'compare' : dit ce qui a change depuis (positions et UV des matieres peintes)."""
import hashlib, json, os, shutil, sys
import numpy as np
import avion as A
from gltf_np import Modele
DEST = os.path.join(A.TRAVAIL, "modeles"); SRC = os.path.join(A.T, "avion", "projet", "model")
PEINTES = ("TBM960_CAPOT", "TBM960_FUSELAGE_AV", "TBM960_FUSELAGE_AR", "TBM960_EMPENNAGE", "TBM960_OUVRANTS", "TBM960_ETIQUETTES", "TBM960_AILE", "TBM960_VOILURE", "TBM960_AILE_ETIQUETTES", "TBM960_HELICE", "TBM960_CONE", "TBM960_SOUTE", "TBM960_TRAIN_PRINCIPAL")


def fiches(dossier, module, niv):
    m = Modele(os.path.join(dossier, "%s_LOD%d.gltf" % (module, niv))); r = {}
    for q, me in enumerate(m.j["meshes"]):
        for p in me["primitives"]:
            mat = m.j["materials"][p["material"]].get("name", "")
            if mat in PEINTES and "TEXCOORD_0" in p["attributes"]:
                h = hashlib.md5(); h.update(np.round(np.asarray(m.lit(p["attributes"]["POSITION"]), np.float64) * 2000).astype(np.int64).tobytes()); h.update(np.round(np.asarray(m.lit(p["attributes"]["TEXCOORD_0"]), np.float64) * 16384).astype(np.int64).tobytes()); r.setdefault(mat, []).append((me.get("name", str(q)), m.j["accessors"][p["attributes"]["POSITION"]]["count"], h.hexdigest()[:12]))
    return {k: sorted(v) for k, v in r.items()}


if __name__ == "__main__":
    if sys.argv[1:] == ["copie"]:
        os.makedirs(DEST, exist_ok=True)
        for m in A.MODULES:
            for n in (0, 1, 2):
                for e in ("gltf", "bin"): shutil.copy2(os.path.join(SRC, "%s_LOD%d.%s" % (m, n, e)), DEST)
                j = json.load(open(os.path.join(DEST, "%s_LOD%d.gltf" % (m, n)), encoding="utf-8")); assert sum(b["byteLength"] for b in j["buffers"]) <= os.path.getsize(os.path.join(DEST, "%s_LOD%d.bin" % (m, n))) + 3, (m, n)
        print("copie faite")
    else:
        for m in A.MODULES:
            for n in (0, 1, 2):
                a, b = fiches(DEST, m, n), fiches(SRC, m, n)
                for k in sorted(set(a) | set(b)): print(m, n, k, "identique" if a.get(k) == b.get(k) else "CHANGE %d -> %d points" % (sum(x[1] for x in a.get(k, [])), sum(x[1] for x in b.get(k, []))))
