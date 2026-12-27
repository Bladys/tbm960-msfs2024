# -*- coding: utf-8 -*-
"""Lit un GLB sans rien executer : noeuds, maillages, triangles, matieres, textures, encombrement."""
import json, struct, sys
import numpy as np
for f in sys.argv[1:]:
    b = open(f, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; J = json.loads(b[20:20 + n]); bi = b[20 + n + 8:]
    print("=====", f.split("/")[-1], "| noeuds", len(J["nodes"]), "maillages", len(J.get("meshes", [])), "matieres", len(J.get("materials", [])), "textures", len(J.get("textures", [])), "animations", len(J.get("animations", [])))
    A = J["accessors"]; tot = 0; par = {c: i for i, m in enumerate(J["nodes"]) for c in m.get("children", [])}
    def mat(nd):
        if "matrix" in nd: return np.array(nd["matrix"]).reshape(4, 4).T
        t, r, s = nd.get("translation", [0, 0, 0]), nd.get("rotation", [0, 0, 0, 1]), nd.get("scale", [1, 1, 1]); x, y, z, w = r
        R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(s)
        M = np.eye(4); M[:3, :3] = R; M[:3, 3] = t; return M
    def monde(i):
        M = mat(J["nodes"][i])
        while i in par: i = par[i]; M = mat(J["nodes"][i]) @ M
        return M
    glo = [np.full(3, 1e9), np.full(3, -1e9)]
    def prof(i): return 0 if i not in par else 1 + prof(par[i])
    def va(i):
        nd = J["nodes"][i]; t = ""
        if "mesh" in nd:
            global_t = 0; lo, hi = np.full(3, 1e9), np.full(3, -1e9); M = monde(i); ms = set()
            for p in J["meshes"][nd["mesh"]]["primitives"]:
                a = A[p["attributes"]["POSITION"]]; global_t += (A[p["indices"]]["count"] if "indices" in p else a["count"]) // 3; ms.add(J["materials"][p["material"]]["name"] if "material" in p else "-")
                for x in (a["min"][0], a["max"][0]):
                    for y in (a["min"][1], a["max"][1]):
                        for z in (a["min"][2], a["max"][2]): q = (M @ np.array([x, y, z, 1]))[:3]; lo, hi = np.minimum(lo, q), np.maximum(hi, q)
            glo[0], glo[1] = np.minimum(glo[0], lo), np.maximum(glo[1], hi); t = " | %d tri | %s mm | %s" % (global_t, " x ".join("%.0f" % (1000 * v) for v in hi - lo), ", ".join(sorted(ms)))
            va.tot += global_t
        print("  " * prof(i) + nd.get("name", "?") + t)
        for c in nd.get("children", []): va(c)
    va.tot = 0
    for r in J["scenes"][J.get("scene", 0)]["nodes"]: va(r)
    print("TOTAL", va.tot, "triangles ; encombrement mm", np.round(1000 * (glo[1] - glo[0])), "min", np.round(1000 * glo[0]), "max", np.round(1000 * glo[1]))
    for m in J.get("materials", []): p = m.get("pbrMetallicRoughness", {}); print("  matiere", m["name"], "| couleur", [round(c, 3) for c in p.get("baseColorFactor", [1, 1, 1, 1])], "tex" if "baseColorTexture" in p else "", "| metal", p.get("metallicFactor", 1), "rug", p.get("roughnessFactor", 1), "| normale" if "normalTexture" in m else "", "| emissif" if "emissiveTexture" in m or any(m.get("emissiveFactor", [0])) else "", m.get("alphaMode", ""))
    for im in J.get("images", []): print("  image", im.get("name"), im.get("mimeType"))
