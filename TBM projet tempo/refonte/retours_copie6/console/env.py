# encombrement derriere le bandeau : pour chaque u, v du casier, distance libre vers l'avant (n negatif) avant de heurter une autre piece
import sys,numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/avion/src",T+"cockpit_d/socle"]
import gltf_np as G, repere as R
B=R.PLANS["bandeau"]; PR=T+"cockpit_d/integration/final/projet/model/"
Q=[];N=[];K=[]
for m in ("COCKPIT","FUSELAGE","CABINE","PORTES","TABLETTE"):
    try: d=G.Modele(PR+"TBM960_%s_LOD0.gltf"%m)
    except FileNotFoundError: print("absent",m); continue
    for n,k,mat,X,I in d.morceaux():
        if n.startswith("TBM960_COL") or "OCCULT" in n or "COLLISION" in n: continue
        q=B.uv(X/.0254)[I]; g=(q[...,0].max(1)>150)&(q[...,0].min(1)<410)&(q[...,1].max(1)>-60)&(q[...,1].min(1)<80)&(q[...,2].max(1)>-330)&(q[...,2].min(1)<30)
        if g.any(): Q.append(q[g]); N.append(m+"|"+n+"|"+str(mat.get("name"))); K+= [len(N)-1]*int(g.sum()); a=q[g].reshape(-1,3); print("%-60s %5d u %6.1f %6.1f v %6.1f %6.1f n %7.1f %6.1f"%(N[-1],g.sum(),*np.stack([a.min(0),a.max(0)],1).ravel()))
Q=np.vstack(Q); np.savez(T+"refonte/retours_copie6/console/env.npz",Q=Q,K=np.array(K),N=np.array(N))
