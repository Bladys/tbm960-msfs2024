# ce qui se trouve du cote exterieur de l'anneau de la rotule (repere T, autour de l'axe du pivot), dans tous les etats ; blend(s) en arguments
import sys
sys.dont_write_bytecode=True; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/src")
import bpy, numpy as np
import cotes_train as K
IN=.0254; A=sys.argv[sys.argv.index("--")+1:]; Ti=np.linalg.inv(K.T2H); Y0,Z0=K.PIVOT_T[1],K.PIVOT_T[2]
ETATS=[(s,None,0) for s in (0,.03,.06,.12,.2,.35,.5,.7,.85,1)]+[(1,0.,b) for b in (-28,-14,0,14,28)]+[(1,1.,b) for b in (-28,0,28)]
for f in A:
    bpy.ops.wm.open_mainfile(filepath=f); print(f.split("/")[-1])
    for c in (1,-1):
        T={}
        for o in bpy.data.objects:
            if o.type!="MESH" or o.name.startswith(("ATTACHE","VERIN_")): continue
            me=o.data; v=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",v); B=np.array(o.matrix_world); v=v.reshape(-1,3)@B[:3,:3].T+B[:3,3]; v=np.stack([v[:,0],v[:,2],-v[:,1]],1)/IN
            me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get("vertices",t); t=t.reshape(-1,3); vus=set()
            for e in ETATS:
                k=o.get("os","FIXE"); k=k if k in K.GROUPES else "FIXE"; M=K.etat(e[0],e[1],e[2],0)[k] if o.get("module") else np.eye(4)
                cle=np.round(M,4).tobytes()
                if cle in vus: continue
                vus.add(cle); w=v@M[:3,:3].T+M[:3,3]; w=w@Ti[:3,:3].T+Ti[:3,3]; w=w*np.array([c,1,1]); P=w[t]; m=(P[:,:,0].max(1)>7.02)&(P[:,:,0].min(1)<8.6)&(P[:,:,1].min(1)<Y0+1.7)&(P[:,:,1].max(1)>Y0-1.7)&(P[:,:,2].min(1)<Z0+1.7)&(P[:,:,2].max(1)>Z0-1.7); P=P[m]
                if not len(P): continue
                L=np.linalg.norm(P-np.roll(P,1,1),axis=2).max(1)
                for n in np.unique(np.clip(np.ceil(L/.07),1,60)).astype(int):
                    Q=P[np.clip(np.ceil(L/.07),1,60)==n]; g=np.array([(x/n,y/n) for x in range(n+1) for y in range(n+1-x)]); X=(Q[:,None,0]+g[None,:,:1]*(Q[:,None,1]-Q[:,None,0])+g[None,:,1:]*(Q[:,None,2]-Q[:,None,0])).reshape(-1,3); r=np.hypot(X[:,1]-Y0,X[:,2]-Z0); q=(r<1.62)&(X[:,0]>7.02)&(X[:,0]<8.6); X,r=X[q],r[q]
                    for a,b,x in ((.0,.9,"moins de 0.9"),(.9,1.3,"0.9 a 1.3"),(1.3,1.62,"1.3 a 1.62")):
                        z=(r>=a)&(r<b)
                        if z.any(): h=T.setdefault((o.name,x),[9,0]); h[0]=min(h[0],X[z,0].min()); h[1]=max(h[1],X[z,0].max())
        print(" cote","gauche" if c>0 else "droit")
        for k in sorted(T): print("   %-28s rayon %-13s x %.2f a %.2f"%(k[0],k[1],*T[k]))
