# -*- coding: utf-8 -*-
"""Mesure des modeles par module et par niveau (paquet source et paquet installe, lecture seule) : triangles, sommets, primitives, matieres, noeuds, os, animations, sphere englobante, minSize.
Ecrit modeles.json et modeles.txt dans ce dossier."""
import os, json, re, sys, glob
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
SRC = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/essai/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Cockpit"
INS = "C:/Users/Rays/AppData/Local/Packages/Microsoft.Limitless_8wekyb3d8bbwe/LocalCache/Packages/Community2024/rays-aircraft-tbm960-cockpit/SimObjects/Airplanes/Rays_TBM960_Cockpit"
# courbe officielle (LOD selection system) : sommets -> minSize en % de la hauteur d'ecran, colonnes Ultra, High, Medium, Low
C = np.array([[1000, 0, 0, 0, 0], [2500, .7, 1, 1.4, 2], [5000, 1.4, 2, 2.8, 4], [30000, 8.5, 12, 17, 24], [60000, 17, 24, 33.9, 48], [150000, 42.4, 60, 84.9, 120], [250000, 70.7, 100, 141.4, 200], [500000, 100, 141.4, 199.9, 282.7], [1000000, 141.2, 199.7, 282.5, 399.5], [2000000, 199.6, 282.2, 399.2, 564.5]])
def courbe(n, col): return float(np.interp(n, C[:, 0], C[:, 1 + col]))


def une(f):
    j = json.load(open(f, encoding="utf-8")); A = j.get("accessors", []); N = j.get("nodes", []); M = j.get("meshes", []); mats = j.get("materials", [])
    t = v = p = 0; um = set(); invis = 0; par = {}; ombre = 0; peau = 0
    for n in N:
        if "mesh" not in n: continue
        for q in M[n["mesh"]]["primitives"]:
            k = A[q["indices"]]["count"] // 3 if "indices" in q else A[q["attributes"]["POSITION"]]["count"] // 3; s = A[q["attributes"]["POSITION"]]["count"]; ex = q.get("extras", {}).get("ASOBO_primitive")
            if ex and "PrimitiveCount" in ex: k = ex["PrimitiveCount"]
            m = q.get("material"); nm = mats[m].get("name", str(m)) if m is not None else "-"; t += k; v += s; p += 1; um.add(nm); par.setdefault(nm, [0, 0, 0]); par[nm][0] += k; par[nm][1] += s; par[nm][2] += 1
            if "skin" in n: peau += k
            e = mats[m].get("extensions", {}) if m is not None else {}
            if "ASOBO_material_invisible" in e: invis += k
    return dict(tri=t, som=v, prim=p, mat=len(um), noeuds=len(N), mailles=sum("mesh" in n for n in N), peaux=len(j.get("skins", [])), os=sum(len(s["joints"]) for s in j.get("skins", [])), anim=len(j.get("animations", [])), tri_peau=peau, invisibles=invis, matieres=par, octets=os.path.getsize(f) + sum(os.path.getsize(os.path.join(os.path.dirname(f), b["uri"])) for b in j.get("buffers", []) if "uri" in b))


def tout(racine):
    R = {}
    for x in sorted(glob.glob(racine + "/attachments/Rays/*/model/*.xml") + glob.glob(racine + "/common/model/*.xml")):
        if x.endswith("behavior.xml"): continue
        nom = os.path.basename(x)[:-4]; X = open(x, encoding="utf-8", errors="replace").read(); L = re.findall(r'<LOD\b([^>]*)/?>', X); r = []
        for a in L:
            f = re.search(r'ModelFile="([^"]+)"', a, re.I); m = re.search(r'minSize="([^"]+)"', a, re.I)
            if not f: continue
            g = os.path.join(os.path.dirname(x), f.group(1).replace("\\", "/"))
            if os.path.exists(g): r.append(dict(fichier=os.path.basename(g), minSize=float(m.group(1)) if m else None, **une(g)))
        if r: R[nom] = r
    return R


if __name__ == "__main__":
    out = {}
    for q, rac in (("source", SRC), ("installe", INS)):
        out[q] = tout(rac)
    json.dump(out, open(os.path.join(ICI, "modeles.json"), "w", encoding="utf-8"), ensure_ascii=False)
    L = []
    for q in out:
        L.append("######## " + q)
        S = {}
        for m, r in out[q].items():
            for k, d in enumerate(r):
                L.append("%-26s n%d minSize %6s | tri %7d | som %7d | courbe ultra %5.1f haut %5.1f bas %5.1f | prim %4d mat %2d | noeuds %4d mailles %4d peaux %2d os %3d anim %3d | tri peau %6d inv %5d | %5.1f Mo" % (m, k, d["minSize"], d["tri"], d["som"], courbe(d["som"], 0), courbe(d["som"], 1), courbe(d["som"], 3), d["prim"], d["mat"], d["noeuds"], d["mailles"], d["peaux"], d["os"], d["anim"], d["tri_peau"], d["invisibles"], d["octets"] / 1e6))
                if k == 0:
                    for c in ("tri", "som", "prim", "mat", "os", "anim", "noeuds", "octets"): S[c] = S.get(c, 0) + d[c]
        L.append("SOMME niveau 0 : " + ", ".join("%s %d" % e for e in S.items()))
    open(os.path.join(ICI, "modeles.txt"), "w", encoding="utf-8").write("\n".join(L)); print("\n".join(L))
