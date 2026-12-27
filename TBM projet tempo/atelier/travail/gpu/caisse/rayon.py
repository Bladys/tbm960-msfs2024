# -*- coding: utf-8 -*-
"""qui voit-on par la grille : lance des rayons depuis la caméra de la planche A et nomme les objets touchés"""
import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import bpy, numpy as np; from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gpu/caisse/ensemble.blend",load_ui=False)
c=np.array([21.5,35.66,-29.65]); z=np.array([.6401,.0093,.7682]); z/=np.linalg.norm(z); large,foc,W,R=118.7,98.7,1536,.6667
d=large*foc/36; o=c+z*d; x=np.cross([0,1,0],z); x/=np.linalg.norm(x); y=np.cross(z,x); dg=bpy.context.evaluated_depsgraph_get(); sc=bpy.context.scene; H=round(W*R); n={}
B=lambda q: Vector((q[0]*.0254,-q[2]*.0254,q[1]*.0254))
for a in sys.argv[sys.argv.index("--")+1:]:
    x0,y0,x1,y1=map(float,a.split(","))
    for u in np.linspace(x0,x1,60):
        for v in np.linspace(y0,y1,60):
            r=x*(u-W/2)*large/W-y*(v-H/2)*large/W-z*d; r/=np.linalg.norm(r); p=B(o); q=(B(o+r)-p).normalized(); ok,co,no,i,ob,_=sc.ray_cast(dg,p,q)
            if ok: k=(ob.name,ob.data.materials[ob.data.polygons[i].material_index].name if ob.data.materials else ""); n[k]=n.get(k,0)+1
for k,v in sorted(n.items(),key=lambda q:-q[1])[:25]: print("RAY",v,k)
