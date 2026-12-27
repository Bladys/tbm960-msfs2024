# -*- coding: utf-8 -*-
"""Plusieurs vues libres ou calees en une seule ouverture du fichier (reprend voir_fus.py).
blender ... --python vues_pp.py -- <fichier.blend> <dossier> cle=valeur... "nom|centre|dir|large|etat|seul|cache" ... ou "photo:hf_pilote|etat|seul|cache" ou "cam:<fichier.npz>|nom|etat|seul|cache" """
import sys, os
sys.dont_write_bytecode = True
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0, W + "/fuselage/src")
i0 = sys.argv.index("--") + 1; TOUS = sys.argv[i0:]; VUES = [a for a in TOUS if "|" in a or a.startswith("photo:")]; sys.argv = sys.argv[:i0] + [a for a in TOUS if a not in VUES]
f = W + "/fuselage/src/voir_fus.py"; g = {"__name__": "voir", "__file__": f}; exec(compile(open(f, encoding="utf8").read(), f, "exec"), g)
import json, math, numpy as np
from mathutils import Matrix, Vector
PIECES, choisi, K, cam, VB3, IN, Q, SC = (g[k] for k in ("PIECES", "choisi", "K", "cam", "VB3", "IN", "Q", "SC"))
def montre(seul, cache):
    for o in PIECES: o.hide_render = bool(seul and not choisi(o, seul.split(","))) or bool(cache and choisi(o, cache.split(",")))
PH = json.load(open(W + "/fuselage/src/photos_fus.json", encoding="utf8"))
for v in VUES:
    p = v.split("|") + [""] * 8
    if v.startswith("photo:"):
        n = p[0][6:]; q = PH["vues"][n]; c = PH["cameras"][q["photo"]]; et = K.lit(p[1] or q.get("etat", "")); montre(p[2], p[3]); g["pose"](et); W_ = 1200; H = int(W_ * q["h"] / q["w"]); cx, cy = c["w"] / 2, c["h"] / 2; k = q["w"] / W_
        R = Matrix(c["R"]); pos = Vector(c["pos"]); M = (VB3 @ R.transposed() @ Matrix(((1, 0, 0), (0, -1, 0), (0, 0, -1)))).to_4x4(); M.translation = (VB3 @ pos) * IN; cam.matrix_world = M
        cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.lens = c["f"] / q["w"] * 36; cam.data.shift_x = .5 - (cx - q["x0"]) / q["w"]; cam.data.shift_y = ((cy - q["y0"]) - H * k / 2) / q["w"]; ce = Vector(q["centre"]); g["lumiere"](ce, (pos - ce).normalized(), q["large"]); g["rend"](os.path.join(g["OUT"], "r_%s%s.png" % (n, p[4])), W_, H)
    elif v.startswith("cam:"):                                                  # camera a moi, dans le repere FERME de la porte : npz avec R, pos, f, cx, cy, w, h
        z = np.load(p[0][4:]); et = K.lit(p[2]); montre(p[3], p[4]); g["pose"](et); w, h = int(z["w"]), int(z["h"]); R = Matrix(z["R"].tolist()); pos = Vector(z["pos"].tolist()); f_ = float(z["f"]); M = (VB3 @ R.transposed() @ Matrix(((1, 0, 0), (0, -1, 0), (0, 0, -1)))).to_4x4(); M.translation = (VB3 @ pos) * IN; cam.matrix_world = M
        cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.lens = f_ / w * 36; cam.data.shift_x = .5 - float(z["cx"]) / w; cam.data.shift_y = (float(z["cy"]) - h / 2) / w; ce = Vector((22, 7, -130)); g["lumiere"](ce, (pos - ce).normalized(), 40); g["rend"](os.path.join(g["OUT"], p[1] + ".png"), w, h)
    else:
        n, c, d, l, et, s, ca = p[:7]; montre(s, ca); g["pose"](K.lit(et)); g["vue"](n, [float(x) for x in c.split(",")], [float(x) for x in d.split(",")], float(l), ratio=float(Q.get("ratio", .8)))
