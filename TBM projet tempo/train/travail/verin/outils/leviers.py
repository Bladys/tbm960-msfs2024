# leviers du bas des arbres de direction contre l'anneau : rayon mini par tranche de x, tous etats ; et ou (angle autour de l'axe du pivot)
import sys
sys.dont_write_bytecode=True; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/src")
import bpy, numpy as np
import cotes_train as K
IN=.0254; A=sys.argv[sys.argv.index("--")+1:]; Ti=np.linalg.inv(K.T2H); Y0,Z0=K.PIVOT_T[1],K.PIVOT_T[2]
ETATS=[(s,None,0) for s in np.r_[np.linspace(0,.3,31),np.linspace(.35,1,14)]]+[(1,p,b) for p in (0.,.5,1.) for b in (-28,-21,-14,-7,0,7,14,21,28)]
bpy.ops.wm.open_mainfile(filepath=A[0])
for nom,c in (("DIR_LEVIER_BAS_G",1),("DIR_LEVIER_V",-1),("DIR_VISSERIE_G",1),("DIR_VISSERIE_D",-1),("DIR_LEVIER_GALET_G",1),("DIR_LEVIER_GALET_D",-1)):
    o=bpy.data.objects[nom]; me=o.data; v=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",v); B=np.array(o.matrix_world); v=v.reshape(-1,3)@B[:3,:3].T+B[:3,3]; v=np.stack([v[:,0],v[:,2],-v[:,1]],1)/IN; me.calc_loop_triangles(); t=np.array([list(q.vertices) for q in me.loop_triangles]); G={}
    for e in ETATS:
        M=K.etat(float(e[0]),e[1],e[2],0)[o["os"]]; w=v@M[:3,:3].T+M[:3,3]; w=(w@Ti[:3,:3].T+Ti[:3,3])*np.array([c,1,1]); P=w[t]; m=(P[:,:,0].max(1)>6.4)&(P[:,:,0].min(1)<8.4)&(P[:,:,1].max(1)>25.4)&(P[:,:,1].min(1)<29.2)&(P[:,:,2].max(1)>0)&(P[:,:,2].min(1)<3.6); P=P[m]
        if not len(P): continue
        n=14; g=np.array([(x/n,y/n) for x in range(n+1) for y in range(n+1-x)]); X=(P[:,None,0]+g[None,:,:1]*(P[:,None,1]-P[:,None,0])+g[None,:,1:]*(P[:,None,2]-P[:,None,0])).reshape(-1,3); r=np.hypot(X[:,1]-Y0,X[:,2]-Z0); q=(X[:,0]>6.4)&(X[:,0]<8.4)&(r<1.9)
        for (x,y,z),rr in zip(X[q],r[q]):
            k=int(x/.1); h=G.get(k)
            if h is None or rr<h[0]: G[k]=(rr,y,z,e)
    print(nom); 
    for k in sorted(G): print("   x %.1f  r %.2f en Y %.2f Z %.2f  etat %s"%(k*.1,G[k][0],G[k][1],G[k][2],G[k][3]))
