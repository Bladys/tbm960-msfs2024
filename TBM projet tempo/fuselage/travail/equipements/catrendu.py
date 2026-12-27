# -*- coding: utf-8 -*-
"""rendu d'une antenne du module vue par la camera calee sur sa photo de fabricant : -- blend dossier [cle ...]   cles : ga58 ci105 elt eltpied"""
import sys, runpy, math, json
import numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; SRC = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src/"; IC = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/equipements/"
sys.argv = sys.argv[:sys.argv.index("--") + 1] + A[:2] + ["ech=48"]; sys.path.insert(0, SRC); G = runpy.run_path(SRC + "voir_fus.py", run_name="voir")
import bpy
from mathutils import Matrix
import pieces_fus_equipements as P
SC = bpy.context.scene; SC.render.film_transparent = True; SC.render.image_settings.color_mode = "RGBA"; cam = SC.camera
def rodrigues(v):
    a = np.linalg.norm(v); k = np.asarray(v, float) / a; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
def f_(n): return np.load(IC + "red/%s.npy" % n)
def cas(k):
    # objets, repere, q, centre, taille photo, cadre x0 y0 x1 y1, echelle, point vise, largeur
    if k == "ga58": return ["EQ_TAS_TOIT"], P.assise(0, -185.25, -190.88) @ P.tra(0, 0, .07), f_("ga58s")[:7], (350, 350), (700, 700), (150, 160, 560, 520), 3, (2.8, 0, 1.2), 7
    if k == "ci105": return ["EQ_XPDR_TOIT"], P.assise(0, -148.42, -152.62), f_("ci105_f_milieu")[:7], (183.5, 180.5), (367, 361), (0, 0, 367, 361), 4, (2.4, 0, 1.4), 5
    if k == "ci490": x = f_("ci490_0.655"); return ["EQ_IRIDIUM", "EQ_VIS_TOIT"], P.assise(0, -211.53, -215.07) @ P.tra(1.77, 0, 0) @ P.rot("Z", 39 - math.degrees(x[10])), x[:7], (192, 192), (384, 385), (0, 0, 384, 385), 4, (0, 0, .3), 5
    if k.startswith("mk_"): d = json.load(open(IC + "mk_cas.json"))[k[3:]]; b = d["b"]; w, h = b[2] - b[0], b[3] - b[1]; return (d.get("noms") or ["EQ_GRILLE", "EQ_GRILLE_VIS", "EQ_GRILLE_CAISSON", "EQ_GRILLE_FOND", "PEAU_AR_D", "PEAU_MI_D"] if "mk_gr" in k or d.get("noms") else ["EQ_MARKER", "EQ_VIS_VENTRE"]), np.eye(4), np.array(d["q"]), d["C"], (w, h), (0, 0, w, h), (d.get("e") or (4 if "mk_gr" in k else 9)), tuple(d["v"]), (8 if d.get("noms") else 17)
    x = f_("elt_G"); o, M = P.elt("TMP_ELT"); bpy.data.objects.remove(o); return ["EQ_ELT_ANTENNE"], M, x[:7], (650 + x[-2], 650 + x[-1]), (1300, 1300), ((382, 857, 682, 1197) if k == "eltpied" else (360, 110, 1000, 1210)), (5 if k == "eltpied" else 1.6), ((1.5, 0, 1.5) if k == "eltpied" else (6, 0, 8)), (6 if k == "eltpied" else 18)
for k in A[2:]:
    noms, M, q, C, (w, h), b, e, v, l = cas(k); R = rodrigues(q[1:4]); X = np.eye(4); X[:3, :3] = R.T @ np.diag([1, -1, -1.0]); X[:3, 3] = -R.T @ q[4:7]; T = P.W_BL @ M @ X; T[:3, :3] /= np.cbrt(np.linalg.det(T[:3, :3]))
    for o in bpy.data.objects:
        if o.type == "MESH": o.hide_render = o.name not in noms
    cH = (M @ np.r_[v, 1])[:3]; G["lumiere"](cH, M[:3, :3] @ (X[:3, 3] - np.array(v)), l)
    cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.lens = q[0] * 36 / w; cam.data.shift_x = (w / 2 - C[0]) / w; cam.data.shift_y = (C[1] - h / 2) / w; cam.matrix_world = Matrix(T.tolist())
    SC.render.use_border = SC.render.use_crop_to_border = True; SC.render.border_min_x, SC.render.border_max_x = b[0] / w, b[2] / w; SC.render.border_min_y, SC.render.border_max_y = 1 - b[3] / h, 1 - b[1] / h; G["rend"](A[1] + "/k_%s.png" % k, round(w * e), round(h * e))
