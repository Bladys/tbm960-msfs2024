# -*- coding: utf-8 -*-
"""porte ôtée : quelles pièces de la caisse voit-on par l'ouverture, et par quelle face"""
import bpy, numpy as np; from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gpu/caisse/ensemble.blend",load_ui=False)
for n in ("PORTE_G","DOUBLURE_PORTE","MOUSSE_PORTE","CHARNIERE_PORTE","VERROU_CADRE","VERROU_PALETTE","VERROU_PATTE","VIS_VERROU"): bpy.data.objects.remove(bpy.data.objects["CAISSE_"+n])
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); sc=bpy.context.scene; n={}
B=lambda q: Vector((q[0]*.0254,-q[2]*.0254,q[1]*.0254)); rng=np.random.default_rng(1)
for _ in range(60000):
    a=np.array([14.6+rng.uniform(4,90),rng.uniform(5,75),-rng.uniform(-40,110)]); b=np.array([13.6,rng.uniform(34,53),-rng.uniform(4,60)])
    p,q=B(a),B(b); d=(q-p).normalized(); ok,co,no,i,ob,_m=sc.ray_cast(dg,p,d)
    if not ok or co.x>13.4*.0254: continue
    m=ob.data.materials[ob.data.polygons[i].material_index].name; k=("dessous" if no.z<-.9 else "dessus" if no.z>.9 else "cote",ob.name,m); n[k]=n.get(k,0)+1
for k,v in sorted(n.items(),key=lambda q:-q[1]):
    if k[1].startswith("CAISSE") : print("RAY",v,k)
print("RAY total",sum(n.values()))
