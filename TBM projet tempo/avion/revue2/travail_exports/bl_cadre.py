import bpy,sys,numpy as np,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=A[0]);IN=.0254
dg=bpy.context.evaluated_depsgraph_get()
def mesh(o,ratio=1):
    x=o.copy();x.data=o.data.copy();x.parent=None;x.matrix_world=o.matrix_world.copy();bpy.context.scene.collection.objects.link(x);x.modifiers.clear()
    if ratio<1: d=x.modifiers.new('d','DECIMATE');d.decimate_type='COLLAPSE';d.ratio=ratio;d.use_collapse_triangulate=True
    g=bpy.context.evaluated_depsgraph_get();g.update();m=x.evaluated_get(g).to_mesh();m.calc_loop_triangles();P=[o.matrix_world@v.co for v in m.vertices];T=[tuple(t.vertices) for t in m.loop_triangles];bpy.data.objects.remove(x);return P,T
peau=[];tri=[]
for n in ('ISSUE_PEAU','PEAU_AV_D','PEAU_MI_D'):
    o=bpy.data.objects.get(n)
    if o: P,T=mesh(o);b=len(peau);peau+=P;tri+=[tuple(i+b for i in t) for t in T]
def test(nom,ratios):
    o=bpy.data.objects[nom];n0=None
    for r in ratios:
        P,T=mesh(o,r);t=BVHTree.FromPolygons([tuple(p) for p in peau],tri)
        # points des triangles : combien depassent la peau vers l'exterieur (cote -x a droite)
        dep=0;mx=0;aire=0;tot=0
        for a,b,c in T:
            pa,pb,pc=P[a],P[b],P[c];ar=(pb-pa).cross(pc-pa).length/2;k=max(4,int(ar*1e4/2));tot+=ar
            for i in range(k):
                u=(i+.5)/k;v=(i*0.754877666)%1;s=math.sqrt(u);p=pa*(1-s)+pb*(s*(1-v))+pc*(s*v)
                h=t.ray_cast(p,Vector((1,0,0)),.12)           # vers l'interieur (droite : x<0, interieur = +x)
                if h[0] is not None and h[3]>.0005: dep+=1;aire+=ar/k;mx=max(mx,h[3])
        print('%s ratio %.3f : %d triangles, surface devant la peau %.1f cm2, depassement max %.1f mm'%(nom,r,len(T),aire*1e4,mx*1000),flush=True)
for n in ('ISSUE_CADRE','ISSUE_STRUCTURE','ISSUE_JOINT','ISSUE_FERRURES'):
    if n in bpy.data.objects: test(n,(1,.2,.4,.04,.1))
