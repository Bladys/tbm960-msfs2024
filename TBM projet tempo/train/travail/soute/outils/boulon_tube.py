import bpy, sys, numpy as np
a=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); IN=.0254
def geo(n):
    o=bpy.data.objects[n]; me=o.data; B=np.array(o.matrix_world); c=np.array([v.co for v in me.vertices])@B[:3,:3].T+B[:3,3]; return np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN
c=geo("DIR_TUBE_RESSORT"); m=(c[:,2]<-84)&(c[:,2]>-92); q=c[m]; r=q[q[:,0]>-3.66]; print("boulon sur le tube : x %.2f..%.2f y %.2f..%.2f a %.2f..%.2f"%(r[:,0].min(),r[:,0].max(),r[:,1].min(),r[:,1].max(),r[:,2].min(),r[:,2].max()),len(r))
for n in ("VERIN_CORPS_FUT","ATTACHE_FERRURES","TRAPPE_POUTRE_D","DIR_RELAIS"):
    if n in bpy.data.objects: c=geo(n); print(n,"x %.2f..%.2f y %.2f..%.2f a %.2f..%.2f"%(c[:,0].min(),c[:,0].max(),c[:,1].min(),c[:,1].max(),c[:,2].min(),c[:,2].max()))
