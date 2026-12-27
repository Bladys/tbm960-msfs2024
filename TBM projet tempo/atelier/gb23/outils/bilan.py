# -*- coding: utf-8 -*-
"""Chiffres du modèle exporté, lus dans les fichiers eux-mêmes : triangles, sommets et lots par niveau, seuils, animations, textures (en-têtes PNG), poids.
    python bilan.py <dossier projet>          écrit un tableau Markdown à l'écran"""
import sys, os, re, struct
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, os.path.join(ICI, "..", "..", "commun")]; sys.dont_write_bytecode = True
import chemin, numpy as np
from verifier_export import G

PJ = sys.argv[1]; D, TX = os.path.join(PJ, "model"), os.path.join(PJ, "texture"); M = "TBM960_GROUPE_PARC"; x = open(os.path.join(D, M + ".xml"), encoding="utf-8").read(); seuil = dict((f, float(s)) for s, f in re.findall(r'minSize="([\d.]+)" ModelFile="([^"]+)"', x)); L = []
print("| Niveau | Triangles visibles | Boîtes de clic | Sommets | Nœuds | Lots de dessin | Animations | Os du câble | Sert au-dessus de |\n|---|---|---|---|---|---|---|---|---|")
for q in range(9):
    f = "%s_LOD%d.gltf" % (M, q)
    if not os.path.exists(os.path.join(D, f)): break
    g = G(os.path.join(D, f)); t = s = c = lots = 0
    for i, n in enumerate(g.N):
        if "mesh" not in n: continue
        for p in g.j["meshes"][n["mesh"]]["primitives"]:
            k = g.j["accessors"][p["indices"]]["count"] // 3
            if n["name"].startswith("CLIC_"): c += k
            else: t += k; s += g.j["accessors"][p["attributes"]["POSITION"]]["count"]; lots += 1
    L.append(t); print("| %d | %d | %d | %d | %d | %d | %d | %s | %s %% de la hauteur de l'écran |" % (q, t, c, s, len(g.N), lots, len(g.j.get("animations", [])), len(g.j["skins"][0]["joints"]) if g.j.get("skins") else "-", ("%g" % seuil[f]) if f in seuil else "?"))
print("\nTRIANGLES", L)
print("\n| Texture | Taille | Canaux | Poids |\n|---|---|---|---|"); tot = 0
for f in sorted(os.listdir(TX)):
    if f.lower().endswith(".png"):
        with open(os.path.join(TX, f), "rb") as h: b = h.read(26)
        w, h_, bits, typ = struct.unpack(">IIBB", b[16:26]); o = os.path.getsize(os.path.join(TX, f)); tot += o; print("| %s | %d x %d | %s, %d bits | %.1f Mo |" % (f, w, h_, {0: "gris", 2: "RVB", 3: "palette", 4: "gris + transparence", 6: "RVB + transparence"}.get(typ, typ), bits, o / 1e6))
print("| total | | | %.1f Mo |" % (tot / 1e6)); print("\nPoids des fichiers du modèle : %.1f Mo" % (sum(os.path.getsize(os.path.join(D, f)) for f in os.listdir(D)) / 1e6)); g = G(os.path.join(D, M + "_LOD0.gltf")); print("Animations du niveau 0 :", ", ".join(sorted(a["name"] for a in g.j["animations"])))
