# -*- coding: utf-8 -*-
"""Vues de dos du juge (dos4.py) refaites sur l'export de l'essai 5 : quatre collections, magenta = on voit au travers. Compte les pixels magenta entoures d'aile."""
import sys, os, math
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(ICI)); os.environ["FAMILLE"] = "aile"
sys.path.insert(0, R + "/atelier/commun"); import chemin, famille as FA
import bpy, numpy as np, mouvement as K
from mathutils import Matrix, Vector
IN = .0254; VB = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))); OUT = R + "/ailes/images/finaldos"; os.makedirs(OUT, exist_ok=True)

def decor():
    SC = bpy.context.scene; SC.render.engine = "CYCLES"; SC.cycles.samples = 4; SC.cycles.use_denoising = False; SC.cycles.max_bounces = 2; SC.cycles.transparent_max_bounces = 64; SC.view_settings.view_transform = "Standard"
    try:
        pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
        for d in pr.devices: d.use = d.type != "CPU"
        SC.cycles.device = "GPU"
    except Exception as e: print(e)
    w = bpy.data.worlds.new("M"); SC.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (1, 0, 1, 1)
    m = bpy.data.materials.new("JEU"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); g = nt.nodes.new("ShaderNodeNewGeometry"); mx = nt.nodes.new("ShaderNodeMixShader"); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission")
    dt = nt.nodes.new("ShaderNodeVectorMath"); dt.operation = "DOT_PRODUCT"; nt.links.new(g.outputs["Normal"], dt.inputs[0]); nt.links.new(g.outputs["Incoming"], dt.inputs[1]); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = .03; mr.inputs["To Max"].default_value = .55; nt.links.new(dt.outputs["Value"], mr.inputs[0]); nt.links.new(mr.outputs[0], em.inputs[0])
    nt.links.new(g.outputs["Backfacing"], mx.inputs[0]); nt.links.new(em.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    cam = bpy.data.objects.new("CJ", bpy.data.cameras.new("CJ")); SC.collection.objects.link(cam); SC.camera = cam; cam.data.clip_start = .005
    return SC, m, cam

def vue(SC, cam, nom, c, d, large, focale=70, W=1200, H=900):
    c = VB @ Vector(c) * IN; z = (VB @ Vector(d)).normalized(); x = Vector((0, 0, 1)).cross(z); x = x.normalized() if x.length > 1e-3 else Vector((1, 0, 0)); y = z.cross(x)
    cam.data.lens = focale; cam.matrix_world = Matrix.Translation(c + z * large * IN * focale / 36) @ Matrix((x, y, z)).transposed().to_4x4(); SC.render.resolution_x, SC.render.resolution_y = W, H; SC.render.filepath = os.path.join(OUT, nom + ".png"); bpy.ops.render.render(write_still=True); print("image", nom, flush=True)

def preparer(garde):
    SC, M, cam = decor()
    T = bpy.data.materials.new("VIDE"); T.use_nodes = True; nt = T.node_tree; nt.nodes.clear(); o_ = nt.nodes.new("ShaderNodeOutputMaterial"); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); nt.links.new(tr.outputs[0], o_.inputs[0])
    for o in SC.objects:
        if o.type == "MESH":
            o.hide_render = not garde(o)
            if not o.material_slots: o.data.materials.append(M)
            for s in o.material_slots:
                nm = s.material.name if s.material else ""; s.material = T if any(k in nm for k in ("GLACE", "ETIQUETTE", "VITRE")) else M
    return SC, M, cam
VS = (("saumon_dessous", (238, 3, -137), (.1, -1, -.1), 16), ("saumon_dessous_ar", (238, 3, -150), (.1, -1, -.6), 24), ("saumon_dessus", (238, 5, -145), (0, 1, .3), 24), ("racine_dessus", (40, -10, -175), (0, 1, -.3), 30))


for col in ("TBM960_AILE_GAUCHE_LOD0", "TBM960_AILE_GAUCHE_LOD1", "TBM960_AILE_DROITE_LOD0", "TBM960_AILE_DROITE_LOD1"):
    bpy.ops.wm.open_mainfile(filepath=R + "/assemblage/aile/projet/TBM960_AILES_EXPORT.blend"); G = {o.name for o in bpy.data.collections[col].all_objects}; s = -1 if "DROITE" in col else 1
    for c in bpy.data.collections: c.hide_render = False
    SC, M, cam = preparer(lambda o: o.name in G)
    for n, c, d, l in VS: vue(SC, cam, col[12:] + "_" + n, (s * c[0], c[1], c[2]), (s * d[0], d[1], d[2]), l)
