import bpy,numpy as np,mathutils as mu
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/img/prise/controle_2/t/sansdec.blend")
e=bpy.data.objects["PP_ETIQUETTE_PRISE"]; g=bpy.data.objects["PP_GARNITURE_HAUT"]
def pts(o): o.data.calc_loop_triangles(); return [o.matrix_world@v.co for v in o.data.vertices],[tuple(t.vertices) for t in o.data.loop_triangles]
b=BVHTree.FromPolygons(*pts(g)); V,T=pts(e); ax=sum((e.matrix_world.to_3x3()@p.normal for p in e.data.polygons),mu.Vector((0,0,0))).normalized(); D=[]
for a,bb,c in T:
    for i in range(13):
        for j in range(13-i):
            p=V[a]+(V[bb]-V[a])*(i/12)+(V[c]-V[a])*(j/12); q,n,_,_=b.find_nearest(p); n=n if n.dot(ax)>0 else -n; D.append((p-q).dot(n)*1000)
D=np.array(D); print("SANSDEC mini %.3f mediane %.3f ; sous 0,3 : %.0f %%"%(D.min(),np.median(D),100*(D<.3).mean()))
