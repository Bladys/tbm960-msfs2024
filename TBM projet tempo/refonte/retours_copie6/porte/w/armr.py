# dessous de l'accoudoir droit : rayon vers le haut / position paroi neuve autour de DIV_002
import sys,numpy as np; sys.path.insert(0,"refonte/avion/src"); import gltf_np as G
P="cockpit_d/integration/final/projet/model/TBM960_%s_LOD0.gltf"; V=[];N=[]
for m in ("CABINE","COCKPIT","FUSELAGE"):
    for n,k,mat,X,I in G.Modele(P%m).morceaux():
        if "COL" in n[:12] or "OCCULT" in n: continue
        T=X[I]/.0254; g=((T.max(1)>[-26,-6,-139])&(T.min(1)<[-19,5,-131])).all(1); V.append(T[g]); N+=[m[:3]+":"+n+"/"+mat["name"]]*int(g.sum())
V=np.concatenate(V); N=np.array(N)
for a in (-136.2,-135.2,-134.3):
    print("coupe a",a)
    S=[]
    for t,n in zip(V,N):
        z=t[:,2]-a; p=[]
        for i,j in ((0,1),(1,2),(2,0)):
            if z[i]*z[j]<0: p.append(t[i]+(t[j]-t[i])*z[i]/(z[i]-z[j]))
        if len(p)==2 and min(p[0][1],p[1][1])<5 and max(p[0][1],p[1][1])>-3: S.append((n.split("TBM960_")[-1][:34],round(p[0][0],2),round(p[0][1],2),round(p[1][0],2),round(p[1][1],2)))
    for s in sorted(S,key=lambda s:(s[0],s[2])): print("  ",s)
