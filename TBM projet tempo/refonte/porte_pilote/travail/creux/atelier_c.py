# -*- coding: utf-8 -*-
"""Etabli : construit quelques fonctions du module porte_pilote et les photographie tout de suite, sans planche ni cuisson (couleur, rugosite et metal des finitions ; vraies images pour les bandes).
bl atelier.py f=levier_int,details_porte [garde=PP_VOYANTS,...] [cache=...] [sortie=prefixe] [vues="nom;ox,oy,oz;tx,ty,tz;champ|..."] [taille=1200x800] [passes=40] [ech=1] [etat=0] [avec=fichier.blend] [plus=0]"""
import sys, os, math, time
sys.dont_write_bytecode = True
A = sys.argv[sys.argv.index("--") + 1:]; O = dict(a.split("=", 1) for a in A if "=" in a)
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.normpath(os.path.join(ICI, "..", "..", "..")); SF = os.path.join(R, "porte_pilote", "travail", "creux", "src", "fuselage"); os.environ.setdefault("PP_CACHE", "1")
for p in (os.path.dirname(SF), SF): sys.path.insert(0, p)
import bpy, numpy as np
from mathutils import Matrix, Vector
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
import finitions as FI, geo, pieces_fus_porte_pilote as M
IN = .0254; t0 = time.time(); D = []
for f in O.get("f", "").split(";" if ";" in O.get("f", "") else ","):
    if not f: continue
    g = getattr(M, f.split(":")[0]); q = g(*[eval(x) for x in f.split(":")[1:]]) if ":" in f else g(); D += q if isinstance(q, list) else [q]
def mat(nom):
    m = geo.matiere(nom); m.use_nodes = True; nt = m.node_tree
    if m.get("fait"): return m
    m["fait"] = 1; b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b is None: nt.nodes.clear(); b = nt.nodes.new("ShaderNodeBsdfPrincipled"); s = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(b.outputs[0], s.inputs[0])
    if nom in ("bande", "couture"):
        T = os.path.join(R, "commun", "bandes"); im = lambda n, c: (lambda i: (setattr(i.colorspace_settings, "name", c), i)[1])(bpy.data.images.load(os.path.join(T, n), check_existing=True)); a = nt.nodes.new("ShaderNodeTexImage"); a.image = im("TBM960_BANDES_ALBD.png", "sRGB"); nt.links.new(a.outputs[0], b.inputs["Base Color"]); nt.links.new(a.outputs[1], b.inputs["Alpha"])
        c = nt.nodes.new("ShaderNodeTexImage"); c.image = im("TBM960_BANDES_COMP.png", "Non-Color"); sp = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(c.outputs[0], sp.inputs[0]); nt.links.new(sp.outputs[1], b.inputs["Roughness"]); nt.links.new(sp.outputs[2], b.inputs["Metallic"]); n = nt.nodes.new("ShaderNodeTexImage"); n.image = im("TBM960_BANDES_NORM.png", "Non-Color"); k = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(n.outputs[0], k.inputs[1]); nt.links.new(k.outputs[0], b.inputs["Normal"]); return m
    c, r, me = FI.F.get(nom, ((.5, .1, .5), .5, 0))[:3]; b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = me
    if nom in ("vitre", "verre_feu", "vitre_cabine"): b.inputs["Alpha"].default_value = .12
    return m
import mouvement_fus as MV; E = float(O.get("etat", 0)); ET = MV.etat(pilote=E); W_ = np.diag([IN, IN, IN, 1.0]) @ geo.VERS_BLENDER; WI = np.linalg.inv(W_); TT = SS = 0; ga = O.get("garde", "").split(",") if O.get("garde") else None; ca = tuple(O.get("cache", "").split(",")) if O.get("cache") else ()
for d in D:
    if (ga and not any(d["nom"].startswith(g) for g in ga)) or (ca and d["nom"].startswith(ca)): 
        if hasattr(d["p"], "data"): d["p"].hide_render = True
        continue
    p = d["p"]; o = geo.objet(p, d["nom"]) if hasattr(p, "f") else p
    if not o.users_collection: bpy.context.scene.collection.objects.link(o)
    if ET.get(d["os_"]) is not None: o.matrix_world = Matrix(W_ @ ET[d["os_"]] @ WI)
    me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); nl = len(me.loops); v = np.empty(nl, int); me.loops.foreach_get("vertex_index", v); no = np.empty(3 * nl, np.float32); me.corner_normals.foreach_get("vector", no); s = len(np.unique(np.c_[v, np.round(no.reshape(-1, 3) * 300)].astype(int), axis=0)); TT += n; SS += s
    print("%6d tri %6d som (sans uv) %-26s %s %s" % (n, s, d["nom"], d.get("atlas"), d["os_"]), flush=True)
