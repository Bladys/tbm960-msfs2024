import bpy,sys,numpy as np
with bpy.data.libraries.load("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/sortie/coque_bas.blend",link=False) as (s,d): d.objects=[n for n in s.objects if n.startswith("POR_013")]
for o in d.objects: bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update(); r=np.random.default_rng(0); L=[]
for o in d.objects:
    M=np.array(o.matrix_world); V=np.array([v.co for v in o.data.vertices])@M[:3,:3].T+M[:3,3]; o.data.calc_loop_triangles(); t=np.array([tuple(x.vertices) for x in o.data.loop_triangles]); V=np.stack([V[:,0],V[:,2],-V[:,1]],1)/.0254; A=V[t]; w=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1); i=r.choice(len(A),150000,p=w/w.sum()); b=r.dirichlet([1,1,1],150000); L.append(np.concatenate([V,np.einsum("nj,njc->nc",b,A[i])])); print("OK",[m.name for m in o.data.materials],dict((k,str(v)[:80]) for k,v in o.items()),o.name,o.parent,V.min(0).round(1),V.max(0).round(1))
np.save(sys.argv[-1],np.concatenate(L))
