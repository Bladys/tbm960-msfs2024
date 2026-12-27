# -*- coding: utf-8 -*-
"""Cameras de la zone cabine_meubles, partagees par forme.py (gris) et regarde_m.py (vraies matieres).
vue libre : oeil, point vise, focale ; vues calees : cabine_cam.json et mr_cam.json, g11_cam.json (T/cockpit_d/cabine/travail, lecture seule), recadrees comme les photos de images/ref."""
import json, os, math
import bpy
import numpy as np
from mathutils import Vector, Matrix
IN = .0254; T = "H:/TBM 980/TBM 960/TBM projet tempo"; TR = T + "/cockpit_d/cabine/travail"
B = lambda p: Vector((p[0], -p[2], p[1]))

# vues courantes : nom -> (oeil, point vise, focale, largeur, hauteur)
VUES = {
    "table":   ((6, 22, -192), (-21, 2, -203), 24, 1400, 900),
    "gros":    ((-10.5, 11.5, -197), (-22, 4.5, -203.5), 26, 1400, 900),
    "bras_ar": ((-6, 15, -212), (-21.5, .5, -224.5), 26, 1400, 900),
    "bras_av": ((-6, 15, -196), (-21.5, 1.5, -184), 26, 1400, 900),
    "gauche":  ((-6, 20, -200), (22, 3, -184), 24, 1400, 900),
    "volet":   ((8, 13, -196), (22, 6, -191.5), 28, 1400, 900),
    "avant":   ((4, 26, -226), (0, -2, -165), 20, 1400, 900),
    "arriere": ((0, 24, -188), (0, 4, -246), 20, 1400, 900),
    "porte":   ((60, 10, -215), (-20, 0, -205), 35, 1400, 900),
    "assis":   ((-10, 29.7, -226), (-19, 2, -196), 20, 1400, 900),
    "sol":     ((3, 20, -205), (-6, -15.6, -186), 24, 1400, 900),
    "rail":    ((0, -4, -200), (-5, -15.5, -193), 35, 1400, 900),
    "meuble":  ((-2, 14, -184), (12.5, -7, -161), 26, 1400, 900),
    "soute":   ((0, 14, -232), (0, 2, -262), 20, 1400, 900),
    "ecran":   ((-9, 20, -199), (-22.7, 15, -197), 35, 1400, 900),
    "prise":   ((-13, 6, -212), (-22, -.6, -226), 45, 1400, 900),
    # passager assis au fond a droite, yeux a 1,11 m du sol (y 28,0) : a 1,15 m et a -232 l oeil est deja dans la garniture du plafond
    "ass_devant": ((-9, 28.0, -227), (2, 16, -160), 18, 1400, 900),
    "ass_gauche": ((-9, 28.0, -227), (22, 6, -196), 18, 1400, 900),
    "ass_table":  ((-9, 28.0, -227), (-20, 3, -205), 20, 1400, 900),
    "ass_haut":   ((-9, 26.0, -226), (0, 40, -200), 18, 1400, 900),
    "ass_sol":    ((-9, 28.0, -227), (0, -15, -205), 18, 1400, 900),
    # joueur debout au pied de l'escalier : yeux a 1,70 m du sol, sol a y -54 (cotes_train.py)
    "debout":     ((74, 12.9, -217), (0, -4, -212), 24, 1400, 900),
    "seuil":      ((40, 24, -217), (-14, -12, -205), 20, 1400, 900),
    # rangements et soute, sieges retires (option sans=)
    "rang_d":     ((3, 18, -186), (-14, -6, -160), 24, 1400, 900),
    "rang_g":     ((-3, 18, -186), (14, -6, -160), 24, 1400, 900),
    "soute_b":    ((6, 26, -214), (-2, 4, -262), 18, 1400, 900),
    "soute_d":    ((-4, 18, -238), (-10, -4, -266), 20, 1400, 900),
    "niche":   ((12, 14, -198), (22.5, 7, -191.8), 45, 1400, 900),
    "bout_po": ((-12, 9, -214), (-21.5, -3, -208.5), 45, 1400, 900),
    "aile":    ((8, 18, -206), (21, 3.5, -186), 32, 1400, 900),
    "aile_ar": ((-6, 16, -236), (-20.5, 2.5, -226), 28, 1400, 900),
    "ancre":      ((5, 6, -226), (10.5, -8, -245), 35, 1400, 900),
    # joueur a pied, de loin, porte ouverte : 8, 10 et 13 m, la ou le jeu montre le niveau 1
    "loin8":      ((342, 13, -205), (0, -4, -212), 70, 1400, 900),
    "loin10":     ((421, 13, -205), (0, -4, -212), 85, 1400, 900),
    "loin13":     ((539, 13, -205), (0, -4, -212), 110, 1400, 900),
    "couture":    ((4, -1, -212), (0, -15.6, -204), 45, 1400, 900),
}
# vues calees : nom -> (fichier, camera, taille d'origine du calage, cadre x0 y0 x1 y1 dans cette taille, photo de images/ref au meme cadrage)
_K = 6720 / 2400
CALEES = {
    "p02av": ("cabine_cam.json", "EB237652", (6720, 4480), tuple(v * _K for v in (830, 740, 1300, 1130)), "fhahf_droite_av.jpg"), "p02ar": ("cabine_cam.json", "EB237652", (6720, 4480), tuple(v * _K for v in (1100, 740, 1760, 1130)), "fhahf_droite_ar.jpg"),
    "p06": ("mr_cam.json", "M3", (1000, 667), (330, 180, 800, 470), "mr_table.jpg"), "p07": ("mr_cam.json", "M4", (1000, 667), (120, 200, 860, 540), "mr_face.jpg"),
    "p21d": ("g11_cam.json", None, (1524, 854), (150, 460, 720, 820), "london_droite.jpg"), "p21g": ("g11_cam.json", None, (1524, 854), (940, 460, 1460, 820), "london_gauche.jpg"),
}


