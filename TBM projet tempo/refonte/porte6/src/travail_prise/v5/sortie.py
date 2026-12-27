# bl sortie.py : sortie/pieces6_porte.blend contre v5/ctl : meme prise ? etiquette a quelle distance ?
import bpy,numpy as np; from mathutils.bvhtree import BVHTree; from mathutils import Vector
T="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/"; R=[]
for f in ("sortie/pieces6_porte.blend","src/travail_prise/v5/ctl/gele_pieces6_porte.blend"):
    bpy.ops.wm.open_mainfile(filepath=T+f); g=bpy.data.objects["PP_GARNITURE_HAUT"]; e=bpy.data.objects["PP_ETIQUETTE_PRISE"]; V=[g.matrix_world@v.co for v in g.data.vertices]; b=BVHTree.FromPolygons(V,[list(p.vertices) for p in g.data.polygons]); e.data.calc_loop_triangles(); ax=sum((p.normal for p in e.data.polygons),Vector()); r=[]
    for t in e.data.loop_triangles:
        A=[e.matrix_world@e.data.vertices[i].co for i in t.vertices]
        for i in range(9):
            for j in range(9-i): p=A[0]*(1-(i+j)/8)+A[1]*(i/8)+A[2]*(j/8); q,n,k,d=b.find_nearest(p); r.append(d*1000*(1 if (p-q).dot(ax)>0 else -1))
    g.data.calc_loop_triangles(); print(f,len(g.data.loop_triangles),"tri ; etiquette mini %.2f mediane %.2f maxi %.2f"%(min(r),np.median(r),max(r))); R.append((np.array(V),b))
print("ecart max entre les deux garnitures (mm)",max(R[1][1].find_nearest(Vector(p))[3] for p in R[0][0])*1000)
