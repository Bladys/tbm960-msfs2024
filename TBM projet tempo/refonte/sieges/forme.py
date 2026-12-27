# -*- coding: utf-8 -*-
"""Forme en gris, dans Blender, sans passer par les planches : bl forme.py <dossier du module> <prefixe d'images> [vues=a,b] [taille=900x700] [ech=48] [gris=1] [rang=MI,AR] [garde=fichier.blend]
Construit pieces_fus_sieges (pris d'abord dans <dossier du module>), compte les triangles, controle les faces, puis rend quelques vues avec un eclairage de studio."""
import sys, os, math, time
A = sys.argv[sys.argv.index("--") + 1:]; O = dict(a.split("=", 1) for a in A[2:] if "=" in a); T = "H:/TBM 980/TBM 960/TBM projet tempo"; SF = T + "/refonte/avion/src/fuselage"; sys.dont_write_bytecode = True; sys.path.insert(0, SF); sys.path.insert(0, A[0])
import bpy, numpy as np
from mathutils import Vector
t0 = time.time()
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
import pieces_fus_sieges as M, geo, rubans as RB
from finitions import F
L = M.pieces(); n = 0; obs = []
for d in L:
    p = d["p"]; o = p if hasattr(p, "data") else geo.objet(p, d["nom"], angle=getattr(p, "angle", 35.0)); o.name = d["nom"]; o.data.calc_loop_triangles(); k = len(o.data.loop_triangles); n += k; o["lettre"] = d["atlas"]; obs.append((o, d)); print("  %-36s %-2s %6d t %6d sommets" % (d["nom"], d["atlas"], k, len(o.data.vertices)))
print("total %d triangles, %.1f s" % (n, time.time() - t0), flush=True)
B = T + "/refonte/commun/bandes/"
for m in bpy.data.materials:
    m.use_nodes = True; nt = m.node_tree; b = next((x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"), None)
    if b is None: b = nt.nodes.new("ShaderNodeBsdfPrincipled"); s = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(b.outputs[0], s.inputs[0])
    if m.name in ("bande", "couture"):
        i = nt.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(B + "TBM960_BANDES_ALBD.png", check_existing=True); nt.links.new(i.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .7
        if m.name == "couture": nt.links.new(i.outputs[1], b.inputs["Alpha"])
    elif m.name in F:
        c, r, me = F[m.name][:3]; c = (.61, .533, .418) if m.name == "cuir_clair" else c; b.inputs["Base Color"].default_value = (*c, 1) if not O.get("gris") or m.name != "cuir_clair" else (.45, .45, .45, 1); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = me
S = bpy.context.scene; S.render.engine = "CYCLES"
try:
    pr = bpy.context.preferences.addons["cycles"].preferences
    for ty in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
        try: pr.compute_device_type = ty; pr.get_devices()
        except Exception: continue
        if any(x.type == ty for x in pr.devices): break
    for x in pr.devices: x.use = x.type != "CPU"
    S.cycles.device = "GPU" if any(x.use for x in pr.devices) else "CPU"
except Exception as e: print(e)
S.cycles.samples = int(O.get("ech", 48)); S.cycles.use_denoising = True; W, H = map(int, O.get("taille", "900x700").split("x")); S.render.resolution_x, S.render.resolution_y = W, H; S.render.film_transparent = False; w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.75, .8, .9, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .55; S.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in S.view_settings.bl_rna.properties["view_transform"].enum_items] else S.view_settings.view_transform
def V(p): return Vector((p[0] * .0254, -p[2] * .0254, p[1] * .0254))
def lampe(p, c, e, t):
    l = bpy.data.lights.new("l", "AREA"); l.energy = e; l.size = t; q = bpy.data.objects.new("l", l); S.collection.objects.link(q); q.location = V(p); q.rotation_euler = (V(c) - V(p)).to_track_quat("-Z", "Y").to_euler()
sol = bpy.data.meshes.new("sol"); sol.from_pydata([V((x, -15.6, a)) for x, a in ((-60, -110), (60, -110), (60, -300), (-60, -300))], [], [(0, 1, 2, 3)]); q = bpy.data.objects.new("sol", sol); S.collection.objects.link(q); m = bpy.data.materials.new("sol"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.05, .05, .05, 1); m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .95; sol.materials.append(m)
lampe((34, 44, -196), (0, 5, -215), 26, .9); lampe((-46, 30, -230), (0, 5, -215), 9, 1.2); lampe((0, 46, -150), (0, 5, -200), 16, 1.0)
VU = dict(ho=((-6, 22, -168), (6, 2, -214), 34), mi3=((-2.5, 19, -226), (13, 0, -182), 34), mig=((-3, 14, -212), (12.5, -2, -186), 40), poste=((-1.5, 21, -139), (10.5, 5, -190), 40), dosd=((2, 12, -148), (12.5, 2, -182), 40), ph20=((31, 18, -188), (9.5, 4, -222), 34), arcote=((40, 4, -204), (12, 0, -224), 42), nez=((30, 4, -196), (15, -4, -214), 60), dessous=((2, -9, -222), (12, -4, -192), 34), epaule=((1.5, 17, -160), (6, 10.5, -183), 60), charn=((30, -2, -226), (17, -3, -232), 60), boucle=((9, 12, -206), (6, 0, -227), 60), tete=((22, 22, -196), (10, 17, -230), 60), allee=((0, 8, -160), (0, -2, -230), 26))
for v in O.get("vues", "mi3,poste,ph20,ho").split(","):
    p, c, f = VU[v] if v in VU else eval(O[v]); cam = bpy.data.cameras.new(v); q = bpy.data.objects.new(v, cam); S.collection.objects.link(q); q.location = V(p); q.rotation_euler = (V(c) - V(p)).to_track_quat("-Z", "Y").to_euler(); cam.lens = float(f); cam.clip_start = .01; S.camera = q; S.render.filepath = A[1] + "_" + v + ".png"; bpy.ops.render.render(write_still=True); print("rendu", v, "%.0f s" % (time.time() - t0), flush=True)
if O.get("garde"): bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=O["garde"], compress=True)
