import bpy,bmesh,sys,numpy as np
A=sys.argv[sys.argv.index('--')+1:];bpy.ops.wm.open_mainfile(filepath=A[0]);R={}
o=bpy.data.objects['QUEUE_DIRECTION_GOUVERNE']
def coutures(me):
    b=bmesh.new();b.from_mesh(me);u=b.loops.layers.uv['UVMap'];E=[]
    for e in b.edges:
        if len(e.link_loops)!=2: continue
        l1,l2=e.link_loops
        if (l1[u].uv-l2.link_loop_next[u].uv).length>1e-4 or (l1.link_loop_next[u].uv-l2[u].uv).length>1e-4: E.append(e)
    n=len(E);bmesh.ops.split_edges(b,edges=E);b.to_mesh(me);b.free();return n
for nom,r,c in (('orig',1,0),('r30',.30,0),('r60',.6,0),('r80',.8,0),('r16',.16,0),('c30',.30,1),('c06',.06,1)):
    x=o.copy();x.data=o.data.copy();x.parent=None;x.matrix_world=o.matrix_world.copy();bpy.context.scene.collection.objects.link(x);x.modifiers.clear()
    if c: print('COUTURES',coutures(x.data))
    if r<1: d=x.modifiers.new('d','DECIMATE');d.decimate_type='COLLAPSE';d.ratio=r;d.use_collapse_triangulate=True
    g=bpy.context.evaluated_depsgraph_get();g.update();m=x.evaluated_get(g).to_mesh();m.calc_loop_triangles();M=o.matrix_world;MN=M.to_3x3().inverted().transposed()
    v=np.array([tuple(M@q.co) for q in m.vertices]);l=np.array([tuple(q.loops) for q in m.loop_triangles]);vi=np.array([q.vertex_index for q in m.loops]);u=np.empty(len(m.loops)*2,np.float32);m.uv_layers['UVMap'].data.foreach_get('uv',u);N=np.array([tuple((MN@q.vector).normalized()) for q in m.corner_normals]);P=v[vi];R[nom+'_P']=np.stack([P[:,0],P[:,2],-P[:,1]],1).astype(np.float32);R[nom+'_N']=np.stack([N[:,0],N[:,2],-N[:,1]],1).astype(np.float32);u=u.reshape(-1,2).copy();u[:,1]=1-u[:,1];R[nom+'_U']=u;R[nom+'_I']=l;print('ESSAI',nom,len(l),'triangles',flush=True);bpy.data.objects.remove(x)
np.savez_compressed(A[1],**R)