def camera():
    c = bpy.data.objects.get("CAM_M")
    if c is None: c = bpy.data.objects.new("CAM_M", bpy.data.cameras.new("CAM_M")); bpy.context.scene.collection.objects.link(c)
    c.data.clip_start = .004; c.data.clip_end = 200; c.data.sensor_fit = "HORIZONTAL"; c.data.sensor_width = 36; c.data.shift_x = c.data.shift_y = 0; bpy.context.scene.camera = c; return c


def rend(f):
    bpy.context.scene.render.filepath = f; bpy.ops.render.render(write_still=True); print("image", f, flush=True)


def libre(f, oeil, vise, focale, w=1400, h=900):
    c = camera(); SC = bpy.context.scene; SC.render.resolution_x, SC.render.resolution_y = int(w), int(h); e, v = B(oeil) * IN, B(vise) * IN; z = (e - v).normalized(); u = Vector((0, 0, 1)) if abs(z.z) < .98 else Vector((0, 1, 0)); x = u.cross(z).normalized(); y = z.cross(x); c.data.lens = focale; c.matrix_world = Matrix.Translation(e) @ Matrix((x, y, z)).transposed().to_4x4(); rend(f)


def calee(f, fichier, nom, taille, cadre=None, w=1200):
    """camera [cx,cy,cz, rx,ry,rz, f, px, py, k1, k2] calee sur une image de `taille` pixels ; cadre : morceau rendu"""
    from math import sin, cos
    q = json.load(open(os.path.join(TR, fichier), encoding="utf-8")); q = q[nom] if nom else q; q = q["p"] if isinstance(q, dict) and "p" in q else q; r = np.array(q[3:6], float); t = np.linalg.norm(r); k = r / max(t, 1e-12); K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); R = np.eye(3) + sin(t) * K + (1 - cos(t)) * K @ K; R = R @ np.diag([-1, -1, 1.0])
    x0, y0, x1, y1 = cadre or (0, 0, *taille); W, H = x1 - x0, y1 - y0; h = round(w * H / W); SC = bpy.context.scene; SC.render.resolution_x, SC.render.resolution_y = w, h; c = camera(); b = lambda v: Vector((v[0], -v[2], v[1])); M = Matrix((b(R[0]), -b(R[1]), -b(R[2]))).transposed().to_4x4(); M.translation = B(q[:3]) * IN; c.matrix_world = M
    c.data.lens = q[6] / W * 36; c.data.shift_x = .5 - (q[7] - x0) / W; c.data.shift_y = ((q[8] - y0) - H / 2) / W; rend(f)


def rendu(expo=.5, passes=32, ciel=.8, soleil=0.0, lampes=((0, 31, -185, 14), (0, 31, -215, 14), (0, 31, -245, 14)), sdir=(1.2, 1.6, .7)):
    SC = bpy.context.scene; SC.render.engine = "CYCLES"; SC.cycles.samples = passes; SC.cycles.use_denoising = True; SC.cycles.use_adaptive_sampling = True; SC.render.resolution_percentage = 100; SC.view_settings.view_transform = "AgX"; SC.view_settings.look = "AgX - Medium High Contrast"; SC.view_settings.exposure = expo
    try:
        P = bpy.context.preferences.addons["cycles"].preferences; P.compute_device_type = "OPTIX"; P.get_devices()
        for d in P.devices: d.use = d.type == "OPTIX"
        SC.cycles.device = "GPU"
    except Exception as e: print("carte graphique indisponible :", e)
    if SC.world is None: SC.world = bpy.data.worlds.new("MONDE")
    SC.world.use_nodes = True; nt = SC.world.node_tree; nt.nodes.clear(); g = nt.nodes.new("ShaderNodeBackground"); o = nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(g.outputs[0], o.inputs[0]); g.inputs[0].default_value = (.86, .90, .95, 1); g.inputs[1].default_value = ciel
    if soleil: s = bpy.data.lights.new("SOLEIL_M", "SUN"); s.energy = soleil; s.angle = math.radians(1.2); so = bpy.data.objects.new("SOLEIL_M", s); SC.collection.objects.link(so); so.rotation_euler = (-B(sdir)).to_track_quat("-Z", "Y").to_euler()
    for i, (x, y, a, w) in enumerate(lampes): l = bpy.data.lights.new("LAMPE_M%d" % i, "AREA"); l.energy = w; l.size = 16 * IN; l.color = (1, .96, .90); m = bpy.data.objects.new("LAMPE_M%d" % i, l); m.location = B((x, y, a)) * IN; SC.collection.objects.link(m)
