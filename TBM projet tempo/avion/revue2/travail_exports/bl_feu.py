import bpy,sys,numpy as np,math
A=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=A[0])
print('OBJETS',[o.name for o in bpy.data.objects if 'FEUILLURE' in o.name or 'ISSUE_CADRE' in o.name],flush=True)
o=next(x for x in bpy.data.objects if x.name=='PEAU_FEUILLURE')
me=o.data;print('sommets',len(me.vertices),'faces',len(me.polygons),'dim',[round(v,4) for v in o.dimensions],'niv',o.get('niv'),'matrice',[list(map(lambda q:round(q,3),r)) for r in o.matrix_world],flush=True)
IN=.0254;out={}
a=sum(p.area for p in me.polygons)/IN**2;me.calc_loop_triangles();n=len(me.loop_triangles);am=math.sqrt(2.31*a/n);print('arete moyenne po',am,'triangles',n)
for q,(mini,ar) in enumerate(((1,1),(.20,3.0),(.040,7.0))):
    x=o.copy();x.data=me.copy();bpy.context.scene.collection.objects.link(x);x.modifiers.clear()
    if q:
        r=min(1,max(mini,(am/ar)**2));d=x.modifiers.new('d','DECIMATE');d.decimate_type='COLLAPSE';d.ratio=r;d.use_collapse_triangulate=True
    else: r=1
    dg=bpy.context.evaluated_depsgraph_get();dg.update();m=x.evaluated_get(dg).to_mesh();m.calc_loop_triangles();v=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',v);t=np.empty(len(m.loop_triangles)*3,np.int32);m.loop_triangles.foreach_get('vertices',t)
    M=np.array(o.matrix_world);P=v.reshape(-1,3).astype(float)@M[:3,:3].T+M[:3,3];out['P%d'%q]=np.stack([P[:,0],P[:,2],-P[:,1]],1);out['I%d'%q]=t.reshape(-1,3);print('niveau',q,'ratio %.3f'%r,len(t)//3,'triangles',flush=True)
np.savez(A[1],**out)
