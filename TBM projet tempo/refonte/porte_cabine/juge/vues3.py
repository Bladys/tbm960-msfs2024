# -*- coding: utf-8 -*-
import sys, os
import numpy as np
D = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(D, "vues_juge.py"), encoding="utf-8").read(); src = src[:src.index('lot = OPT["lot"]')]
exec(compile(src, os.path.join(D, "vues_juge.py"), "exec"))
CAS = [("chant_ar", (23.5, 6, -251), (22.6, 5, -238.6), 50, (1000, 1300), [(519, 790), (475, 850), (490, 390)]),
       ("renf_coin", (11, -2, -207), (21, -11, -200), 45, (1300, 1000), [(662, 680), (750, 700)]),
       ("coin_ar", (9, -26, -247), (19, -13, -236), 55, (1300, 1000), [(607, 448), (460, 560)]),
       ("bas", (-12, -28, -202), (21, -6, -218), 35, (1400, 1100), [(430, 990), (444, 1043), (500, 1040)])]
pose_etat(dict(cabine=1.0)); dg = bpy.context.evaluated_depsgraph_get(); M = Mo(1.0)
caches = [o for o in SC.objects if o.type == "MESH" and o.hide_render]
for o in caches: o.hide_viewport = True
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
for nom, oeil, cible, foc, taille, pix in CAS:
    W, H = taille; o, c = tr(M, oeil), tr(M, cible); h = M[:3, :3] @ np.array((0, 1.0, 0)); a = c - o; a /= np.linalg.norm(a); r = np.cross(a, h); r /= np.linalg.norm(r); u = np.cross(r, a); f = foc / 36 * W
    for x, y in pix:
        d = a * f + r * (x + .5 - W / 2) - u * (y + .5 - H / 2); d /= np.linalg.norm(d); P = B(o * IN); got = []
        for k in range(3):
            hit, loc, nor, idx, ob, mw = SC.ray_cast(dg, P, B(d).normalized())
            if not hit: break
            q = mw.inverted() @ loc
            got.append("%s [%s] porte_fermee=%s" % (ob.name, ob.data.materials[ob.data.polygons[idx].material_index].name if idx < len(ob.data.polygons) else "?", np.round(tr(np.linalg.inv(M), (loc.x / IN, loc.z / IN, -loc.y / IN)), 1).tolist()))
            P = loc + B(d).normalized() * .0005
        print("PIXEL", nom, (x, y), " | ".join(got))
for o in caches: o.hide_viewport = False
# memes points de vue en argile (sans texture ni ombre) : forme seule
m = bpy.data.materials.new("ARGILE"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); so = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfDiffuse"); bs.inputs[0].default_value = (.45, .45, .45, 1); nt.links.new(bs.outputs[0], so.inputs[0]); SC.view_layers[0].material_override = m
for nom, oeil, cible, foc, taille, pix in CAS: plan("argile_" + nom, oeil, cible, foc, taille=taille)
SC.view_layers[0].material_override = None
plan("h_red", (16, 4, -250), (22, 6, -238.5), 80, taille=(1000, 1000))
