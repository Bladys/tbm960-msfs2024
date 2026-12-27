# -*- coding: utf-8 -*-
"""Images du train avant avec ses textures finales, pose sur un parking, sans modifier les fichiers (Cycles, carte graphique si elle est disponible).
blender --background --python rendre_train.py -- <dossier du projet> <dossier des images> [vues separees par des virgules ou -] [largeur] [echantillons] [avec=TBM960_HELICE.blend@4/18,TBM960_MOTEUR.blend]

Ciel : « portland_landing_pad » de Poly Haven (domaine public), livre avec Blender. avec= : ajoute au-dessus du train les pieces d'autres fichiers maitres du projet, figees a l'image
donnee apres @ (4 : pales en drapeau) et tournees autour de l'axe de l'helice de l'angle donne apres / ; les vues n01 a n05 montrent alors le nez sur son train."""
import sys, os, math, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector, Matrix
from cotes import calage_blender
import msfs, cotes_train as K, mouvement_train as MV

A = sys.argv[sys.argv.index("--") + 1:]; Q = dict(a.split("=", 1) for a in A if "=" in a); A = [a for a in A if "=" not in a]; PROJET, SORTIE = A[0], A[1]; CHOIX = A[2].split(",") if len(A) > 2 and A[2] != "-" else None; LARGEUR = int(A[3]) if len(A) > 3 else 1920; ECH = int(A[4]) if len(A) > 4 else 160
msfs.active(); bpy.ops.wm.open_mainfile(filepath=os.path.join(PROJET, "TBM960_TRAIN.blend")); SC = bpy.context.scene; IN = .0254; T0 = time.time(); os.makedirs(SORTIE, exist_ok=True)
VB = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))                       # x gauche de l'avion, y haut, a vers le nez -> axes Blender
for o in list(bpy.data.collections["PRESENTATION"].objects):
    if o.type == "LIGHT": bpy.data.objects.remove(o)


def fige(f, image=0, tour=0.0):
    """copies fixes des pieces d'un autre fichier maitre, dans l'etat de l'image demandee."""
    with bpy.data.libraries.load(f if os.path.isabs(f) else os.path.join(PROJET, f), link=False) as (src, dst): dst.objects = [n for n in src.objects]
    L = [o for o in dst.objects if o is not None]; c = bpy.data.collections.new("TEMPORAIRE"); SC.collection.children.link(c)
    for o in L: c.objects.link(o)
    SC.frame_set(image); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); R = Matrix.Rotation(math.radians(tour), 4, "Y"); n = 0
    if "HELICE" in os.path.basename(f).upper(): R = Matrix(calage_blender().tolist()) @ R                          # helice posee sur son axe incline
    for o in L:
        if o.type == "MESH" and len(o.data.polygons):
            e = o.evaluated_get(dg); x = bpy.data.objects.new("FIGE_" + o.name, bpy.data.meshes.new_from_object(e, depsgraph=dg)); x.matrix_world = R @ e.matrix_world; SC.collection.objects.link(x); n += 1
    for o in L: bpy.data.objects.remove(o)
    bpy.data.collections.remove(c); print("ajoute", os.path.basename(f), n, "pieces")


for f in [f for f in Q.get("avec", "").split(",") if f]:
    f, _, k = f.partition("@"); k, _, a = k.partition("/"); fige(f, int(k or 0), float(a or 0))

SC.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences
for t in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
    try:
        pr.compute_device_type = t; pr.get_devices()
        if any(d.type == t for d in pr.devices): break
    except Exception: pass
for d in pr.devices: d.use = d.type != "CPU"
SC.cycles.device = "GPU"; SC.cycles.samples = ECH; SC.cycles.use_denoising = True; SC.cycles.max_bounces = 12; SC.cycles.transparent_max_bounces = 16; SC.view_settings.view_transform = "AgX"; SC.view_settings.look = "AgX - High Contrast"; SC.render.image_settings.file_format = "PNG"

