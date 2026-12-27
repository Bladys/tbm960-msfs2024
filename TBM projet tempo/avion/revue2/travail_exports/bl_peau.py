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
def mesure(nom,dirs,ratios):
    o=bpy.data.objects.get(nom)
    if o is None: print(nom,'absent');return
    ar,n0=arete(o.data);act=max(.009,(ar/14)**2);P0,T0=mesh(o,1);b0=BVHTree.FromPolygons([tuple(p) for p in P0],T0);A0=np.array([tuple(p) for p in P0]);lo,hi=A0.min(0),A0.max(0);out=[]
    for r in [act]+list(ratios):
        P,T=mesh(o,min(1,r));b=BVHTree.FromPolygons([tuple(p) for p in P],T);res=[]
        for d in dirs:
            d=Vector(d);k=max(range(3),key=lambda i:abs(d[i]));ax=[i for i in range(3) if i!=k];n=mq=0
            for u in np.arange(lo[ax[0]],hi[ax[0]],.03):
                for v in np.arange(lo[ax[1]],hi[ax[1]],.03):
                    p=[0,0,0];p[ax[0]]=u;p[ax[1]]=v;p[k]=(lo if d[k]>0 else hi)[k]-math.copysign(1,d[k]);p=Vector(p);h0=b0.ray_cast(p,d)
                    if h0[0] is None: continue
                    n+=1;h=b.ray_cast(p,d)
                    if h[0] is None or h[3]>h0[3]+.05: mq+=1
            res.append((round(mq*9.0),round(100*mq/max(1,n))))
        out.append('%s%.3f:%d tri, trou %s cm2 (%%)'%('ACTUEL ' if r==act else '',r,len(T),res))
    print(nom,n0,'tri, arete %.2f po |'%ar,' | '.join(out),flush=True)
R=(.02,.045,.09)
H=((0,0,-1),)
mesure('PEAU_AV_G',((0,0,-1),(-1,0,0)),R);mesure('PEAU_AV_D',((0,0,-1),(1,0,0)),R);mesure('PEAU_MI_G',((-1,0,0),),R);mesure('PEAU_AR_V',((0,0,1),),R);mesure('PC_TOLE',((0,0,-1),(-1,0,0)),R);mesure('PP_PEAU',((-1,0,0),),R);mesure('SOUTE_PORTE_PEAU',((-1,0,0),),R);mesure('ISSUE_PEAU',((1,0,0),),R)
mesure('QUEUE_PROFONDEUR_GAUCHE',((0,0,-1),),R);mesure('QUEUE_TAB_GAUCHE',((0,0,-1),),R);mesure('QUEUE_DIRECTION_GOUVERNE',((1,0,0),),R);mesure('ROUE_JANTE_EXT',((1,0,0),),(.05,.1,.2))
