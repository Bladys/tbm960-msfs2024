# coupe.py -- <blend> <sortie.npz> axe:valeur:x0,x1,y0,y1,a0,a1 ...     sections planes de toutes les pieces, en pouces (repere H)
import sys, os
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; sys.path.insert(0,W+"fus3/porte_pilote/src")
import file_attente, bpy, numpy as np, json
import mouvement_fus as K
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254; R=[]
P=[]
for o in bpy.data.objects:
    if o.type!="MESH" or "os" not in o or o.name.startswith("ETIQUETTE_"): continue
    me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); c=c.reshape(-1,3); c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN; me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); P.append((o.name,o["os"],c,t.reshape(-1,3)))
out={}
for q in A[2:]:
    ax,val,bo=q.split(":")[:3]; et=q.split(":")[3] if len(q.split(":"))>3 else ""; k="xya".index(ax); val=float(val); b=np.array([float(v) for v in bo.split(",")]).reshape(3,2)
    e={}
    if et: n,v=et.split("="); e={n:float(v)}
    M=K.etat(**e); S=[]; N=[]
    for nom,os_,c,t in P:
        m=M[os_]; c=c@m[:3,:3].T+m[:3,3]
        if (c.max(0)<b[:,0]).any() or (c.min(0)>b[:,1]).any(): continue
        T=c[t]; d=T[:,:,k]-val; g=(d.min(1)<0)&(d.max(1)>=0); T,d=T[g],d[g]
        if not len(T): continue
        seg=[]
        for p,q_ in ((0,1),(1,2),(2,0)):
            w=d[:,p]/(d[:,p]-d[:,q_]+1e-15); X=T[:,p]+w[:,None]*(T[:,q_]-T[:,p]); ok=(d[:,p]<0)!=(d[:,q_]<0); X[~ok]=np.nan; seg.append(X)
        seg=np.stack(seg,1); s=np.array([x[~np.isnan(x[:,0])][:2] for x in seg if (~np.isnan(x[:,0])).sum()>=2])
        if len(s): i=[j for j in range(3) if j!=k]; mm=s.mean(1); g=((mm>b[:,0])&(mm<b[:,1])).all(1) if False else ((mm[:,i]>b[i,0])&(mm[:,i]<b[i,1])).all(1); s=s[g]
        if len(s): S.append(s[:,:,i]); N+= [nom]*len(s)
    out[q]=(np.concatenate(S) if S else np.zeros((0,2,2)),np.array(N))
np.savez(A[1],**{"s%d"%i:v[0] for i,v in enumerate(out.values())},**{"n%d"%i:v[1] for i,v in enumerate(out.values())},cles=np.array(list(out)))
print("COUPES",len(out),flush=True)
