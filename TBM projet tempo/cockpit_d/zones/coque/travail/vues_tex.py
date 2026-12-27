# -*- coding: utf-8 -*-
"""vues_tex.py (Blender) : la coque avec ses trois cartes, les autres zones en gris sombre et sieges beiges, sans grains.  ... -- essai|final [ech=48] [seules=nom,nom] """
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail")
from monte import *
import math
A_ = sys.argv[sys.argv.index("--") + 1:]; E = "essai" in A_; S_ = W + "essai/" if E else Z + "sortie/"; ECH = ([int(a[4:]) for a in A_ if a.startswith("ech=")] or [40])[0]; SEUL = ([a[7:].split(",") for a in A_ if a.startswith("seules=")] or [None])[0]; X = W + "images/tex_" + ("e" if E else "f") + "_"
bpy.ops.wm.open_mainfile(filepath=S_ + "coque_bas.blend")
def image(s, data): i = bpy.data.images.load(S_ + "texture/CKP_COQUE_%s.png" % s); i.colorspace_settings.name = "Non-Color" if data else "sRGB"; return i
I = {s: image(s, s != "ALBD") for s in ("ALBD", "COMP", "NORM")}
def neuve(m):
    A = MA.Arbre(m); p = A.N("ShaderNodeBsdfPrincipled"); o = A.N("ShaderNodeOutputMaterial"); A.L(p.outputs[0], o.inputs[0]); return A, p
for m in bpy.data.materials:
    if m.name.startswith("CKP_COQUE"):
        A, p = neuve(m); t = {}
        for s in I: t[s] = A.N("ShaderNodeTexImage"); t[s].image = I[s]
        A.L(t["ALBD"].outputs[0], p.inputs["Base Color"]); c = A.N("ShaderNodeSeparateColor"); A.L(t["COMP"].outputs[0], c.inputs[0]); A.L(c.outputs[1], p.inputs["Roughness"]); A.L(c.outputs[2], p.inputs["Metallic"])
        g = A.N("ShaderNodeSeparateColor"); A.L(t["NORM"].outputs[0], g.inputs[0]); k = A.N("ShaderNodeCombineColor"); v = A.N("ShaderNodeMath"); v.operation = "SUBTRACT"; v.inputs[0].default_value = 1.0; A.L(g.outputs[1], v.inputs[1]); A.L(g.outputs[0], k.inputs[0]); A.L(v.outputs[0], k.inputs[1]); k.inputs[2].default_value = 1; n = A.N("ShaderNodeNormalMap"); A.L(k.outputs[0], n.inputs["Color"]); A.L(n.outputs[0], p.inputs["Normal"])
vitre_simple(); V = np.load(W + "voisins.npz")
for z in [k[:-2] for k in V.files if k.endswith("|v")]:
    me = bpy.data.meshes.new("v_" + z); me.from_pydata(B_(V[z + "|v"]).tolist(), [], V[z + "|t"].tolist()); m = bpy.data.materials.new("v_" + z); A, p = neuve(m); p.inputs["Base Color"].default_value = (.36, .27, .18, 1) if z == "sieges" else (.02, .02, .022, 1); p.inputs["Roughness"].default_value = .55; me.materials.append(m); bpy.context.scene.collection.objects.link(bpy.data.objects.new("v_" + z, me))
P = np.load(W + "porte_refonte.npz")
for z in [k[:-2] for k in P.files if k.endswith("|v")]:
    if "VITRE" in z or "VERRE" in z: continue
    me = bpy.data.meshes.new("p_" + z); me.from_pydata(B_(P[z + "|v"]).tolist(), [], P[z + "|t"].tolist()); m = bpy.data.materials.get("p_c" if "CLAIR" in z else "p_g") or bpy.data.materials.new("p_c" if "CLAIR" in z else "p_g"); A, p = neuve(m); p.inputs["Base Color"].default_value = (.56, .535, .48, 1) if "CLAIR" in z else (.376, .309, .238, 1); p.inputs["Roughness"].default_value = .55; me.materials.append(m); bpy.context.scene.collection.objects.link(bpy.data.objects.new("p_" + z, me))
RE.prepare("jour", ECH, (1200, 760)); bpy.context.scene.cycles.device = "CPU"; bpy.context.scene.cycles.denoising_use_gpu = False
vues = dict(pilote=((11.4, 25.2, -135), (0, 17, -110), 78), plafond=((0, 17, -152), (0, 34, -136), 80), droite=((9, 24, -140), (-22, 14, -126), 70), gauche=((-8, 25, -142), (22, 19, -128), 70), coin=((-1, 24.5, -150), (-15.5, 28, -128), 34), casquette=((6, 26, -134), (3, 21.5, -114), 60), bas=((4, 10, -140), (-21, -4, -124), 60))
for n, (o, v, c) in vues.items():
    if SEUL and n not in SEUL: continue
    RE._camera(o, v, c, d_lum=.8); RE.fait(X + n + ".png")
