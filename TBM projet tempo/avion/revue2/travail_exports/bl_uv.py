import bpy,sys,numpy as np,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=A[0]);IN=.0254
def mesh(o,ratio=1):
    x=o.copy();x.data=o.data.copy();x.parent=None;x.matrix_world=o.matrix_world.copy();bpy.context.scene.collection.objects.link(x);x.modifiers.clear()
    if ratio<1: d=x.modifiers.new('d','DECIMATE');d.decimate_type='COLLAPSE';d.ratio=ratio;d.use_collapse_triangulate=True
    g=bpy.context.evaluated_depsgraph_get();g.update();m=x.evaluated_get(g).to_mesh();m.calc_loop_triangles();M=o.matrix_world
    v=np.array([tuple(M@q.co) for q in m.vertices]);t=np.array([tuple(q.vertices) for q in m.loop_triangles]);l=np.array([tuple(q.loops) for q in m.loop_triangles]);u=np.empty(len(m.loops)*2,np.float32);m.uv_layers['UVMap'].data.foreach_get('uv',u);bpy.data.objects.remove(x);return v,t,u.reshape(-1,2)[l].astype(float)
def comp(o):
    me=o.data;n=len(me.vertices);p=list(range(n))
    def f(a):
        while p[a]!=a: p[a]=p[p[a]];a=p[a]
        return a
    for e in me.edges: a,b=f(e.vertices[0]),f(e.vertices[1]);p[a]=b
    S={};X={}
    for q in me.polygons: k=f(q.vertices[0]);S[k]=S.get(k,0)+q.area/IN**2;X.setdefault(k,[]).extend(q.vertices)
    r=[]
    for k,s in S.items(): c=np.array([tuple(me.vertices[i].co) for i in set(X[k])])/IN;r.append((round(s),round(float(np.linalg.norm(c.max(0)-c.min(0))),1)))
    return sorted(r,reverse=True)[:5],len(S)
for n in ('QUEUE_DIRECTION_GOUVERNE','QUEUE_PROFONDEUR_GAUCHE','QUEUE_TAB_GAUCHE','PC_TOLE','PP_PEAU','SOUTE_PORTE_PEAU','ROUE_JANTE_EXT','ROUE_JANTE_INT'):
    o=bpy.data.objects.get(n);print('COMPOSANTES',n,comp(o),'(surface po2, diagonale po)',flush=True)
rs=np.random.RandomState(2)
def test(n,R):
    o=bpy.data.objects[n];v0,t0,u0=mesh(o);b=BVHTree.FromPolygons(v0.tolist(),t0.tolist())
    for r in R:
        v,t,u=mesh(o,r);a=np.linalg.norm(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),axis=1)/2;k=6000;i=rs.choice(len(t),k,p=a/a.sum());q=rs.rand(k,2);s=np.sqrt(q[:,0]);w=np.stack([1-s,s*(1-q[:,1]),s*q[:,1]],1);P=np.einsum('kj,kjd->kd',w,v[t[i]]);U=np.einsum('kj,kjd->kd',w,u[i]);N=np.cross(v[t[i,1]]-v[t[i,0]],v[t[i,2]]-v[t[i,0]]);e=[]
        for j in range(k):
            x,nn,f,d=b.find_nearest(Vector(P[j]));T=v0[t0[f]];m=np.linalg.lstsq(np.vstack([T.T,np.ones(3)]),np.r_[np.array(x),1],rcond=None)[0]
            if nn.dot(Vector(N[j]))<0: continue
            e.append(np.linalg.norm(m@u0[f]-U[j]))
        e=np.array(e);print('UV',n,'ratio',r,len(t),'tri ; surface totale %.2f m2, erreur UV >.004 : %.0f cm2, >.02 : %.0f cm2'%(a.sum(),(e>.004).mean()*a.sum()*1e4,(e>.02).mean()*a.sum()*1e4),flush=True)
test('QUEUE_DIRECTION_GOUVERNE',(.30,.5,.8));test('PEAU_AV_G',(.04,.1,.2));test('PEAU_MI_G',(.057,.12,.2))
