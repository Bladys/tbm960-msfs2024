# -*- coding: utf-8 -*-
"""essai_vis.py ens.blend sortie.blend : vis de boudin de l'emplanture en plusieurs finitions (coupelle / tete), pour choisir a l'oeil"""
import sys, bpy, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, file_attente
import famille as FA, finitions
finitions.F.update(getattr(FA, "FINITIONS", {}))
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); o = bpy.data.objects["AILE_VIS_BOUDIN_1"]; me = o.data
def mat(n):
    k = "ESSAI." + n; m = bpy.data.materials.get(k)
    if m is None:
        f = finitions.F[n]; m = bpy.data.materials.new(k); m.use_nodes = True; b = next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*f[0], 1); b.inputs["Roughness"].default_value = f[1]; b.inputs["Metallic"].default_value = f[2]
    if m.name not in me.materials: me.materials.append(m)
    return me.materials.find(m.name)
L = [("garniture_grise", "bronze"), ("garniture_grise", "boitier_beige"), ("garniture_grise", "nickel"), ("garniture_grise", "inox_bleui"), ("soute_gris", "boitier_beige"), ("gris_radiateur", "nickel"), ("soute_gris", "acier_nu"), ("gris_boitier", "boitier_beige")]; n = 32 + 12 + 1 + 2; P = me.polygons; c = np.array([p.center for p in P]) / .0254; print(len(P) / n)
for s in range(len(P) // n):
    a, b = L[s % len(L)]; ia, ib = mat(a), mat(b)
    for k in range(32): P[s * n + k].material_index = ia
    P[s * n + 44].material_index = ib
    if s < 9: print(s, np.round(c[s * n + 44], 1), a, b)
bpy.ops.wm.save_as_mainfile(filepath=A[1])