# ------------------------------------------------------------------ ciel, soleil, sol, ombre du fuselage
w = bpy.data.worlds.new("PARKING"); SC.world = w; w.use_nodes = True; nt = w.node_tree; N, L = nt.nodes, nt.links; N.clear(); ciel = os.path.join(bpy.utils.system_resource("DATAFILES"), "studiolights", "world", "city.exr")
tc, mp, env, bg, out = (N.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexEnvironment", "ShaderNodeBackground", "ShaderNodeOutputWorld")); env.image = bpy.data.images.load(ciel); L.new(tc.outputs["Generated"], mp.inputs[0]); L.new(mp.outputs[0], env.inputs[0]); L.new(env.outputs[0], bg.inputs[0]); L.new(bg.outputs[0], out.inputs[0]); bg.inputs[1].default_value = .80
sol = bpy.data.objects.new("SOL", bpy.data.meshes.new("SOL")); z = K.SOL * IN; sol.data.from_pydata([(-60, -60, z), (60, -60, z), (60, 60, z), (-60, 60, z)], [], [(0, 1, 2, 3)]); SC.collection.objects.link(sol); m = bpy.data.materials.new("PARKING"); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; p = next(n for n in N if n.type == "BSDF_PRINCIPLED"); tc = N.new("ShaderNodeTexCoord")


def bruit(ech, det, dist=0.0):
    n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = ech; n.inputs["Detail"].default_value = det; n.inputs["Distortion"].default_value = dist; L.new(tc.outputs["Object"], n.inputs["Vector"]); return n.outputs[0]


def rampe(x, *pts):
    r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position, e[0].color = pts[0][0], (*pts[0][1], 1); e[1].position, e[1].color = pts[-1][0], (*pts[-1][1], 1)
    for a, c in pts[1:-1]: e.new(a).color = (*c, 1)
    L.new(x, r.inputs[0]); return r.outputs[0]


def melange(f, a, b, typ="MIX"):
    n = N.new("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = typ; e = [s for s in n.inputs if s.type == "RGBA"]; k = [s for s in n.inputs if s.type == "VALUE"][0]
    for s, v in ((k, f), (e[0], a), (e[1], b)):
        if hasattr(v, "links"): L.new(v, s)
        else: s.default_value = v
    return [s for s in n.outputs if s.type == "RGBA"][0]


vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 190; L.new(tc.outputs["Object"], vo.inputs["Vector"]); grain = rampe(vo.outputs["Color"], (0, (.045, .043, .040)), (.5, (.098, .094, .088)), (1, (.185, .178, .168)))
L.new(melange(1.0, melange(1.0, grain, rampe(bruit(1.3, 6, .4), (.30, (.62, .62, .62)), (.70, (1.15, 1.14, 1.12))), "MULTIPLY"), rampe(bruit(7, 5), (.35, (.82, .82, .82)), (.65, (1.08, 1.08, 1.08))), "MULTIPLY"), p.inputs["Base Color"]); p.inputs["Roughness"].default_value = .86
b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .55; b.inputs["Distance"].default_value = .0016; L.new(vo.outputs["Distance"], b.inputs["Height"]); L.new(b.outputs["Normal"], p.inputs["Normal"]); sol.data.materials.append(m)
toit = bpy.data.objects.new("OMBRE_FUSELAGE", bpy.data.meshes.new("OMBRE_FUSELAGE")); AV = -98 if Q.get("avec") else -30; V = [(-24, -16, AV), (24, -16, AV), (24, -16, -330), (-24, -16, -330)]; toit.data.from_pydata([tuple(VB @ Vector(v) * IN) for v in V], [], [(0, 1, 2, 3)]); SC.collection.objects.link(toit); toit.visible_camera = False; n = bpy.data.materials.new("DESSOUS"); n.use_nodes = True; q = next(x for x in n.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); q.inputs["Base Color"].default_value = (.03, .03, .032, 1); q.inputs["Roughness"].default_value = .5; toit.data.materials.append(n)
so = bpy.data.objects.new("SOLEIL", bpy.data.lights.new("SOLEIL", "SUN")); so.data.energy = 2.6; so.data.angle = .02; so.data.color = (1, .95, .87); SC.collection.objects.link(so)
# glace : vrai verre en rendu ; le materiau du simulateur (transparence simple) reste celui du fichier
g = bpy.data.materials.get("TBM960_GLACE_PHARE")
if g:
    v = bpy.data.materials.new("GLACE_RENDU"); v.use_nodes = True; q = next(x for x in v.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); q.inputs["Base Color"].default_value = (.97, .985, 1, 1); q.inputs["Roughness"].default_value = .015; q.inputs["Transmission Weight"].default_value = 1; q.inputs["IOR"].default_value = 1.47
    for o in bpy.data.objects:
        if o.type == "MESH":
            for s in o.material_slots:
                if s.material == g: s.link = "OBJECT"; s.material = v
cam = SC.camera; cam.data.clip_start = .01; cam.data.clip_end = 200; cam.data.sensor_width = 36


def vue(nom, centre, d, large, focale=70, ratio=.8, image=410, tourne=0.0, soleil=(.55, .75, .5), force=1.0, ouvert=0.0, avec_sol=True, T=False, ombre=True):
    """centre et d (de l'objet vers la camera) dans le repere H, ou dans celui de la jambe si T ; large : largeur du cadre au centre, en pouces ; tourne : angle du ciel ; ouvert : ouverture du diaphragme (0 = tout net) ; ombre : ombre portee du fuselage (a couper quand on montre le mecanisme seul)."""
    if CHOIX and nom not in CHOIX and nom.split("_")[0] not in CHOIX: return
    if T: centre, d = K.t(*centre), K.dt(*d)
    SC.frame_set(int(image)); sol.hide_render = not avec_sol; toit.hide_render = not ombre; c = VB @ Vector(centre) * IN; e = (VB @ Vector(d)).normalized(); x = Vector((0, 0, 1)).cross(e); x = x.normalized() if x.length > 1e-3 else Vector((1, 0, 0)); y = e.cross(x)
    cam.data.lens = focale; cam.data.shift_x = cam.data.shift_y = 0; cam.matrix_world = Matrix.Translation(c + e * large * IN * focale / 36) @ Matrix((x, y, e)).transposed().to_4x4(); cam.data.dof.use_dof = ouvert > 0
    if ouvert: cam.data.dof.focus_distance = large * IN * focale / 36; cam.data.dof.aperture_fstop = ouvert
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(tourne)); s = VB @ Vector(soleil); so.rotation_euler = (-s).to_track_quat("-Z", "Y").to_euler(); so.data.energy = 4.6 * force
    SC.render.resolution_x, SC.render.resolution_y = LARGEUR, int(LARGEUR * ratio); SC.render.filepath = os.path.join(SORTIE, nom + ".png"); bpy.ops.render.render(write_still=True); print("RENDU", nom, "%.0f s" % (time.time() - T0), flush=True)


vue("t01_gauche", (0, -38.5, -51), (.78, .06, .62), 45, tourne=120, soleil=(.75, .55, .65), ouvert=5.6)
vue("t02_droite", (0, -38.5, -51), (-.76, .06, .65), 45, tourne=-60, soleil=(-.75, .55, .65), ouvert=5.6)
vue("t03_face", (0, -37, -48), (.10, .02, 1), 40, ratio=1.0, tourne=60, soleil=(.45, .6, .9), ouvert=5.6)
vue("t04_phare", (.6, 18.6, 3.2), (.28, -.05, 1), 11.5, T=True, tourne=60, soleil=(.6, .6, .9), ouvert=11)
vue("t05_compas", (.2, 11.6, 3.0), (.62, .10, .80), 12.5, T=True, tourne=120, soleil=(.75, .5, .7), ouvert=11)
vue("t06_roue", (-1.5, .2, 0), (-.86, .12, .45), 18, T=True, tourne=-60, soleil=(-.8, .5, .55), ouvert=11)
vue("t07_fourche", (1.5, 3.5, 0), (.90, .10, .42), 20, T=True, tourne=120, soleil=(.8, .5, .6), ouvert=11)
vue("t08_puits", (0, -22, -62), (-.36, -.62, .70), 44, tourne=-40, soleil=(-.35, .25, .9), force=.8, avec_sol=False, ombre=False)
vue("t09_mecanisme", (3, -14, -64), (.80, .38, .46), 40, tourne=100, soleil=(.6, .8, .5), avec_sol=False, ombre=False)
vue("t10_mouvement", (0, -30, -64), (.80, -.10, .60), 58, image=118, tourne=120, soleil=(.75, .55, .65), avec_sol=False, ombre=False)
vue("t11_rentre", (0, -26, -66), (.55, -.70, .45), 62, image=0, tourne=120, soleil=(.5, -.2, .8), avec_sol=False, ombre=False)
if Q.get("avec"):                                                              # nez complet sur son train
    vue("n01_nez_et_train", (0, -14, -34), (.72, .10, .69), 142, ratio=.72, tourne=120, soleil=(.75, .60, .55), ouvert=0)
    vue("n02_face", (0, -9, -20), (.10, .02, 1), 112, ratio=.95, tourne=60, soleil=(.45, .60, .90), ouvert=0)
    vue("n03_profil", (0, -14, -36), (1, .03, .06), 142, ratio=.66, tourne=120, soleil=(.80, .60, .30), ouvert=0)
    vue("n04_droite", (0, -14, -34), (-.72, .10, .69), 142, ratio=.72, tourne=-60, soleil=(-.75, .60, .55), ouvert=0)
    vue("n05_train_rentre", (0, -10, -38), (.66, -.34, .67), 142, ratio=.72, image=0, tourne=120, soleil=(.75, .25, .55), avec_sol=False)
    vue("n06_manoeuvre", (0, -20, -44), (.78, -.16, .60), 128, ratio=.74, image=118, tourne=120, soleil=(.75, .35, .55), avec_sol=False)
