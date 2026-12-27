# -*- coding: utf-8 -*-
"""Essai des reglages du cuir noir sans cuisson : la formule de cuisson.py (couleur et rugosite modulees par les memes bruits) et le voile de la patine, rendus en direct, porte ouverte au soleil."""
import sys, os, math
sys.dont_write_bytecode = True
SRC, BL, OUT = sys.argv[sys.argv.index("--") + 1:][:3]; sys.path.insert(0, SRC)
import bpy, numpy as np
from mathutils import Matrix, Vector
import mouvement_fus as K, cuisson as CU
IN = .0254; VB3 = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))); VB = np.array(VB3); bpy.ops.wm.open_mainfile(filepath=BL); SC = bpy.context.scene
for o in list(SC.objects):
    if o.type != "MESH" or not o.name.startswith(("PP_ACCOUDOIR", "PP_GARNITURE", "PP_COUTURES", "PP_TIRETTE", "PP_PEAU", "PP_CAISSON")): bpy.data.objects.remove(o); continue
    m = K.etat(pilote=1.0)[o["os"]]; B = np.eye(4); B[:3, :3] = VB @ m[:3, :3] @ VB.T; B[:3, 3] = VB @ m[:3, 3] * IN; o.matrix_world = Matrix(B) @ o.matrix_world
def cuir(m, coul, rug, vc, vr, voile, maille):
    A = CU.Arbre(m); ma = A.math; n1, n2 = A.bruit(13, 5, .6), A.bruit(95, 6); b = ma("MULTIPLY", ma("SUBTRACT", A.bruit(1 / (maille * IN), 4.0), .5), 6.0)          # b : ecart type voisin de 1, comme bruit3
    var = ma("ADD", ma("MULTIPLY", ma("SUBTRACT", n1, .5), .8), ma("MULTIPLY", ma("SUBTRACT", n2, .5), .7)); c = A.mix(1.0, coul, A.plage(var, -.5, .5, 1 - vc, 1 + vc), "MULTIPLY")
    r = ma("ADD", rug, ma("MULTIPLY", ma("ADD", ma("MULTIPLY", ma("SUBTRACT", n2, .5), 1.2), ma("MULTIPLY", ma("SUBTRACT", n1, .5), .4)), vr * 2)); r = ma("ADD", r, ma("MULTIPLY", b, voile * .8)); r = ma("MINIMUM", ma("MAXIMUM", r, .04), .95)
    p = A.N("ShaderNodeBsdfPrincipled"); A.L(c, p.inputs["Base Color"]); A.L(r, p.inputs["Roughness"]); s = A.N("ShaderNodeOutputMaterial"); A.L(p.outputs[0], s.inputs[0])
SC.render.engine = "CYCLES"; CU.gpu(); SC.cycles.samples = 48; SC.cycles.use_denoising = True; w = bpy.data.worlds.new("ciel"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.45, .58, .80, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .7; SC.world = w
so = bpy.data.lights.new("soleil", "SUN"); so.energy = 4.0; so.angle = .01; ob = bpy.data.objects.new("soleil", so); SC.collection.objects.link(ob); ob.rotation_euler = (VB3 @ Vector((.75, .40, -.75))).to_track_quat("Z", "Y").to_euler()
cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); SC.collection.objects.link(cam); SC.camera = cam; c = VB3 @ Vector((38.0, 2.0, -112.5)) * IN; z = (VB3 @ Vector((.30, .10, -.95))).normalized(); up = Vector((0, 0, 1)); x = up.cross(z).normalized(); y = z.cross(x); cd.lens = 70; cd.sensor_width = 36; large = 20; cam.matrix_world = Matrix.Translation(c + z * large * IN * 70 / 36) @ Matrix((x, y, z)).transposed().to_4x4(); cd.clip_start = .01
SC.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in SC.view_settings.bl_rna.properties["view_transform"].enum_items] else SC.view_settings.view_transform
SC.render.resolution_x, SC.render.resolution_y = 1000, 560
for nom, coul, rug, me, vc, vr, vo, ma_ in (("cuir_avant", (.0200, .0192, .0188), .44, 0, .10, .08, .015, 1.6), ("cuir_apres", (.0200, .0192, .0188), .52, 0, .10, .03, .005, 3.0)):
    for m in bpy.data.materials:
        n = m.name.split(".")[0]
        if n == "cuir_noir": cuir(m, coul, rug, vc, vr, vo, ma_)
        elif n == "garniture_noire": cuir(m, (.0220, .0220, .0230), .55, .08, .06, .010, 3.0)
    SC.render.filepath = os.path.join(OUT, nom + ".png"); bpy.ops.render.render(write_still=True); print("RENDU", nom, flush=True)
