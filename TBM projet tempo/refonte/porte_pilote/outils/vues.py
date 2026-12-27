# -*- coding: utf-8 -*-
"""Toutes les vues de la porte pilote en une seule commande (reprend les fonctions de refonte/outils/regarde.py sans le modifier).
bl vues.py <fini.blend> <dossier/prefixe> vues=ho,a2,siege [contexte=...] [remplace=porte_pilote,vitrage] [passes=40] [ech=1.0]
Reperes H (pouces). porte=1 : l'oeil et la cible sont donnes porte fermee, puis suivent la porte dans son etat."""
import sys, os, math, json
import numpy as np
A0 = list(sys.argv); i0 = A0.index("--"); arg = A0[i0 + 1:]; ICI = os.path.dirname(os.path.abspath(__file__)); RG = os.path.normpath(os.path.join(ICI, "..", "..", "outils", "regarde.py")); TT = "H:/TBM 980/TBM 960/TBM projet tempo"
src = open(RG, encoding="utf-8").read(); src = src[:src.index('if "etat" in O: pose_etat')]
__file__ = RG; exec(compile(src, RG, "exec"))
import mouvement_fus as MV
from mathutils import Matrix, Vector
PRE = arg[1]; ECH = float(O.get("ech", 1)); C930 = json.load(open(os.path.join(TT, "refonte", "portes", "cameras.json"))); c1 = np.load(os.path.join(TT, "pause_2412", "retour_2512", "cam1.npy")); PH = json.load(open(os.path.join(SF, "photos_fus.json"), encoding="utf8"))
JOUR = dict(expo=0.0, lampes=[]); INT = dict(expo=1.3, lampes=[(4, 29, -139, 16), (0, 31, -185, 14)]); OMB = dict(expo=.9)
# nom : genre, etat, reglages
V = {
 "ho": dict(photo="ho_pilote"), "dh": dict(photo="dh_pilote"), "kt": dict(photo="kt_pilote"), "hf": dict(photo="hf_pilote"),
 "a2": dict(asobo="930_2_porte_pilote_tranche_avant.png", etat="pilote:1", taille=(520, 1696)), "a4": dict(asobo="930_4_porte_pilote_dedans_depuis_dehors.png", etat="pilote:1", taille=(1040, 1380)),
 "a3": dict(oeil=(22.61, 31.64, -148.09), cible=(32.7, 16.03, -124.54), champ=47.26, taille=(943, 1316), etat="pilote:1"),
 "u1": dict(jeu=c1, cadre=(470, 340, 690, 560), etat="pilote:1,cabine:1", taille=(1100, 1100)),
 "siege": dict(oeil=(11.4, 25.2, -135), cible=(24.5, 5.5, -129.5), champ=66, taille=(1500, 1000), etat="pilote:0", **INT),
 "siege5": dict(oeil=(11.4, 25.2, -135), cible=(30, 9, -119), champ=74, taille=(1500, 1000), etat="pilote:.5", **INT),
 "siege1": dict(oeil=(11.4, 25.2, -135), cible=(35, 9, -106), champ=70, taille=(1500, 1000), etat="pilote:1", **INT),
 "levier": dict(oeil=(11.5, 11.0, -136), cible=(23.0, 5.2, -127.5), champ=50, taille=(1500, 1000), etat="pilote:0", **INT),
 "levier1": dict(oeil=(11.5, 11.0, -136), cible=(23.0, 5.2, -127.5), champ=50, taille=(1500, 1000), etat="pilote:1", porte=1),
 "tranche": dict(oeil=(16.5, 6.5, -103.5), cible=(24.0, 2.6, -115.5), champ=50, taille=(1100, 1300), etat="pilote:1", porte=1, **OMB),
 "tranche_ar": dict(oeil=(13.5, 8.5, -160.0), cible=(23.0, 9.5, -146.0), champ=52, taille=(1100, 1300), etat="pilote:1", porte=1),
 "oblique": dict(oeil=(28.0, 10.5, -138.0), cible=(19.9, 21.6, -125.2), champ=40, taille=(1500, 1000), etat="pilote:1", **OMB),
 "cadre_av": dict(oeil=(34.0, 9.0, -128.0), cible=(24.4, 1.8, -115.0), champ=44, taille=(1100, 1300), etat="pilote:1", **OMB),
 "cadre_ar": dict(oeil=(36.0, 6.0, -134.0), cible=(23.5, 1.5, -147.5), champ=52, taille=(1100, 1300), etat="pilote:1"),
 "poche": dict(oeil=(11.0, 10.0, -128.0), cible=(22.5, -2.5, -133.0), champ=54, taille=(1500, 1000), etat="pilote:1", porte=1),
 "haut": dict(oeil=(8.0, 15.0, -131.0), cible=(21.5, 19.0, -130.0), champ=70, taille=(1500, 1000), etat="pilote:1", porte=1),
 "arcs": dict(oeil=(15.0, 9.5, -127.5), cible=(23.4, 6.6, -126.2), champ=40, taille=(1500, 1000), etat="pilote:0", **INT),
 "bas": dict(oeil=(10.0, -1.0, -112.0), cible=(23.0, -4.5, -121.5), champ=50, taille=(1500, 1000), etat="pilote:1", porte=1, **OMB),
 "joint": dict(oeil=(13.0, 22.0, -110.0), cible=(21.8, 24.5, -129.0), champ=30, taille=(1500, 1000), etat="pilote:1", porte=1),
 "dehors0": dict(oeil=(62, 14, -128), cible=(24, 8, -128), champ=52, taille=(1300, 1300), etat="pilote:0"),
 "voyants": dict(oeil=(13.5, 20.6, -136.5), cible=(19.6, 23.9, -133.4), champ=52, taille=(1500, 1000), etat="pilote:0", **INT),
 "p330": dict(npz="c330", etat="pilote:1"), "p980": dict(npz="c980", etat="pilote:1"), "phls": dict(npz="chls", etat="pilote:0"),          # cameras calees sur la porte seule, dans son repere ferme : elles la suivent dans son etat
 "glace": dict(oeil=(13.5, 17.5, -126.0), cible=(24.2, 11.0, -123.5), champ=44, taille=(1500, 1000), etat="pilote:0", **INT),
 "glace_de": dict(oeil=(38, 19.0, -118.0), cible=(24.8, 11.0, -125.5), champ=40, taille=(1500, 1000), etat="pilote:0"),
 "joint_ar": dict(oeil=(19.0, 27.0, -160.0), cible=(21.5, 23.0, -146.0), champ=46, taille=(1100, 1300), etat="pilote:1", porte=1),
 "tige": dict(oeil=(36.0, 0.5, -127.0), cible=(25.0, -3.6, -115.5), champ=34, taille=(1500, 1000), etat="pilote:1", **OMB),
 "tige5": dict(oeil=(40.0, 0.5, -131.0), cible=(25.0, -3.6, -116.0), champ=34, taille=(1500, 1000), etat="pilote:.4", **OMB),
 "m8": dict(oeil=(285, 20, -290), cible=(24, 4, -128), champ=26, taille=(1500, 1000), etat="pilote:1"), "m10": dict(oeil=(370, 20, -290), cible=(24, 4, -128), champ=22, taille=(1500, 1000), etat="pilote:1"), "m13": dict(oeil=(480, 20, -300), cible=(24, 4, -128), champ=17, taille=(1500, 1000), etat="pilote:1"),
 "dehors5": dict(oeil=(66, 20, -150), cible=(28, 8, -128), champ=50, taille=(1300, 1300), etat="pilote:.5"),
}
L = {}
def lampes(q):
    for o in L.values(): o.hide_render = True
    for n, x in enumerate(q):
        k = tuple(x)
        if k not in L:
            l = bpy.data.lights.new("APP%d" % len(L), "AREA"); l.energy = x[3]; l.size = 16 * IN; l.color = (1, .96, .90); m = bpy.data.objects.new("APP%d" % len(L), l); m.location = B(x[:3]) * IN; SC.collection.objects.link(m); L[k] = m
        L[k].hide_render = False
