import bpy, bmesh, sys, numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1])
h=lambda v:(v.co.x/.0254,v.co.z/.0254,-v.co.y/.0254)
for o in bpy.data.objects:
    if o.type!="MESH" or not o.name.startswith("PEAU"): continue
    b=bmesh.new(); b.from_mesh(o.data)
    for f in b.faces:
        if len(f.verts)!=3: continue
        P=np.array([h(v) for v in f.verts])
        if np.abs(P[:,0]).max()<.01:
            P=P[np.argsort(-P[:,2])]; t=(P[1,2]-P[0,2])/(P[2,2]-P[0,2]); print("PEAU",o.name,"triangle dans le plan d'axe, a %.2f / %.2f / %.2f, y %.3f / %.3f / %.3f : sommet du milieu a %+.3f po de la corde"%(*P[:,2],*P[:,1],P[1,1]-(P[0,1]+t*(P[2,1]-P[0,1]))))
