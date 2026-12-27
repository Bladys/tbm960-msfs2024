import sys, bpy, numpy as np
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254
for nom in ("SAUMON_WINGLET","SAUMON_BORD_FUITE"):
    o=bpy.data.objects[nom]; me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN
    yy=np.linspace(2,12,41); L=[]
    m=(c[:,2]<-177.3-(c[:,1]-2)*.33)&(c[:,1]>1.5)&(c[:,1]<14); d=c[m]; d=d[np.argsort(d[:,1])]
    print("RES",nom,len(d)); 
    for p in d[:70]: print("RES  ",p.round(3).tolist())
