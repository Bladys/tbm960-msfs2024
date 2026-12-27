import bpy,sys,numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2]); o=bpy.data.objects["PP_FERRURES_CADRE"]; M=np.array(o.matrix_world); V=np.array([v.co for v in o.data.vertices]); V=V@M[:3,:3].T+M[:3,3]; V=np.stack([V[:,0],V[:,2],-V[:,1]],1)/.0254; o.data.calc_loop_triangles(); T=V[[tuple(t.vertices) for t in o.data.loop_triangles]]
T=T[(np.abs(T.mean(1)-[22.3,-4,-138.8])<2.2).all(1)]; r=np.random.default_rng(0).dirichlet([1,1,1],60); np.save(sys.argv[-1],np.einsum("kj,tjc->tkc",r,T).reshape(-1,3)); print("OK",len(T))
