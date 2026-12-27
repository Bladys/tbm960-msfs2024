# -*- coding: utf-8 -*-
"""Images de presentation depuis TBM960_ENSEMBLE.blend, sans modifier le fichier (Cycles, carte graphique si elle est disponible).
blender --background --python rendre.py -- <dossier du projet> <dossier des images> [vues separees par des virgules] [largeur] [echantillons]"""
import sys, os, math, time
sys.dont_write_bytecode = True
import bpy
from mathutils import Vector, Matrix

A = sys.argv[sys.argv.index("--") + 1:]; PROJET, SORTIE = A[0], A[1]; CHOIX = A[2].split(",") if len(A) > 2 and A[2] != "-" else None; LARGEUR = int(A[3]) if len(A) > 3 else 1920; ECH = int(A[4]) if len(A) > 4 else 128
bpy.ops.wm.open_mainfile(filepath=os.path.join(PROJET, "TBM960_ENSEMBLE.blend")); SC = bpy.context.scene; CMD = bpy.data.objects["COMMANDES"]; IN = .0254; T0 = time.time()
VB = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))                       # x gauche de l'avion, y haut, z vers le nez -> axes Blender
GROUPE = {c.name: {o.name for o in c.all_objects if o.type == "MESH"} for c in bpy.data.collections}
HORS = [g for g in ("TRAIN", "FUSELAGE") if g in GROUPE]                 # montres par rendre_train.py et rendre_fus.py ; ces images-ci presentent le nez seul
HELICE, NEZ, BLOC = ["PALES", "MECANISME", "INTERNE", "CONE"], ["MOTEUR", "ENTOURAGE", "CAPOT"], ["MOTEUR", "ENTOURAGE"]

SC.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences
for t in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
    try:
        pr.compute_device_type = t; pr.get_devices()
        if any(d.type == t for d in pr.devices):
            break
    except Exception:
        pass
for d in pr.devices:
    d.use = d.type != "CPU"
SC.cycles.device = "GPU"; SC.cycles.samples = ECH; SC.cycles.use_denoising = True; SC.cycles.max_bounces = 10; SC.view_settings.view_transform = "AgX"; SC.view_settings.look = "AgX - Medium High Contrast"; SC.render.image_settings.file_format = "PNG"

# studio : fond clair en degrade vu par la camera, plafond et sol pour les reflets, trois panneaux
for o in list(bpy.data.collections["PRESENTATION"].objects):
    if o.type == "LIGHT":
        bpy.data.objects.remove(o)
w = bpy.data.worlds.new("STUDIO"); SC.world = w; w.use_nodes = True; nt = w.node_tree; N, L = nt.nodes, nt.links; N.clear()


def rampe(source, *pts):
    r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position, e[0].color = pts[0][0], (*pts[0][1], 1); e[1].position, e[1].color = pts[-1][0], (*pts[-1][1], 1)
    for p, c in pts[1:-1]:
        e.new(p).color = (*c, 1)
    r.color_ramp.interpolation = "EASE"; L.new(source, r.inputs[0]); return r.outputs[0]


