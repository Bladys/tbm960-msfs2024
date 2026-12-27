import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import file_attente, bpy, bmesh, numpy as np, mouv_fus_escalier as K
bpy.ops.wm.open_mainfile(filepath="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/escalier/escalier.blend")
for nom in sys.argv[sys.argv.index("--")+1:]:
    o=bpy.data.objects[nom]; b=bmesh.new(); b.from_mesh(o.data); vus=set()
    I=np.linalg.inv(K.FERME[o["os"]]@K.E0) if o["os"] in K.FERME else np.linalg.inv(K.E0)
    for f0 in b.faces:
        if f0 in vus: continue
        pile=[f0]; vus.add(f0); c=[]
        while pile:
            f=pile.pop(); c.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g not in vus: vus.add(g); pile.append(g)
        vol=0; P=[]
        for f in c:
            v=[np.array(q.co)/.0254 for q in f.verts]; v=[np.array((q[0],q[2],-q[1])) for q in v]; P+=v
            for i in range(1,len(v)-1): vol+=np.dot(v[0],np.cross(v[i],v[i+1]))/6
        P=np.array(P); P=np.c_[P,np.ones(len(P))]@I.T; print(nom,len(c),"faces volume %.5f"%vol,"local",np.round(P[:,:3].min(0),2),np.round(P[:,:3].max(0),2))