def rend(nom, W, H): SC.render.resolution_x, SC.render.resolution_y = int(W * ECH), int(H * ECH); SC.render.filepath = PRE + nom + ".png"; bpy.ops.render.render(write_still=True); print("image", SC.render.filepath, flush=True)
def pose(o, x, y, z): cam.matrix_world = Matrix.Translation(o) @ Matrix((x, y, z)).transposed().to_4x4()
VB3 = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))); vb = lambda p: VB3 @ Vector([float(t) for t in p])
fait = None
for n in O["vues"].split(","):
    v = V[n]
    if "vue_" + n in O: v = {**v, **eval("dict(%s)" % O["vue_" + n])}
    q = PH["vues"][v["photo"]] if "photo" in v else None; e = v.get("etat", q.get("etat", "") if q else ""); e = O.get("etat", e)
    if e != fait: pose_etat(lit(e)); fait = e
    SC.view_settings.exposure = v.get("expo", 0) + float(O.get("plus", 0)); lampes(v.get("lampes", [])); cam.data.shift_x = cam.data.shift_y = 0; cam.data.sensor_width = cam.data.sensor_height = 36; W, H = v.get("taille", (1400, 1000))
    if q:
        c = PH["cameras"][q["photo"]]; W = int(O.get("large_photo", 1200)); H = int(W * q["h"] / q["w"]); cx, cy = c["w"] / 2, c["h"] / 2; k = q["w"] / W; M = (VB3 @ Matrix(c["R"]).transposed() @ Matrix(((1, 0, 0), (0, -1, 0), (0, 0, -1)))).to_4x4(); M.translation = (VB3 @ Vector(c["pos"])) * IN; cam.matrix_world = M; cam.data.sensor_fit = "HORIZONTAL"; cam.data.lens = c["f"] / q["w"] * 36; cam.data.shift_x = .5 - (cx - q["x0"]) / q["w"]; cam.data.shift_y = ((cy - q["y0"]) - H * k / 2) / q["w"]
    elif "npz" in v:
        c = np.load(os.path.join(ICI, "cameras", v["npz"] + ".npz")); P = np.array(MV.etat(**lit(e))["PORTE_PILOTE"], float); R = c["R"] @ P[:3, :3].T; o = P[:3, :3] @ c["pos"] + P[:3, 3]; w, h, f, cx, cy = (float(c[k]) for k in ("w", "h", "f", "cx", "cy")); W, H = 1100, int(1100 * h / w)
        M = (VB3 @ Matrix(R.tolist()).transposed() @ Matrix(((1, 0, 0), (0, -1, 0), (0, 0, -1)))).to_4x4(); M.translation = vb(o) * IN; cam.matrix_world = M; cam.data.sensor_fit = "HORIZONTAL"; cam.data.lens = f / w * 36; cam.data.shift_x = .5 - cx / w; cam.data.shift_y = (cy - h / 2) / w
    elif "asobo" in v:
        K = C930[v["asobo"]]["cam"]; a, r = np.array(K[3:6]), np.array(K[6:9]); u = np.cross(r, a); pose(vb(K[:3]), vb(r), vb(u), vb(-a)); cam.data.sensor_fit = "VERTICAL"; cam.data.lens = 36 / (2 * K[9])
    elif "jeu" in v:
        p = v["jeu"]; cy_, cp, cr = p[3:6]; a = np.array([math.sin(cy_) * math.cos(cp), math.sin(cp), math.cos(cy_) * math.cos(cp)]); r = np.cross(a, (0, 1., 0)); r /= np.linalg.norm(r); h = np.cross(r, a); d, h = r * math.cos(cr) + h * math.sin(cr), h * math.cos(cr) - r * math.sin(cr); pose(vb(p[:3]), vb(d), vb(h), vb(-a)); x0, y0, x1, y1 = v["cadre"]; w = x1 - x0; cam.data.sensor_fit = "HORIZONTAL"; cam.data.lens = p[6] / w * 36; cam.data.shift_x = ((x0 + x1) / 2 - p[7]) / w; cam.data.shift_y = -((y0 + y1) / 2 - p[8]) / w
    else:
        o, t = np.array(v["oeil"], float), np.array(v["cible"], float)
        if v.get("porte"): P = MV.etat(**lit(e))["PORTE_PILOTE"]; o, t = (P[:3, :3] @ o + P[:3, 3]), (P[:3, :3] @ t + P[:3, 3])
        a = t - o; a /= np.linalg.norm(a); r = np.cross(a, (0, 1., 0)); r /= np.linalg.norm(r); u = np.cross(r, a); pose(vb(o) * IN, vb(r), vb(u), vb(-a)); cam.data.sensor_fit = "AUTO"; cam.data.lens = 18 / math.tan(math.radians(v["champ"]) / 2)
    rend(n, W, H)
