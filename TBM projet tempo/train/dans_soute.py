import bpy, sys, numpy as np
bpy.ops.wm.open_mainfile(filepath="H:/TBM 980/TBM 960/TBM960_MOTEUR.blend"); IN=.0254
def co(o):
    a=np.zeros(len(o.data.vertices)*3); o.data.vertices.foreach_get("co",a); a=a.reshape(-1,3); M=np.array(o.matrix_world); a=a@M[:3,:3].T+M[:3,3]; return np.stack([a[:,0],a[:,2],-a[:,1]],1)/IN
print("pieces ayant des sommets dans la soute : |x|<7.2, -24<y<-8, -88<a<-45")
for o in sorted((o for o in bpy.data.objects if o.type=="MESH"),key=lambda o:o.name):
    c=co(o); m=(abs(c[:,0])<7.2)&(c[:,1]>-24.0)&(c[:,1]<-8)&(c[:,2]<-45)&(c[:,2]>-88)
    if m.any(): d=c[m]; print("%-24s %-10s %6d sommets  x %6.1f..%5.1f  y %6.1f..%5.1f  a %6.1f..%6.1f"%(o.name,o["groupe"],m.sum(),*np.ravel(np.stack([d.min(0),d.max(0)],1))))
