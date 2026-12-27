# ce qui se trouve au-dessus et au-dessous de la douille de direction (repere T, autour de l'axe de l'arbre) : hauteur la plus proche par tranche de rayon, tous etats
import sys
sys.dont_write_bytecode=True; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/src")
import bpy, numpy as np
import cotes_train as K
IN=.0254; A=sys.argv[sys.argv.index("--")+1:]; Ti=np.linalg.inv(K.T2H); XD,ZD=K.DIR_ARBRE["x"],K.DIR_ARBRE["z"]; yb,yh=K.DIR_DOUILLE["y"]
ETATS=[(s,None,0) for s in np.linspace(0,1,11)]+[(1,p,b) for p in (0.,1.) for b in (-28,-21,-14,-7,0,7,14,21,28)]
bpy.ops.wm.open_mainfile(filepath=A[0])
for c in (1,-1):
    print("cote","gauche" if c>0 else "droit")
    for o in bpy.data.objects:
        if o.type!="MESH" or o.name.startswith(("ATTACHE","VERIN_")) or not o.get("module"): continue
        me=o.data; v=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",v); B=np.array(o.matrix_world); v=v.reshape(-1,3)@B[:3,:3].T+B[:3,3]; v=np.stack([v[:,0],v[:,2],-v[:,1]],1)/IN; me.calc_loop_triangles(); t=np.array([list(q.vertices) for q in me.loop_triangles]); G={}; vus=set()
        for e in ETATS:
            M=K.etat(float(e[0]),e[1],e[2],0)[o["os"]]; cle=np.round(M,4).tobytes()
            if cle in vus: continue
            vus.add(cle); w=v@M[:3,:3].T+M[:3,3]; w=(w@Ti[:3,:3].T+Ti[:3,3])*np.array([c,1,1]); P=w[t]; m=(P[:,:,0].max(1)>XD-1)&(P[:,:,0].min(1)<XD+1)&(P[:,:,2].max(1)>ZD-1)&(P[:,:,2].min(1)<ZD+1)&(P[:,:,1].max(1)>yb-.6)&(P[:,:,1].min(1)<yh+.6); P=P[m]
            if not len(P): continue
            n=12; g=np.array([(x/n,y/n) for x in range(n+1) for y in range(n+1-x)]); X=(P[:,None,0]+g[None,:,:1]*(P[:,None,1]-P[:,None,0])+g[None,:,1:]*(P[:,None,2]-P[:,None,0])).reshape(-1,3); r=np.hypot(X[:,0]-XD,X[:,2]-ZD)
            for r0,r1 in ((0,.36),(.36,.6),(.6,.7),(.7,.8),(.8,1.0)):
                z=(r>=r0)&(r<r1); h=X[z&(X[:,1]>yh-1),1]; b=X[z&(X[:,1]<yb+1),1]; k=G.setdefault((r0,r1),[9e9,-9e9])
                if len(h): k[0]=min(k[0],h.min())
                if len(b): k[1]=max(k[1],b.max())
        if G: print("  %-24s"%o.name," | ".join("r %.2f-%.2f haut %+.3f bas %+.3f"%(k[0],k[1],G[k][0]-yh if G[k][0]<1e9 else 9,yb-G[k][1] if G[k][1]>-1e9 else 9) for k in sorted(G)))
