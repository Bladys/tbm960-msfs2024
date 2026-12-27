# -*- coding: utf-8 -*-
"""Vu comme en jeu : faces arriere invisibles (on voit au travers), fond magenta. Fichier maitre du juge pose volet/aileron, puis fichier d'export de l'auteur (lu seulement)."""
import sys, os, math
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(os.path.dirname(ICI))); os.environ["FAMILLE"] = "aile"
sys.path.insert(0, R + "/atelier/commun"); import chemin, famille as FA
import bpy, numpy as np, mouvement as K
from mathutils import Matrix, Vector
IN = .0254; VB = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))); OUT = R + "/ailes/juge/images/dos"; os.makedirs(OUT, exist_ok=True)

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

VUES = [("arr", (130, -10, -180), (0, .1, -1), 210), ("arr_bas", (130, -12, -175), (.1, -.5, -1), 200), ("arr_haut", (130, -8, -180), (-.1, .45, -1), 200), ("dessous", (138, -10, -160), (0, -1, .001), 236), ("dessus", (138, -3, -160), (0, 1, .001), 236),
        ("volet_bas_ar", (110, -16, -182), (.3, -.75, -1), 60), ("volet_haut_ar", (110, -13, -182), (.3, .55, -1), 60), ("volet_ext", (175, -9, -180), (-.3, -.6, -1), 50), ("racine", (45, -18, -175), (-.6, -.2, -1), 45), ("bout", (238, 4, -150), (.8, .25, -.6), 50)]

bpy.ops.wm.open_mainfile(filepath=R + "/essais/juge_ailes/projet/TBM960_AILES.blend")
SC, M, cam = decor(); P = [o for o in SC.objects if o.type == "MESH" and "os" in o]; REPOS = {o.name: o.matrix_world.copy() for o in P}; VBn = np.array(VB)
for o in P:
    if o.get("cote", "") == "d": o.hide_render = True
    elif any(mm and ("GLACE" in mm.name or "ETIQUETTE" in mm.name or "TOLE" in mm.name) for mm in o.data.materials): o.hide_render = True
    o.data.materials.clear(); o.data.materials.append(M)
for nom_e, etat in (("v0", {}), ("v1", dict(volet=1.0)), ("v45", dict(volet=.45)), ("am", dict(aileron=-20.0)), ("ap", dict(aileron=15.0))):
    T = K.etat(**etat)
    for o in P:
        if o["os"] in K.CHAINES: continue
        m = T[o["os"]]; B = np.eye(4); B[:3, :3] = VBn @ m[:3, :3] @ VBn.T; B[:3, 3] = VBn @ m[:3, 3] * IN; o.matrix_world = Matrix(B.tolist()) @ REPOS[o.name]
    for n, c, d, l in (VUES if nom_e in ("v0", "v1") else VUES[:3] + VUES[5:8]):
        vue(SC, cam, nom_e + "_" + n, c, d, l)

# export de l'auteur : ce que le joueur aura (faces effacees par l'exporteur comprises)
F = R + "/essais/ailes/projet/TBM960_AILES_EXPORT.blend"
if os.path.exists(F):
    bpy.ops.wm.open_mainfile(filepath=F); SC, M, cam = decor()
    L = [o for o in SC.objects if o.type == "MESH"]; print("EXPORT objets", len(L), [o.name for o in L][:30], "collections", [c.name for c in bpy.data.collections][:40], flush=True)
