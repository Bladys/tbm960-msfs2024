# -*- coding: utf-8 -*-
# vues du juge : reprend regarde.py (chargement, matieres, lumiere) et ajoute des cameras oeil/cible.  bl juge.py <blend> <dossier/prefixe> lot=<fichier.py> vues=a,b contexte=... remplace=... passes=32
import sys, os, math, json
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); RG = os.path.normpath(os.path.join(ICI, "..", "..", "outils", "regarde.py")); TT = "H:/TBM 980/TBM 960/TBM projet tempo"
src = open(RG, encoding="utf-8").read(); src = src[:src.index('if "etat" in O: pose_etat')]
__file__ = RG; exec(compile(src, RG, "exec"))
import mouvement_fus as MV
from mathutils import Matrix, Vector
PRE = O and sys.argv[sys.argv.index("--") + 2]
C930 = json.load(open(os.path.join(TT, "refonte", "portes", "cameras.json"))); c1 = np.load(os.path.join(TT, "pause_2412", "retour_2512", "cam1.npy")); PH = json.load(open(os.path.join(SF, "photos_fus.json"), encoding="utf8"))
INT = dict(expo=1.3, lampes=[(4, 29, -139, 16), (0, 31, -185, 14)]); OMB = dict(expo=.9)
V = {}; exec(open(os.path.join(ICI, O["lot"]), encoding="utf-8").read())
L = {}
def lampes(q):
    for o in L.values(): o.hide_render = True
    for x in q:
        k = tuple(x)
        if k not in L:
            l = bpy.data.lights.new("APP%d" % len(L), "AREA"); l.energy = x[3]; l.size = 16 * IN; l.color = (1, .96, .90); m = bpy.data.objects.new("APP%d" % len(L), l); m.location = B(x[:3]) * IN; SC.collection.objects.link(m); L[k] = m
        L[k].hide_render = False
VB3 = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))); vb = lambda p: VB3 @ Vector([float(t) for t in p])
def pose(o, x, y, z): cam.matrix_world = Matrix.Translation(o) @ Matrix((x, y, z)).transposed().to_4x4()
fait = None
for n in O["vues"].split(","):
    v = V[n]; e = v.get("etat", "")
    if e != fait: pose_etat(lit(e)); fait = e
    SC.view_settings.exposure = v.get("expo", 0); lampes(v.get("lampes", [])); cam.data.shift_x = cam.data.shift_y = 0; cam.data.sensor_width = cam.data.sensor_height = 36; W, H = v.get("taille", (1200, 900))
    if "photo" in v:
        q = PH["vues"][v["photo"]]; e = v.get("etat", q.get("etat", "")); pose_etat(lit(e)); fait = e
        c = PH["cameras"][q["photo"]]; W = 1100; H = int(W * q["h"] / q["w"]); cx, cy = c["w"] / 2, c["h"] / 2; k = q["w"] / W; M = (VB3 @ Matrix(c["R"]).transposed() @ Matrix(((1, 0, 0), (0, -1, 0), (0, 0, -1)))).to_4x4(); M.translation = (VB3 @ Vector(c["pos"])) * IN; cam.matrix_world = M; cam.data.sensor_fit = "HORIZONTAL"; cam.data.lens = c["f"] / q["w"] * 36; cam.data.shift_x = .5 - (cx - q["x0"]) / q["w"]; cam.data.shift_y = ((cy - q["y0"]) - H * k / 2) / q["w"]
    elif "asobo" in v:
        K = C930[v["asobo"]]["cam"]; a, r = np.array(K[3:6]), np.array(K[6:9]); u = np.cross(r, a); pose(vb(K[:3]), vb(r), vb(u), vb(-a)); cam.data.sensor_fit = "VERTICAL"; cam.data.lens = 36 / (2 * K[9])
    elif "jeu" in v:
        p = v["jeu"]; cy_, cp, cr = p[3:6]; a = np.array([math.sin(cy_) * math.cos(cp), math.sin(cp), math.cos(cy_) * math.cos(cp)]); r = np.cross(a, (0, 1., 0)); r /= np.linalg.norm(r); h = np.cross(r, a); d, h = r * math.cos(cr) + h * math.sin(cr), h * math.cos(cr) - r * math.sin(cr); pose(vb(p[:3]), vb(d), vb(h), vb(-a)); x0, y0, x1, y1 = v["cadre"]; w = x1 - x0; cam.data.sensor_fit = "HORIZONTAL"; cam.data.lens = p[6] / w * 36; cam.data.shift_x = ((x0 + x1) / 2 - p[7]) / w; cam.data.shift_y = -((y0 + y1) / 2 - p[8]) / w
    else:
        o, t = np.array(v["oeil"], float), np.array(v["cible"], float)
        if v.get("porte"): P = MV.etat(**lit(e))["PORTE_PILOTE"]; o, t = (P[:3, :3] @ o + P[:3, 3]), (P[:3, :3] @ t + P[:3, 3])
        a = t - o; a /= np.linalg.norm(a); r = np.cross(a, (0, 1., 0)); r /= np.linalg.norm(r); u = np.cross(r, a); pose(vb(o) * IN, vb(r), vb(u), vb(-a)); cam.data.sensor_fit = "AUTO"; cam.data.lens = 18 / math.tan(math.radians(v["champ"]) / 2)
        print("vue", n, "oeil", np.round(o, 2).tolist(), "cible", np.round(t, 2).tolist(), "dist_in", round(float(np.linalg.norm(t - o)), 1))
    SC.render.resolution_x, SC.render.resolution_y = W, H; SC.render.filepath = PRE + n + ".png"; bpy.ops.render.render(write_still=True); print("image", SC.render.filepath, flush=True)