tc = N.new("ShaderNodeTexCoord"); s = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], s.inputs[0]); m = N.new("ShaderNodeMapRange"); m.inputs["From Min"].default_value = -1; L.new(s.outputs["Z"], m.inputs[0])
ciel = rampe(m.outputs[0], (0, (.27, .26, .25)), (.47, (.36, .35, .33)), (.53, (.62, .64, .66)), (.75, (.95, .98, 1.02)), (1, (1.25, 1.28, 1.32)))
d = N.new("ShaderNodeVectorMath"); d.operation = "DISTANCE"; L.new(tc.outputs["Window"], d.inputs[0]); d.inputs[1].default_value = (.5, .52, 0); fond = rampe(d.outputs["Value"], (0, (.60, .585, .555)), (.45, (.40, .39, .37)), (.8, (.20, .195, .185)))
lp = N.new("ShaderNodeLightPath"); mix = N.new("ShaderNodeMixShader"); b1, b2, out = N.new("ShaderNodeBackground"), N.new("ShaderNodeBackground"), N.new("ShaderNodeOutputWorld"); b1.inputs[1].default_value = .62
L.new(ciel, b1.inputs[0]); L.new(fond, b2.inputs[0]); L.new(lp.outputs["Is Camera Ray"], mix.inputs[0]); L.new(b1.outputs[0], mix.inputs[1]); L.new(b2.outputs[0], mix.inputs[2]); L.new(mix.outputs[0], out.inputs[0])
LUM = []
for p, e, tx, ty in (((2.6, 2.6, 3.0), 210, 3.4, .9), ((-3.2, 1.6, 1.2), 120, 1.2, 3.0), ((.5, 3.4, -4.4), 170, 3.2, 1.2)):
    l = bpy.data.lights.new("PANNEAU", "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y, l.energy = tx, ty, e; o = bpy.data.objects.new("PANNEAU", l); SC.collection.objects.link(o); LUM.append((o, Vector(p), e, tx, ty))
AP = bpy.data.objects.new("APPOINT", bpy.data.lights.new("APPOINT", "AREA")); AP.data.size = .5; SC.collection.objects.link(AP)
cam = SC.camera; cam.data.clip_start = .01; cam.data.clip_end = 200


def variante(dossier):
    for im in bpy.data.images:
        nom = os.path.basename(bpy.path.abspath(im.filepath).replace("\\", "/"))
        if nom.startswith("TBM960_"):
            v = os.path.join(PROJET, dossier or "texture", nom); v = v if os.path.exists(v) else os.path.join(PROJET, "texture", nom)
            if os.path.normcase(os.path.normpath(bpy.path.abspath(im.filepath))) != os.path.normcase(os.path.normpath(v)):
                im.filepath = v; im.reload()


def vue(nom, centre, direction, largeur, ratio=.625, focale=70, sans=(), portes=0, bouchon=0, pas=19.5, tour=0, livree=None, cote=1, appoint=0):
    """centre en pouces ; direction de l'objet vers la camera ; largeur du cadre au centre, en pouces ; sans : groupes ou pieces caches."""
    if CHOIX and nom not in CHOIX and nom[:2] not in CHOIX:
        return
    variante(livree); cache = set().union(*(GROUPE.get(g, {g}) for g in list(sans) + HORS)) if list(sans) + HORS else set()
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.hide_render = o.name in cache
    for c in bpy.data.collections:
        c.hide_render = False
    CMD["PORTE_GAUCHE"] = CMD["PORTE_DROITE"] = float(portes); CMD["BOUCHON_HUILE"] = float(bouchon); CMD["ROTATION_HELICE"] = float(tour); CMD.update_tag(); f = 90 - pas; SC.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
    d = (VB @ Vector(direction)).normalized(); c = VB @ Vector(centre) * IN; x = Vector((0, 0, 1)).cross(d).normalized(); y = d.cross(x); cam.data.lens = focale; cam.matrix_world = Matrix.Translation(c + d * largeur * IN * focale / 36) @ Matrix((x, y, d)).transposed().to_4x4()
    k = max(.35, min(1.5, largeur / 110))                                # les panneaux suivent la taille du sujet et le cote regarde
    for o, p, e, tx, ty in LUM:
        q = VB @ Vector((p[0] * cote, p[1], p[2])) * k; o.location = c + q; o.rotation_euler = (-q).to_track_quat("-Z", "Y").to_euler(); o.data.energy = e * k * k; o.data.size, o.data.size_y = tx * k, ty * k
    AP.data.energy = 75 * appoint; AP.location = c + d * 1.7 + Vector((0, 0, -.08)); AP.rotation_euler = (c - AP.location).to_track_quat("-Z", "Y").to_euler()          # lumiere d'appoint pour voir au fond de la prise d'air
    SC.render.resolution_x, SC.render.resolution_y = LARGEUR, int(LARGEUR * ratio); SC.render.filepath = os.path.join(SORTIE, nom + ".png"); bpy.ops.render.render(write_still=True); print("RENDU", nom, "%.0f s" % (time.time() - T0), flush=True)


# helice
vue("01_helice", (0, 0, 4), (-.50, .20, .85), 104, 1.0, sans=NEZ)
vue("02_face", (0, 0, 0), (0, 0, 1), 100, 1.0, sans=NEZ)
vue("03_cone_retire", (0, 0, 1), (-.42, .30, .86), 38, .75, sans=NEZ + ["CONE"])
vue("04_mecanisme", (0, 0, 2), (-.60, .42, .68), 21, .75, sans=NEZ + ["CONE"])
vue("05_arriere", (0, 0, -1), (-.42, .32, -.85), 40, .75, sans=NEZ, cote=-1)
vue("06_anneau_beta", (0, 0, -3.4), (-.34, .30, -.89), 18, .75, sans=NEZ + ["CONE"], cote=-1)
vue("07_pale", (-1, 26, 0), (-.40, .10, .91), 44, 1.25, sans=NEZ, pas=30)
vue("08_cone_noir", (0, 0, 5), (-.62, .22, .76), 46, .75, sans=NEZ, livree="texture.CONE_NOIR")
# ensemble
vue("09_ensemble", (1, 1, -26), (.66, .20, .73), 150, .66, tour=18)
vue("10_portes_ouvertes", (2, 6, -33), (.80, .26, .54), 150, .70, tour=18, portes=100)
vue("11_cote_droit", (-1, 1, -26), (-.72, .16, .68), 150, .66, tour=-18, cote=-1)
vue("12_prise_air", (.5, -11, -6), (.17, .0, .985), 46, .62, pas=86.1, appoint=1)
vue("13_prise_air_detail", (1, -14, -9), (.46, .03, .89), 37, .62, sans=HELICE, appoint=.8)
vue("14_echappement", (15, -1, -23), (.86, .12, .50), 46, .62, tour=18)
vue("21_sortie_echappement", (21.5, -1.5, -31), (.80, .17, -.58), 40, .62, tour=18)
vue("15_compartiment", (11, 2.5, -54), (.86, .34, .38), 47, .66, portes=100, sans=["PORTE_G", "PORTE_G_INT", "TIRANT_G", "TIGE_G", "FERRURE_TIRANT_G"])
# moteur
vue("16_moteur", (0, -4, -44), (.78, .24, .58), 104, .62, sans=["CAPOT"] + HELICE)
vue("17_moteur_droite", (0, -4, -44), (-.80, .22, .56), 104, .62, sans=["CAPOT"] + HELICE, cote=-1)
vue("18_moteur_seul", (0, 0, -38), (.70, .22, .68), 84, .62, sans=["CAPOT", "ENTOURAGE"] + HELICE)
vue("19_reducteur", (0, 1, -9), (.62, .26, .74), 32, .68, sans=["CAPOT", "ENTOURAGE"] + HELICE)
vue("20_blanc_neutre", (1, 1, -26), (.62, .22, .75), 146, .66, tour=18, livree="texture.BLANC_NEUTRE")
