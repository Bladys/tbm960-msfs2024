# -*- coding: utf-8 -*-
"""Lecture seule : longueur et largeur des fentes a travers (rayons en grille sur les pixels magenta), aile droite et niveau 1 de l'export."""
import sys, os
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(os.path.dirname(ICI)))
src = open(ICI + "/fentes.py", encoding="utf8").read(); exec(compile(src[:src.index("for nom, c, d, l in VS:")], "f", "exec"), globals())
VIDE = lambda h: not any(a[2] == "face" and not any(k in a[1] for k in ("GLACE", "ETIQUETTE", "VITRE")) for a in h)
def mesure(nom, c, d, l, garde, droit=False, pas=1):
    W, H, T = trous(D + "export_" + nom + ".png")
    if droit: c, d = (-c[0], c[1], c[2]), (-d[0], d[1], d[2])
    out = []
    for C in T:
        V = []
        for px, py in C[::pas]:
            qx = W - 1 - px if droit else px
            h = ray(W, H, c, d, l, qx, py, garde)
            if VIDE(h) and h and not any("GLACE" in a[1] for a in h): V.append(h[0][3])
        if len(V) >= 3: out.append(V)
    return out
for f, col, droit in (("/essais/ailes/projet/TBM960_AILES_EXPORT.blend", "TBM960_AILE_GAUCHE_LOD0", False), ("/essais/ailes/projet/TBM960_AILES_EXPORT.blend", "TBM960_AILE_DROITE_LOD0", True), ("/essais/ailes/projet/TBM960_AILES_EXPORT.blend", "TBM960_AILE_GAUCHE_LOD1", False), ("/essais/juge_ailes/projet/TBM960_AILES.blend", None, False)):
    bpy.ops.wm.open_mainfile(filepath=R + f)
    if col:
        G = {o.name for o in bpy.data.collections[col].all_objects}; garde = lambda o: o.name in G
    else:
        garde = lambda o: "os" in o and o.get("cote", "") != "d"
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and not garde(o): o.hide_viewport = True
    for nom, c, d, l in VS:
        L = mesure(nom, c, d, l, garde, droit)
        tot = 0; pts = []
        for V in L:
            A = np.array(V); span = A.max(0) - A.min(0); ln = float(np.linalg.norm(span)) * 25.4; tot += ln; pts.append((round(ln), np.round(A.mean(0), 1).tolist(), len(V)))
        pts.sort(reverse=True)
        print("FENTE", col or "maitre", nom, "morceaux", len(L), "pixels", sum(map(len, L)), "longueur mm", round(tot), "mm/px", round(l * 70 / 36 * 36 / 70 / 1200 * 25.4, 2), pts[:6], flush=True)
