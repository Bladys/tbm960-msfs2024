"""Remet l'axe Z des noeuds tournants de l'helice vers le nez. Usage : python corriger_axe_helice.py <dossier model source> <dossier model de sortie>
La source est seulement lue. Regle : page Propellers, Turbines And Blades, axe Z du noeud vers l'avant = sens horaire.
Defaut corrige : PROP_DETAIL et PROP_ROTATION sont exportes avec +90 degres autour de X, donc axe Z vers le bas.
La rotation passe du noeud a ses enfants directs : sommets et normales des maillages, position de l'os racine. Rien ne bouge a l'ecran."""
import json, os, sys
import numpy as np

SRC, DST = sys.argv[1], sys.argv[2]
assert os.path.abspath(SRC).lower() != os.path.abspath(DST).lower(), "la sortie doit etre un autre dossier"
S = np.sqrt(.5)
tourne = lambda v: np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1)      # +90 degres autour de X, exact


def quat(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return [aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz]


os.makedirs(DST, exist_ok=True)
for q in range(5):
    nom = "TBM960_HELICE_LOD%d" % q; g = json.load(open(os.path.join(SRC, nom + ".gltf"), encoding="utf-8")); N = g["nodes"]; A = g["accessors"]
    assert len(g["buffers"]) == 1; b = bytearray(open(os.path.join(SRC, g["buffers"][0]["uri"]), "rb").read()); assert len(b) == g["buffers"][0]["byteLength"]
    faits = set(); cibles = {c["target"]["node"] for a in g["animations"] for c in a["channels"]}
    for r in [i for i, n in enumerate(N) if n["name"] in ("PROP_DETAIL", "PROP_ROTATION")]:
        n = N[r]; assert np.allclose(n["rotation"], [S, 0, 0, S], atol=1e-6) and not {"translation", "scale", "matrix"} & set(n) and r not in cibles, n["name"]
        del n["rotation"]
        for c in n["children"]:
            e = N[c]; assert c not in cibles and not {"scale", "matrix"} & set(e), e["name"]
            if "mesh" in e:
                assert not {"translation", "rotation"} & set(e), e["name"]
                for p in g["meshes"][e["mesh"]]["primitives"]:
                    assert "TANGENT" not in p["attributes"] and not p.get("targets")
                    for cle in ("POSITION", "NORMAL"):
                        i = p["attributes"][cle]; a = A[i]; v = g["bufferViews"][a["bufferView"]]
                        if i in faits:
                            continue
                        assert a["componentType"] == 5126 and a["type"] == "VEC3" and not v.get("byteStride")
                        o = v.get("byteOffset", 0) + a.get("byteOffset", 0); x = np.frombuffer(b, "<f4", a["count"] * 3, o).reshape(-1, 3).copy()
                        y = (tourne(x) + np.float32(0)).astype("<f4"); b[o:o + y.nbytes] = y.tobytes(); faits.add(i)
                        if "min" in a:
                            a["min"], a["max"] = [float(k) for k in y.min(0)], [float(k) for k in y.max(0)]
            else:
                t = np.array(e.get("translation", [0, 0, 0]), float); e["translation"] = [float(k) for k in tourne(t) + 0.]
                k = np.array(quat([S, 0, 0, S], e.get("rotation", [0, 0, 0, 1]))); e["rotation"] = [float(z) for z in k / np.linalg.norm(k)]
    open(os.path.join(DST, g["buffers"][0]["uri"]), "wb").write(b)
    json.dump(g, open(os.path.join(DST, nom + ".gltf"), "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=True)
    print("ok", nom, "accesseurs tournes :", len(faits))
