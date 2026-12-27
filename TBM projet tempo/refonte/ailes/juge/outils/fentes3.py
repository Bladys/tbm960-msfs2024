# -*- coding: utf-8 -*-
"""Lecture seule : memes mesures en gardant les fentes qui touchent le bord de l'image (dessous du bout)."""
import sys, os
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(os.path.dirname(ICI)))
src = open(ICI + "/fentes3_base.py", encoding="utf8").read(); exec(compile(src[:src.index("for nom, c, d, l in VS:")], "f", "exec"), globals())
for f, col in (("/essais/ailes/projet/TBM960_AILES_EXPORT.blend", "TBM960_AILE_GAUCHE_LOD0"), ("/essais/juge_ailes/projet/TBM960_AILES.blend", None)):
    bpy.ops.wm.open_mainfile(filepath=R + f)
    if col:
        G = {o.name for o in bpy.data.collections[col].all_objects}; garde = lambda o: o.name in G
    else:
        garde = lambda o: "os" in o and o.get("cote", "") != "d"
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and not garde(o): o.hide_viewport = True
    nom, c, d, l = VS[0]
    W, H, T = trous(D + "export_" + nom + ".png")
    for C in T[:14]:
        V = []
        for px, py in C:
            h = ray(W, H, c, d, l, px, py, garde)
            if h and not any("GLACE" in a[1] for a in h) and not any(a[2] == "face" and not any(k in a[1] for k in ("ETIQUETTE", "VITRE")) for a in h): V.append(h[0][3])
        if len(V) >= 8:
            A = np.array(V); print("DESSOUS", col or "maitre", "pixels vides", len(V), "de", len(C), "etendue mm", round(float(np.linalg.norm(A.max(0) - A.min(0))) * 25.4), "centre", np.round(A.mean(0), 1).tolist(), flush=True)