print("TOTAL %d triangles ; %.0f s" % (TT, time.time() - t0), flush=True)
for m in list(bpy.data.materials): mat(m.name)
if O.get("vues"):
    if "avec" in O:
        with bpy.data.libraries.load(O["avec"], link=False) as (a, b): b.objects = [x for x in a.objects if x.startswith(tuple(O.get("noms", "").split(",")))]
        for o in b.objects:
            if o: bpy.context.scene.collection.objects.link(o)
        for m in list(bpy.data.materials): mat(m.name) if m.name.split(".")[0] in FI.F else None
    SC = bpy.context.scene; SC.render.engine = "CYCLES"; SC.cycles.samples = int(O.get("passes", 40)); SC.cycles.use_denoising = True; SC.view_settings.view_transform = "AgX"; SC.view_settings.look = "AgX - Medium High Contrast"; SC.view_settings.exposure = float(O.get("plus", .3)); W, H = (int(x) for x in O.get("taille", "1200x800").split("x")); k = float(O.get("ech", 1)); SC.render.resolution_x, SC.render.resolution_y = int(W * k), int(H * k); SC.render.resolution_percentage = 100
    try:
        P = bpy.context.preferences.addons["cycles"].preferences; P.compute_device_type = "OPTIX"; P.get_devices()
        for d in P.devices: d.use = d.type == "OPTIX"
        SC.cycles.device = "GPU"
    except Exception as e: print(e)
    w = bpy.data.worlds.new("M"); SC.world = w; w.use_nodes = True; nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == "BACKGROUND"); tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); r = nt.nodes.new("ShaderNodeValToRGB"); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -1; nt.links.new(tc.outputs["Generated"], sx.inputs[0]); nt.links.new(sx.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], r.inputs[0]); e = r.color_ramp.elements; e[0].color = (.16, .15, .14, 1); e[1].color = (.55, .68, .9, 1); x = e.new(.49); x.color = (.22, .20, .18, 1); x = e.new(.52); x.color = (.85, .88, .92, 1); nt.links.new(r.outputs[0], bg.inputs[0])
    B = lambda p: Vector((p[0], -p[2], p[1])); v3 = lambda s: [float(x) for x in s.split(",")]; s = bpy.data.lights.new("S", "SUN"); s.energy = 2.6; s.angle = .03; so = bpy.data.objects.new("S", s); SC.collection.objects.link(so); so.rotation_euler = (-B(v3(O.get("sdir", "-1.1,1.5,.5")))).to_track_quat("-Z", "Y").to_euler()
    cam = bpy.data.objects.new("C", bpy.data.cameras.new("C")); SC.collection.objects.link(cam); SC.camera = cam; cam.data.clip_start = .004; P = ET["PORTE_PILOTE"]
    for v in O["vues"].split("|"):
        q = v.split(";"); o, t = np.array(v3(q[1])), np.array(v3(q[2])); o, t = (P[:3, :3] @ o + P[:3, 3], P[:3, :3] @ t + P[:3, 3]) if len(q) < 5 else (o, t); z = B(o - t).normalized(); h = Vector((0, 0, 1)); x = h.cross(z).normalized(); y = z.cross(x); cam.matrix_world = Matrix.Translation(B(o) * IN) @ Matrix((x, y, z)).transposed().to_4x4(); cam.data.lens = 18 / math.tan(math.radians(float(q[3])) / 2); SC.render.filepath = O.get("sortie", R + "/porte_pilote/travail/at_") + q[0] + ".png"; bpy.ops.render.render(write_still=True); print("image", SC.render.filepath, "%.0f s" % (time.time() - t0), flush=True)
