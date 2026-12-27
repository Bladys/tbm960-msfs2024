
import bpy, sys
from mathutils.bvhtree import BVHTree
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
MES=('BATI_MOTEUR','SILENTBLOCS','RUBANS_BATI','PLENUM','PLENUM_RACCORD','TUBES_PRELEVEMENT','COLLIERS_PRELEVEMENT','VANNES_PRELEVEMENT','FERRURES_VERTES','GAINES_ANTIFEU','GAINES_ANNELEES','TRESSES','COLLIERS_DURITES')
O={o.name:o for o in bpy.data.objects if o.type=='MESH'}
tot=0
for n in MES:
    if n in O:
        m=O[n].data; m.calc_loop_triangles(); tot+=len(m.loop_triangles); print('TRI',n,len(m.loop_triangles))
print('TRI TOTAL LOT',tot,'TOUT',sum((o.data.calc_loop_triangles() or len(o.data.loop_triangles)) for o in O.values()))
if len(a)>1:
    dg=bpy.context.evaluated_depsgraph_get(); C={}
    def bv(o):
        if o.name not in C:
            M=o.matrix_world; C[o.name]=BVHTree.FromPolygons([M@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
        return C[o.name]
    def bb(o): 
        P=[o.matrix_world@Vector(c) for c in o.bound_box]; return [min(p[i] for p in P) for i in range(3)],[max(p[i] for p in P) for i in range(3)]
    for n in a[1].split(','):
        o=O[n]; l,h=bb(o); R=[]
        for k,q in O.items():
            if k==n: continue
            l2,h2=bb(q)
            if any(l[i]>h2[i] or l2[i]>h[i] for i in range(3)): continue
            t=bv(o).overlap(bv(q))
            if t:
                P=[o.matrix_world@o.data.polygons[i].center for i,_ in t]; s=[-(-p.y)/.0254-3.85 if False else p.y/.0254-3.85 for p in P]
                x=[p.x/.0254 for p in P]; y=[p.z/.0254 for p in P]; R.append((len(t),k,'x %.1f..%.1f y %.1f..%.1f s %.1f..%.1f'%(min(x),max(x),min(y),max(y),min(s),max(s))))
        for z in sorted(R,reverse=True)[:14]: print('CROISE',n,*z)
