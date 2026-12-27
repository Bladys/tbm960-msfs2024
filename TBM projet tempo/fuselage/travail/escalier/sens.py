# sens des faces : volume signe de chaque coque fermee de chaque objet, et comparaison des normales de sommet avec les faces
import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import file_attente, bpy, numpy as np
def composantes(q,n):
    r=np.arange(n)
    while True:
        m=r[q].min(1); v=r.copy(); [np.minimum.at(v,q[:,i],m) for i in range(3)]; np.minimum.at(v,r,v[np.arange(n)]); v=v[v]
        if (v==r).all(): break
        r=v
    u,l=np.unique(r,return_inverse=True); return len(u),l
T="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/escalier/"; bpy.ops.wm.open_mainfile(filepath=T+sys.argv[-1]); neg=0; ouv=0
for o in sorted(bpy.data.objects,key=lambda o:o.name):
    if o.type!="MESH" or o.get("module")!="escalier": continue
    me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); c=c.reshape(-1,3)/.0254; me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); t=t.reshape(-1,3)
    if np.linalg.det(np.array(o.matrix_world)[:3,:3])<0: print("SENS matrice a l'envers",o.name)
    k,inv=np.unique(np.round(c,4),axis=0,return_inverse=True); inv=inv.ravel(); q=inv[t]; n,l=composantes(q,len(k)); lt=l[q[:,0]]
    P=k[q]; vol=np.einsum("ij,ij->i",P[:,0]-c.mean(0),np.cross(P[:,1]-c.mean(0),P[:,2]-c.mean(0)))/6
    for i in range(n):
        m=lt==i
        if not m.any(): continue
        e=np.sort(np.vstack([q[m][:,[0,1]],q[m][:,[1,2]],q[m][:,[2,0]]]),axis=1); e=e[e[:,0]!=e[:,1]]; _,nb=np.unique(e,axis=0,return_counts=True); v=vol[m].sum(); d=np.vstack([q[m][:,[0,1]],q[m][:,[1,2]],q[m][:,[2,0]]]); d=d[d[:,0]!=d[:,1]]; _,nd=np.unique(d,axis=0,return_counts=True)
        if v<-1e-6 and (nb==1).sum()==0: neg+=1; print("SENS NEGATIF %-24s coque %d, %d tri, volume %.5f, centre %s"%(o.name,i,m.sum(),v,np.round(k[np.unique(q[m])].mean(0)[[0,2,1]]*[1,1,-1],2)))
        if (nd>1).sum(): print("SENS arete parcourue deux fois dans le meme sens : %s coque %d : %d aretes (%d tri)"%(o.name,i,(nd>1).sum(),m.sum()))
        if (nb==1).sum(): ouv+=1; print("SENS ouverte %-24s coque %d, %d tri, %d aretes libres, volume %.4f, centre %s"%(o.name,i,m.sum(),(nb==1).sum(),v,np.round(k[np.unique(q[m])].mean(0)[[0,2,1]]*[1,1,-1],2)))
print("SENS fin : %d coques negatives, %d ouvertes"%(neg,ouv))
