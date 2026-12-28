import bpy, sys, numpy as np
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); P,N,T,Ob,no=[],[],[],[],[]; mats={}
for o in bpy.data.objects:
    if o.type!="MESH": continue
    m=o.data; m.calc_loop_triangles(); k=len(m.loop_triangles)
    if not k: continue
    M=np.array(o.matrix_world); v=np.empty(len(m.vertices)*3); m.vertices.foreach_get("co",v); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]; t=np.empty(k*3,int); m.loop_triangles.foreach_get("vertices",t); l=np.empty(k*3,int); m.loop_triangles.foreach_get("loops",l); n=np.empty(len(m.loops)*3); m.corner_normals.foreach_get("vector",n); mi=np.empty(k,int); m.loop_triangles.foreach_get("material_index",mi); n=n.reshape(-1,3)@np.linalg.inv(M[:3,:3])
    H=lambda q: np.stack([q[:,0],q[:,2],-q[:,1]],1); P.append(H(v[t]).reshape(-1,3,3)/.0254); N.append(H(n[l]).reshape(-1,3,3)); ms=[s.material.name if s.material else "?" for s in o.material_slots] or ["?"]
    for x in ms: mats.setdefault(x,len(mats))
    T.append(np.array([mats[x] for x in ms])[np.clip(mi,0,len(ms)-1)]); Ob.append(np.full(k,len(no))); no.append(o.name)
col=[]
for x in mats:
    c=(.6,.6,.6)
    m=bpy.data.materials.get(x)
    if m: c=tuple(m.diffuse_color)[:3]
    col.append(c)
np.savez(A[1],P=np.concatenate(P).astype(np.float32),N=np.concatenate(N).astype(np.float32),T=np.concatenate(T),O=np.concatenate(Ob),noms=np.array(no),mats=np.array(list(mats)),col=np.array(col)); print("SORTI",len(no),sum(map(len,P))); print("MATS",[(x,tuple(round(y,2) for y in c)) for x,c in zip(mats,col)]); print("NOMS",no)
