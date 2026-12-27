# section balayee par les pieces mobiles dans l'epaisseur de la cloison : balayage.py -- <blend> <sortie.npz> [a0=-75.48] [a1=-74.84] [n=9]
import bpy, sys, numpy as np
sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import cotes_train as K
a=sys.argv[sys.argv.index("--")+1:]; Q=dict(x.split("=",1) for x in a[2:] if "=" in x); bpy.ops.wm.open_mainfile(filepath=a[0]); IN=.0254; P=[]
for o in bpy.data.objects:
    if o.type!="MESH" or o.name.startswith("ETIQUETTE_") or o.get("module","")=="soute": continue
    me=o.data; B=np.array(o.matrix_world); c=np.array([v.co for v in me.vertices])@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN; me.calc_loop_triangles(); t=np.array([tuple(x.vertices) for x in me.loop_triangles])
    P.append((o.name,o.get("os","FIXE") if o.get("os") in K.GROUPES else "FIXE",c,t))
A=np.linspace(float(Q.get("a0",-75.48)),float(Q.get("a1",-74.84)),int(Q.get("n",9))); out={}
def coupe(c,t,a0):
    z=c[:,2]-a0; T=c[t]; s=z[t]; L=[]
    m=(s.min(1)<0)&(s.max(1)>0)
    for q,h in zip(T[m],s[m]):
        p=[]
        for i,j in ((0,1),(1,2),(2,0)):
            if h[i]*h[j]<0: k=h[i]/(h[i]-h[j]); p.append(q[i]+k*(q[j]-q[i]))
        if len(p)==2: L.append(np.concatenate([p[0][:2],p[1][:2]]))
    return L
et=[("r%.2f"%k,(k,None,0,0)) for k in np.round(np.concatenate([np.arange(0,.12,.01),np.arange(.12,1.001,.04)]),3)]+[("s%d_%d"%(b,int(100*e)),(1,e,b,0)) for b in (-28,0,28) for e in (-K.DETENTE,0,K.ECRASEMENT)]
for nom,e in et:
    G=K.etat(*e)
    for n,os_,c,t in P:
        if os_=="FIXE" and nom!="r0.00": continue
        R=np.array(G[os_]) if os_!="FIXE" else np.eye(4); d=c@R[:3,:3].T+R[:3,3]
        if d[:,2].min()>A[-1] or d[:,2].max()<A[0]: continue
        for a0 in A:
            S=coupe(d,t,a0)
            if S: out.setdefault(n,[]).append(np.column_stack([np.array(S),np.full(len(S),a0),np.full(len(S),e[0] if nom[0]=="r" else 2+e[2]/100)]))
np.savez(a[1],**{k:np.concatenate(v) for k,v in out.items()})
for k,v in sorted(out.items()):
    v=np.concatenate(v); x=np.r_[v[:,0],v[:,2]]; y=np.r_[v[:,1],v[:,3]]; print("COUPE %-24s x %.2f..%.2f y %.2f..%.2f  etats %s"%(k,x.min(),x.max(),y.min(),y.max(),sorted(set(np.round(v[:,5],2)))[:14]))
