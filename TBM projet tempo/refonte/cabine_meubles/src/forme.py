# -*- coding: utf-8 -*-
"""Essai de forme : construit les pieces du module en cours (src/v2) sans planche, les compte, et rend des vues simples.
bl forme.py <dossier images> <prefixe> vues=table,gros [gris=1] [pieces=NOM,NOM] [passes=24] [expo=.5] [blend=<fichier>] [verso=1]"""
import sys, os, time
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[sys.argv.index("--") + 1:]; D, PRE = A[:2]; O = dict(a.split("=", 1) for a in A[2:] if "=" in a)
SF = os.path.join(os.path.dirname(os.path.dirname(ICI)), "avion", "src", "fuselage"); sys.path[:0] = [os.path.join(ICI, "v2"), ICI, SF]
import bpy
import numpy as np
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
from geo import objet
from finitions import F
import vues_m as VM
t = time.time(); import pieces_fus_cabine_meubles as M
L = M.pieces(); print("construit en %.1f s" % (time.time() - t)); tot = 0; R = {}
COUL = dict(z_cuir_paroi=(.376, .309, .238, .50, 0), z_moule_paroi=(.28, .23, .178, .46, 0), z_doublure=(.02, .019, .018, .6, 0), z_sable=(.61, .533, .418, .58, 0), z_chrome=(.70, .70, .70, .12, 1), z_alu_rail=(.45, .45, .45, .36, 1), z_plastique=(.02, .02, .021, .4, 0), z_carte=(.8, .8, .78, .4, 0), composite_noir=(.018, .018, .02, .22, 0), moquette=(.083, .063, .047, .95, 0), bande=(.03, .03, .03, .7, 0), couture=(.5, .45, .36, .6, 0))
for d in L:
    if "pieces" in O and not any(d["nom"].startswith(x) for x in O["pieces"].split(",")): continue
    p = d["p"]; o = p if hasattr(p, "data") else objet(p, d["nom"], angle=getattr(p, "angle", 35.0)); o.name = d["nom"]
    if o.name not in bpy.context.scene.collection.objects and not o.users_collection: bpy.context.scene.collection.objects.link(o)
    o.data.calc_loop_triangles(); n = len(o.data.loop_triangles); tot += n; R[d["nom"]] = n; aire = sum(f.area for f in o.data.polygons) / .0254 ** 2; print("  %-30s %6d tri  %7.0f in2  %s %s" % (d["nom"], n, aire, d.get("atlas", "?"), d.get("detail", "")))
print("total %d triangles, %d pieces" % (tot, len(R)))
for m in bpy.data.materials:
    m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); c = COUL.get(m.name) or (*F[m.name][0], F[m.name][1], F[m.name][2]) if (m.name in COUL or m.name in F) else (.5, .5, .5, .5, 0)
    if "gris" in O and m.name not in ("z_chrome",): c = (.42, .42, .42, .42, 0)
    b.inputs["Base Color"].default_value = (*c[:3], 1); b.inputs["Roughness"].default_value = c[3]; b.inputs["Metallic"].default_value = c[4]
    if "verso" in O:                                                             # une face vue de dos devient rouge vif : ce que le jeu ne dessinerait pas
        nt = m.node_tree; g = nt.nodes.new("ShaderNodeNewGeometry"); x = nt.nodes.new("ShaderNodeMixShader"); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (1, 0, .02, 1); s = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); nt.links.new(g.outputs["Backfacing"], x.inputs[0]); nt.links.new(b.outputs[0], x.inputs[1]); nt.links.new(e.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], s.inputs[0])
if "blend" in O: bpy.ops.wm.save_as_mainfile(filepath=O["blend"], compress=False)
VM.rendu(float(O.get("expo", .5)), int(O.get("passes", 24)), float(O.get("ciel", .8)))
for v in (x for x in O.get("vues", "").split(",") if x):
    e, c, f, w, h = VM.VUES[v]; VM.libre(os.path.join(D, PRE + "_" + v + ".png"), e, c, f, w, h)
