import bpy, numpy as np, sys
bpy.ops.wm.open_mainfile(filepath=r"H:/TBM 980/TBM 960/TBM960_MOTEUR.blend"); IN=.0254
# tout ce qui passe dans le volume du train, de la direction et des attaches : |x|<12.5, y de -26 a -8, a de -38 a -78
L=[]
for o in bpy.data.objects:
    if o.type!="MESH": continue
    c=np.zeros(len(o.data.vertices)*3); o.data.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN
    m=(abs(c[:,0])<12.5)&(c[:,1]<-8)&(c[:,1]>-27)&(c[:,2]<-38)&(c[:,2]>-78)
    if m.sum()>3: q=c[m]; L.append((o.name,int(m.sum()),q.min(0).round(1).tolist(),q.max(0).round(1).tolist()))
for r in sorted(L): print("%-28s %6d  min %s  max %s"%r)
