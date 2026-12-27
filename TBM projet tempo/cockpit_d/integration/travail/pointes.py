# -*- coding: utf-8 -*-
"""petites pieces de l'ancien encadrement qui percent la garniture neuve, sur la copie"""
import os,sys; ICI=os.path.dirname(os.path.abspath(__file__)).replace("\\","/"); sys.path[:0]=[ICI+"/../outils",ICI+"/../../socle"]
import numpy as np, gltf_ecrit, morceaux as MO
from morceaux import groupes
from scipy.spatial import cKDTree
q=int(sys.argv[1]) if len(sys.argv)>1 else 0
R=ICI+"/../projet/model/"
e=gltf_ecrit.Doc(R+"TBM960_COCKPIT_LOD%d.gltf"%q); pos=MO.positions(e); P,N,W_=[],[],[]; rng=np.random.default_rng(1)
for n in e.j["nodes"]:
    if "mesh" not in n or n["name"] not in ("POR_013","COCKPIT_COQUE","COCKPIT_PLAFOND","COCKPIT_PLANCHE_COTES"): continue
    for r in e.j["meshes"][n["mesh"]]["primitives"]:
        V=(np.asarray(e.D[r["attributes"]["POSITION"]],float)/.0254+pos[n["name"]])[np.asarray(e.D[r["indices"]]).reshape(-1,3).astype(int)]; w=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]); a=np.linalg.norm(w,axis=1)/2; k=np.repeat(np.arange(len(V)),np.maximum(1,(a/.01).astype(int))); s,u=np.sqrt(rng.random(len(k)))[:,None],rng.random(len(k))[:,None]
        P.append(V[k,0]*(1-s)+V[k,1]*s*(1-u)+V[k,2]*s*u); N.append(w[k]/(np.linalg.norm(w[k],axis=1)[:,None]+1e-12)); W_+= [n["name"]]*len(k)
P,N,W_=np.vstack(P),np.vstack(N),np.array(W_); arbre=cKDTree(P); print(len(P),"points de garniture")
d=gltf_ecrit.Doc(R+"TBM960_FUSELAGE_LOD%d.gltf"%q); t=MO.positions(d)
for n in d.j["nodes"]:
    if "mesh" not in n: continue
    for p in d.j["meshes"][n["mesh"]]["primitives"]:
        m=d.j["materials"][p["material"]]["name"]
        if n["name"] not in ("FUSELAGE_MESH","PORTE_PILOTE_MESH","CABINE_MESH","PP_PENE_HAUT_MESH","PP_PENE_AV_MESH"): continue
        X=np.asarray(d.D[p["attributes"]["POSITION"]],float)/.0254+t[n["name"]]; T=np.asarray(d.D[p["indices"]]).reshape(-1,3).astype(int); g=groupes(X,T); G=g.max()+1; vg=np.full(len(X),-1); vg[T.reshape(-1)]=np.repeat(g,3); nb=np.bincount(vg[vg>=0],minlength=G)
        z=np.nonzero((vg>=0)&(X[:,2]>-154)&(X[:,2]<-100)&(np.hypot(X[:,0],X[:,1]-8)<27.5))[0]
        if not len(z): continue
        ec,i=arbre.query(X[z]); h=((X[z]-P[i])*N[i]).sum(1); lat=np.sqrt(np.maximum(ec**2-h**2,0)); hm=np.full(G,-9.); ok=(lat<.45)&(h<3); np.maximum.at(hm,vg[z][ok],h[ok]); nv=np.bincount(vg[z][ok&(h>.02)],minlength=G)
        for c in np.nonzero(hm>.02)[0]:
            x=X[vg==c]; print("%-18s %-20s groupe %5d : %5d sommets, %4d devant, au plus %.2f po ; %s..%s"%(n["name"],m,c,nb[c],nv[c],hm[c],x.min(0).round(1).tolist(),x.max(0).round(1).tolist()))
