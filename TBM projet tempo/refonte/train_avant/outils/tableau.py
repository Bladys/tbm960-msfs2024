# -*- coding: utf-8 -*-
"""Tableau triangles et points par piece, avant (0.7.0) et apres : python tableau.py <dossier model de l'essai> [sortie.md]      (sans Blender)"""
import sys, os, json, re
T = "H:/TBM 980/TBM 960/TBM projet tempo"; VISE = dict(TRAIN_JAMBE=26500, TRAIN_PUITS=20000, ROUE_DETAIL=20000, ROUE_FLOUE=3000, TRAIN_TOURNANT=7000, TRAIN_COULISSANT=9000, TRAIN_PORTE_G=7500, TRAIN_PORTE_D=7500, TRAIN_COMPAS_HAUT=5700, TRAIN_COMPAS_BAS=4900, TRAIN_VERIN_CORPS=3000, TRAIN_VERIN_TIGE=900, TRAIN_LEVIER_GALET_D=1500, TRAIN_LEVIER_GALET_G=1800, TRAIN_LEVIER_RELAIS=500, PHARE_TRAIN_DIODES=4000, PHARE_TRAIN_GLACE=480, TRAIN_ARBRE_PORTES=2000, TRAIN_BIELLE_PORTE_G=700, TRAIN_BIELLE_PORTE_D=700, TRAIN_BIELLE_RESSORT=1900, TRAIN_BIELLE_LIAISON=1800, TRAIN_BIELLE_DIRECTION=1200, TRAIN_FIXE=300, TRAIN_AMORT_CORPS=300, TRAIN_AMORT_TIGE=300, ROUE_COLLISION=60)


def lit(d, q):
    f = os.path.join(d, "TBM960_TRAIN_LOD%d.gltf" % q)
    if not os.path.exists(f): return {}
    g = json.load(open(f, encoding="utf-8")); R = {}
    for n in g["nodes"]:
        if "mesh" in n:
            P = g["meshes"][n["mesh"]]["primitives"]; R[re.sub(r"_MESH$", "", n["name"])] = (sum(g["accessors"][p["indices"]]["count"] // 3 for p in P), sum(g["accessors"][k]["count"] for k in {p["attributes"]["POSITION"] for p in P}))
    return R


def seuils(d):
    f = os.path.join(d, "TBM960_TRAIN.xml"); return [float(x) for x in re.findall(r'minSize="([\d.]+)"', open(f, encoding="utf-8").read())] if os.path.exists(f) else []


A, B = [T + "/avion/projet/model", sys.argv[1]]; a, b = lit(A, 0), lit(B, 0); L = ["| Pièce (nœud) | 0.7.0 | Visé (cahier) | Maintenant | Points |", "|---|---:|---:|---:|---:|"]; f = lambda n: "{:,}".format(n).replace(",", " ")
for n in sorted(set(a) | set(b), key=lambda n: -max(a.get(n, (0,))[0], b.get(n, (0,))[0])): L.append("| %s | %s | %s | %s | %s |" % (n, f(a[n][0]) if n in a else "absent", f(VISE[n]) if n in VISE else "", f(b[n][0]) if n in b else "absent", f(b[n][1]) if n in b else ""))
L.append("| **Total, niveau 0** | **%s** | **132 540** | **%s** | **%s** |" % (f(sum(x[0] for x in a.values())), f(sum(x[0] for x in b.values())), f(sum(x[1] for x in b.values())))); L += ["", "| Niveau | Triangles 0.7.0 | Points 0.7.0 | Seuil 0.7.0 | Triangles | Points | Seuil |", "|---|---:|---:|---:|---:|---:|---:|"]; sa, sb = seuils(A), seuils(B)
for q in range(6):
    x, y = lit(A, q), lit(B, q)
    if x or y: L.append("| %d | %s | %s | %s | %s | %s | %s |" % (q, *(f(sum(v[i] for v in x.values())) for i in (0, 1)), sa[q] if q < len(sa) else "", *(f(sum(v[i] for v in y.values())) for i in (0, 1)), sb[q] if q < len(sb) else ""))
t = "\n".join(L); print(t)
if len(sys.argv) > 2: open(sys.argv[2], "w", encoding="utf-8", newline="\n").write(t + "\n")
