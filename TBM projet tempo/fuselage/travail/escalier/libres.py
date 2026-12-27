import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import file_attente, bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/escalier/tout.blend")
o=bpy.data.objects["PC_BANDE_RIVETS"]; me=o.data; B=np.array(o.matrix_world); c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/.0254
u=np.zeros(len(me.vertices),bool); [u.__setitem__(list(p.vertices),True) for p in me.polygons]
print("LIBRES",len(u),"sommets,",(~u).sum(),"sans face ; etendue des sommets sans face",np.round(c[~u].min(0),1) if (~u).any() else "",np.round(c[~u].max(0),1) if (~u).any() else "", "etendue utile",np.round(c[u].min(0),2),np.round(c[u].max(0),2))
n=0
for q in bpy.data.objects:
    if q.type!="MESH": continue
    w=np.zeros(len(q.data.vertices),bool)
    for p in q.data.polygons: w[list(p.vertices)]=True
    if (~w).any(): print("LIBRES autre",q.name,q.get("module"),(~w).sum()); n+=1
