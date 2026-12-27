# rayon occupe autour de l'axe de l'arbre des trappes, par tranche de |x|, pour les pieces du module trappes (tous les angles)
import sys
sys.dont_write_bytecode=True; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/src")
import bpy, numpy as np
import cotes_train as K
IN=.0254; A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); Y,Z=K.ARBRE[1],K.ARBRE[2]
for c in (1,-1):
    T={}
    for o in bpy.data.objects:
        if o.type!="MESH" or "os" not in o: continue
        me=o.data; v=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",v); B=np.array(o.matrix_world); v=v.reshape(-1,3)@B[:3,:3].T+B[:3,3]; v=np.stack([v[:,0],v[:,2],-v[:,1]],1)/IN; v[:,0]*=c; me.calc_loop_triangles(); t=np.array([list(q.vertices) for q in me.loop_triangles])
        P=v[t]; m=(P[:,:,0].max(1)>3.2)&(P[:,:,0].min(1)<6.2)&(np.hypot(P[:,:,1]-Y,P[:,:,2]-Z).min(1)<1.6); P=P[m]
        for a,b,q in P:
            n=max(1,min(40,int(np.ceil(max(np.linalg.norm(b-a),np.linalg.norm(q-b),np.linalg.norm(a-q))/.05)))); g=np.array([(x/n,y/n) for x in range(n+1) for y in range(n+1-x)]); w=a+g[:,:1]*(b-a)+g[:,1:]*(q-a); r=np.hypot(w[:,1]-Y,w[:,2]-Z)
            for x,rr in zip(w[:,0],r):
                if 3.2<x<6.2: k=(o.name,o["os"],int(x/.1)); h=T.setdefault(k,[9,0]); h[0]=min(h[0],rr); h[1]=max(h[1],rr)
    print("cote","gauche" if c>0 else "droit")
    N=sorted({k[:2] for k in T})
    for n in N: print("  ",n," ".join("%.1f:%.2f-%.2f"%(k[2]*.1,T[k][0],T[k][1]) for k in sorted(T) if k[:2]==n and T[k][0]<1.0))
