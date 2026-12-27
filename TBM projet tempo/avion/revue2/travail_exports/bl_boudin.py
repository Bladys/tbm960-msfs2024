import bpy,sys,numpy as np,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=A[0]);IN=.0254
def arete(me):
    me.calc_loop_triangles();a=sum(p.area for p in me.polygons)/IN**2;return math.sqrt(2.31*a/max(1,len(me.loop_triangles))),len(me.loop_triangles)
def mesh(o,ratio=1):
    x=o.copy();x.data=o.data.copy();x.parent=None;x.matrix_world=o.matrix_world.copy();bpy.context.scene.collection.objects.link(x);x.modifiers.clear()
    if ratio<1: d=x.modifiers.new('d','DECIMATE');d.decimate_type='COLLAPSE';d.ratio=ratio;d.use_collapse_triangulate=True
    g=bpy.context.evaluated_depsgraph_get();g.update();m=x.evaluated_get(g).to_mesh();m.calc_loop_triangles();P=[o.matrix_world@v.co for v in m.vertices];T=[tuple(t.vertices) for t in m.loop_triangles];bpy.data.objects.remove(x);return P,T
print([ (o.name,o.get('garde'),o.get('niv'))+tuple(round(v,2) for v in arete(o.data)) for o in bpy.data.objects if o.name.startswith(('QUEUE_BOUDIN','QUEUE_DERIVE','QUEUE_PLAN','QUEUE_DIRECTION_G','QUEUE_PROFONDEUR','QUEUE_TAB','PEAU_','ISSUE_CADRE'))],flush=True)
def couvert(bou,peau,dirs,rb,rp):
    Pb,Tb=mesh(bpy.data.objects[bou],rb);Pp,Tp=mesh(bpy.data.objects[peau],rp);t=BVHTree.FromPolygons([tuple(p) for p in Pp],Tp);b=BVHTree.FromPolygons([tuple(p) for p in Pb],Tb)
    # grille de rayons venant du cote : premier objet touche dans l'emprise du boudin d'origine
    P0,T0=mesh(bpy.data.objects[bou],1);b0=BVHTree.FromPolygons([tuple(p) for p in P0],T0);A0=np.array([tuple(p) for p in P0]);lo,hi=A0.min(0),A0.max(0);r=[]
    for d in dirs:
        d=Vector(d);ax=[i for i in range(3) if abs(d[i])<.5];n=ok=0
        for u in np.arange(lo[ax[0]],hi[ax[0]],.012):
            for v in np.arange(lo[ax[1]],hi[ax[1]],.012):
                p=[0,0,0];p[ax[0]]=u;p[ax[1]]=v;k=3-sum(ax);p[k]=-3*d[k] if abs(d[k])>.5 else 0;p=Vector(p)
                h0=b0.ray_cast(p,d)
                if h0[0] is None: continue
                n+=1;hb=b.ray_cast(p,d);hp=t.ray_cast(p,d)
                if hb[0] is not None and (hp[0] is None or hb[3]<=hp[3]): ok+=1
        r.append(round(100*ok/max(1,n)))
    print(bou,'rapport boudin',rb,len(Tb),'tri ; peau',rp,len(Tp),'tri ; boudin encore visible %',r,flush=True)
for rb,rp in ((1,1),(.2,.2),(.04,.04),(.2,.04),(.04,.2),(.2,.2),(.5,.04),(.1,.1)):
    couvert('QUEUE_BOUDIN_DERIVE','QUEUE_DERIVE',((-1,0,0),(1,0,0)),rb,rp)
