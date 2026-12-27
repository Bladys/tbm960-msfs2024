# bl etiq.py : distance de l'etiquette a la garniture
import bpy,sys,numpy as np; from mathutils.bvhtree import BVHTree
for f in ("sortie/pieces6_porte.blend","src/travail_prise/pieces6_porte_v1.blend"):
    bpy.ops.wm.open_mainfile(filepath="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/"+f); g=bpy.data.objects["PP_GARNITURE_HAUT"]; e=bpy.data.objects["PP_ETIQUETTE_PRISE"]; me=g.data; b=BVHTree.FromPolygons([g.matrix_world@v.co for v in me.vertices],[list(p.vertices) for p in me.polygons])
    P=[e.matrix_world@v.co for v in e.data.vertices]+[e.matrix_world@p.center for p in e.data.polygons]; r=[]
    for p in P: q,n,i,d=b.find_nearest(p); r.append((p-q).dot(n)*1000)
    c=np.mean([list(p) for p in P],0); print(f,"etiquette devant la surface mm min %.3f max %.3f"%(min(r),max(r)),"centre",c.round(4),"matieres",[m.name for m in me.materials],"tri",sum(len(p.vertices)-2 for p in me.polygons))
