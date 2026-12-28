import bpy, sys, numpy as np
A=sys.argv[sys.argv.index("--")+1:]; R=[]
for f in A[:2]:
    with bpy.data.libraries.load(f) as (s,d): d.objects=[n for n in s.objects]
    D={}
    for o in d.objects:
        if o is None or o.type!="MESH": continue
        v=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get("co",v); v=v.reshape(-1,3); M=np.array(o.matrix_world); D[o.name.split(".")[0]]=v@M[:3,:3].T+M[:3,3]
    R.append(D)
for n in sorted(set(R[0])|set(R[1])):
    a,b=R[0].get(n),R[1].get(n)
    if a is None or b is None or len(a)!=len(b): print("DIFF",n,None if a is None else len(a),None if b is None else len(b)); continue
    d=np.linalg.norm(a-b,axis=1)*1000; g=d>.01
    if g.any(): print("BOUGE",n,int(g.sum()),"max mm %.2f"%d.max(),"boite",a[g].min(0).round(3).tolist(),a[g].max(0).round(3).tolist())
print("fin",len(R[0]))
