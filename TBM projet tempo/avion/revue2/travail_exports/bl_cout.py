import bpy,bmesh,sys,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index('--')+1:];bpy.ops.wm.open_mainfile(filepath=A[0]);rs=np.random.RandomState(2)
def coutures(me):
    b=bmesh.new();b.from_mesh(me);u=b.loops.layers.uv['UVMap'];E=[]
    for e in b.edges:
        if len(e.link_loops)!=2: continue
        l1,l2=e.link_loops
        if (l1[u].uv-l2.link_loop_next[u].uv).length>1e-4 or (l1.link_loop_next[u].uv-l2[u].uv).length>1e-4: E.append(e)
    n=len(E);bmesh.ops.split_edges(b,edges=E);b.to_mesh(me);b.free();return n
def mesh(o,ratio=1,c=0):
    x=o.copy();x.data=o.data.copy();x.parent=None;x.matrix_world=o.matrix_world.copy();bpy.context.scene.collection.objects.link(x);x.modifiers.clear();n=coutures(x.data) if c else 0
    if ratio<1: d=x.modifiers.new('d','DECIMATE');d.decimate_type='COLLAPSE';d.ratio=ratio;d.use_collapse_triangulate=True
    g=bpy.context.evaluated_depsgraph_get();g.update();m=x.evaluated_get(g).to_mesh();m.calc_loop_triangles();M=o.matrix_world
    v=np.array([tuple(M@q.co) for q in m.vertices]);t=np.array([tuple(q.vertices) for q in m.loop_triangles]);l=np.array([tuple(q.loops) for q in m.loop_triangles]);u=np.empty(len(m.loops)*2,np.float32);m.uv_layers['UVMap'].data.foreach_get('uv',u);bpy.data.objects.remove(x);return v,t,u.reshape(-1,2)[l].astype(float),n
for n,R in (('QUEUE_DIRECTION_GOUVERNE',(.30,.055)),('QUEUE_PROFONDEUR_GAUCHE',(.30,.06)),('PEAU_AV_G',(.20,.041)),('PEAU_MI_G',(.20,.057)),('ISSUE_PEAU',(.20,.05)),('QUEUE_BOUDIN_DERIVE',(.20,.040))):
    o=bpy.data.objects.get(n)
    if o is None: print('ABSENT',n);continue
    v0,t0,u0,_=mesh(o);b=BVHTree.FromPolygons(v0.tolist(),t0.tolist())
    for r in R:
        for c in (0,1):
            v,t,u,nc=mesh(o,r,c);b1=BVHTree.FromPolygons(v.tolist(),t.tolist());a=np.linalg.norm(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),axis=1)/2;k=3500;i=rs.choice(len(t),k,p=a/a.sum());q=rs.rand(k,2);s=np.sqrt(q[:,0]);w=np.stack([1-s,s*(1-q[:,1]),s*q[:,1]],1);P=np.einsum('kj,kjd->kd',w,v[t[i]]);U=np.einsum('kj,kjd->kd',w,u[i]);N=np.cross(v[t[i,1]]-v[t[i,0]],v[t[i,2]]-v[t[i,0]]);e=[];h=[]
            for j in range(k):
                x,nn,f,d=b.find_nearest(Vector(P[j]));h.append(d)
                if nn.dot(Vector(N[j]))<0: continue
                T=v0[t0[f]];m=np.linalg.lstsq(np.vstack([T.T,np.ones(3)]),np.r_[np.array(x),1],rcond=None)[0];e.append(np.linalg.norm(m@u0[f]-U[j]))
            e=np.array(e);a0=np.linalg.norm(np.cross(v0[t0[:,1]]-v0[t0[:,0]],v0[t0[:,2]]-v0[t0[:,0]]),axis=1)/2;i=rs.choice(len(t0),3500,p=a0/a0.sum());q=rs.rand(3500,2);s=np.sqrt(q[:,0]);w=np.stack([1-s,s*(1-q[:,1]),s*q[:,1]],1);Q=np.einsum('kj,kjd->kd',w,v0[t0[i]]);g=np.array([b1.find_nearest(Vector(p))[3] for p in Q])
            print('COUT',n,'part %.3f'%r,'coutures separees (%d aretes)'%nc if c else 'actuel',len(t),'tri ; texture deplacee >.02 : %.0f cm2 ; ecart de forme p95 %.1f mm max %.1f mm ; peau d origine a plus de 6 mm (trou) : %.0f cm2'%((e>.02).mean()*a.sum()*1e4,np.percentile(h,95)*1000,max(h)*1000,(g>.006).mean()*a0.sum()*1e4),flush=True)
