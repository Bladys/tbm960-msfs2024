# joint_geo.py : vues serrees (2400 px) de l'interieur ; garde les points vus a moins de 6 cm d'un joint CKP_COQUE / TBM960_* (liste de ombres/final6_marches.json). Geometrie seulement : les cartes se lisent ensuite (joint_fin.py)
import sys, os, json, time, numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; L=T+"refonte/retours_copie6/lumiere/"; PR=T+"cockpit_d/integration/final/projet/"; sys.argv=sys.argv[:1]; sys.path.insert(0,T+"refonte/exterieur/travail")
import rendu; from rendu import Scene, regarde; from scipy.spatial import cKDTree
rendu.PROJET=PR; S=Scene(["FUSELAGE","PORTES","CABINE","COCKPIT"],{},livree=None,niveau=0,dossier=PR+"model"); op=S.C==0; W=2400
D=json.load(open(L+"ombres/final6_marches.json",encoding="utf-8"))["marches"]; J=np.array([e["point"] for e in D if e["meme_couleur"] and any(c.startswith("CKP_COQUE") for c in e["cartes"]) and any(c.startswith("TBM960") for c in e["cartes"])]); tj=cKDTree(J); print(len(J),"joints")
TE=dict(pilote=(.32,.566,-3.62),centre_av=(.02,.62,-3.35),copilote=(-.32,.566,-3.62),bas=(.02,.25,-3.55)); DI=dict(av=(0,-.15,1),g=(1,-.2,0),d=(-1,-.2,0),h=(.02,1,.02),b=(.02,-1,.02),ar=(0,-.15,-1))
comp=[os.path.basename((p["comp"] or "sans").replace("\\","/")) for p in S.pieces]; bon=np.array([c.startswith("CKP_COQUE") or c.startswith("TBM960_") for c in comp]); R=[]
for a in TE:
    for b in DI:
        t0=time.time(); o=np.array(TE[a]); K=np.asarray(regarde(tuple(o),tuple(o+np.array(DI[b],float)),1.0),float)
        for i in range(6):
            try: I,u,v,z=S.lance(op,K,W,W); break
            except AssertionError as e: time.sleep(4); print("attend",str(e)[:80])
        fw,r=K[3:6],K[6:9]; h=np.cross(r,fw); ok=I>=0; y,x=np.nonzero(ok); t=I[ok]; g=bon[S.M[t]]; y,x,t=y[g],x[g],t[g]; Vw=fw+r*((x[:,None]+.5)/W*2-1)+h*(1-(y[:,None]+.5)/W*2); Vw/=np.linalg.norm(Vw,axis=1,keepdims=True); P=o+Vw*z[y,x][:,None]
        d=tj.query(P,distance_upper_bound=.06)[0]; k=np.isfinite(d); y,x,t,P,Vw=y[k],x[k],t[k],P[k],Vw[k]; N=S.G[t].copy(); s=(N*Vw).sum(1); k=s<-.12; y,x,t,P,N=y[k],x[k],t[k],P[k],N[k]
        uu,vv=u[y,x],v[y,x]; w=np.c_[1-uu-vv,uu,vv]; uv=np.einsum("pk,pkc->pc",w,S.U[t]); R.append((P.astype(np.float32),N.astype(np.float32),uv.astype(np.float32),S.M[t].astype(np.int32))); print(a,b,len(P),"%.0f s"%(time.time()-t0),flush=True)
P,N,U,M=[np.concatenate([r[i] for r in R]) for i in range(4)]; k=np.unique(np.c_[np.round(P/.0009).astype(np.int32),M],axis=0,return_index=True)[1]; np.savez(L+"reprise/joint_geo.npz",P=P[k],N=N[k],U=U[k],M=M[k],J=J,comp=np.array(comp),noeud=np.array([p["noeud"] for p in S.pieces]),alb=np.array([os.path.basename((p["alb"] or "").replace("\\","/")) for p in S.pieces]),fac=np.array([p["fac"][:3] for p in S.pieces])); print(len(k),"points gardes")
