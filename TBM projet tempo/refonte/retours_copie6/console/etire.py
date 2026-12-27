# etirement de la mise a plat du casier neuf ; place de la zone de clic du logement ; mouvements de la console
import sys,json; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.dont_write_bytecode=True; sys.path[:0]=[T+"refonte/avion/src",T+"cockpit_d/socle"]
import numpy as np, gltf_np as G, repere as R; B=R.PLANS["bandeau"]
z=np.load(T+"refonte/retours_copie6/console/essai/casier.npz"); P=z["P"]*1000; U=z["U"]*1080
e1,e2=P[:,1]-P[:,0],P[:,2]-P[:,0]; ar=np.linalg.norm(np.cross(e1,e2),axis=1)/2; x=e1/(np.linalg.norm(e1,axis=1)[:,None]+1e-12); n=np.cross(e1,e2); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12; y=np.cross(n,x)
M=np.stack([np.stack([(e1*x).sum(1),(e2*x).sum(1)],1),np.stack([(e1*y).sum(1),(e2*y).sum(1)],1)],1); Q=np.stack([U[:,1]-U[:,0],U[:,2]-U[:,0]],2); ok=ar>1e-3; J=Q[ok]@np.linalg.inv(M[ok]); s=np.linalg.svd(J,compute_uv=False); a=ar[ok]; A=s[:,0]/np.maximum(s[:,1],1e-9); d=np.sqrt(s[:,0]*s[:,1]); C=np.array([[B.uv(q/25.4) for q in t] for t in P[ok]]).mean(1); N=n[ok]
def w(v,p): i=np.argsort(v); c=np.cumsum(a[i])/a.sum(); return v[i][np.searchsorted(c,p)]
print("densite uv/mm  p5 %.2f  med %.2f  p95 %.2f"%tuple(w(d,p) for p in(.05,.5,.95)),"| anisotropie med %.2f p95 %.2f max %.1f"%(w(A,.5),w(A,.95),A.max()),"| part d'aire > 1,5 : %.1f %%"%(100*a[A>1.5].sum()/a.sum()))
for k in np.argsort(-(A-1)*a)[:12]: print("   aniso %.1f dens %.2f aire %.0f mm2 centre u %.0f v %.0f n %.0f"%(A[k],d[k],a[k],*C[k]))
g=G.Modele(T+"cockpit_d/integration/final/projet/model/TBM960_COCKPIT_LOD0.gltf")
for no,_,mat,X,I in g.morceaux():
    if no in("TAB_ZONE_LOGEMENT","TAB_LOGEMENT","DRO_012","DRO_012_FIXE","TAB_CORPS"): q=np.array([B.uv(p) for p in X/.0254]); print(no,mat.get("name"),"min",q.min(0).round(1),"max",q.max(0).round(1))
m=json.load(open(T+"cockpit_d/zones/console/sortie/mouvements.json",encoding="utf-8")); r=json.load(open(T+"cockpit_d/integration/travail/jeu/mouvements.json",encoding="utf-8")); print(type(m),type(r),str(m)[:300]); print(str(r)[:300])
