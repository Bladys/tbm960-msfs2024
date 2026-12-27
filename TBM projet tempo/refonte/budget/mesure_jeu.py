# -*- coding: utf-8 -*-
"""Sommets reels du paquet compile (VertexCount), spheres, distance a laquelle chaque niveau s'affiche pour la personne (2560 x 1440, focale mesuree sur sa photo : 1834 px).
Ecrit niveaux.json, niveaux.txt."""
import json, os, glob, re, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from mesure_modeles import INS, courbe
F, ECRAN = 1834., 1440.


def une(f):
    j = json.load(open(f, encoding="utf-8")); N = j["nodes"]; M = j["meshes"]; mats = j["materials"]; vb = {}; t = v = p = 0; idx = 0; om = 0; par = {}
    for n in N:
        if "mesh" not in n: continue
        for q in M[n["mesh"]]["primitives"]:
            e = q["extras"]["ASOBO_primitive"]; k, s = e["PrimitiveCount"], e["VertexCount"]; m = mats[q["material"]]; x = m.get("extensions", {}); t += k; v += s; p += 1
            r = par.setdefault(m["name"], [0, 0, 0]); r[0] += k; r[1] += s; r[2] += 1
            if not ("ASOBO_material_invisible" in x or x.get("ASOBO_material_shadow_options", {}).get("noCastShadow") or "ASOBO_material_geometry_decal" in x): om += k
    o = j["asset"]["extensions"]["ASOBO_asset_optimized"]; a, b = np.array(o["BoundingBoxMin"]), np.array(o["BoundingBoxMax"])
    return dict(tri=t, som=v, prim=p, ombre=om, matieres=par, boite=[a.tolist(), b.tolist()], rayon=float(np.linalg.norm(b - a) / 2), noeuds=len(N), anim=len(j.get("animations", [])), os=sum(len(s["joints"]) for s in j.get("skins", [])), octets=sum(os.path.getsize(os.path.join(os.path.dirname(f), b["uri"])) for b in j["buffers"]))


def distance(R, pour):       # distance du centre a laquelle la sphere de rayon R occupe « pour » % de la hauteur d'ecran
    t = pour / 100 * ECRAN / 2 / F; return R / np.sin(np.arctan(t))


if __name__ == "__main__":
    R = {}; L = ["module n | tri | sommets | primitives | porte ombre | minSize XML | seuil courbe Ultra / High / Medium | seuil retenu U / H / M | distance (m) d'apparition U / H / M"]
    for x in sorted(glob.glob(INS + "/attachments/Rays/*/model/*.xml")):
        if x.endswith("behavior.xml"): continue
        nom = os.path.basename(x)[:-4]; X = open(x, encoding="utf-8", errors="replace").read(); r = []
        for a in re.findall(r'<LOD\b([^>]*)/?>', X):
            g = os.path.join(os.path.dirname(x), re.search(r'ModelFile="([^"]+)"', a, re.I).group(1)); m = re.search(r'minSize="([^"]+)"', a, re.I); r.append(dict(minSize=float(m.group(1)) if m else 0., **une(g)))
        if not r: continue
        R[nom] = r; ray = r[-1]["rayon"]
        for k, d in enumerate(r):
            c = [courbe(d["som"], i) for i in range(3)]; s = [max(d["minSize"], c[0]), max(d["minSize"], c[1]), max(d["minSize"], c[2])]
            if k == len(r) - 1: s = [.1] * 3
            L.append("%-22s n%d | %7d | %7d | %4d | %7d | %6.1f | %5.0f %5.0f %5.0f | %5.0f %5.0f %5.0f | %6.1f %6.1f %6.1f   R %.2f" % (nom, k, d["tri"], d["som"], d["prim"], d["ombre"], d["minSize"], *c, *s, *[distance(ray, q) for q in s], ray)); d["seuils"] = s; d["distances"] = [float(distance(ray, q)) for q in s]
    for k in ("tri", "som", "prim", "ombre", "octets", "os", "anim"): L.append("somme niveau 0 %s : %d" % (k, sum(r[0][k] for r in R.values())))
    json.dump(R, open(ICI + "/niveaux.json", "w", encoding="utf-8")); open(ICI + "/niveaux.txt", "w", encoding="utf-8").write("\n".join(L)); print("\n".join(L))
