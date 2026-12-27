from com import *
import json
for n in ("boite_masque_g","masque_g","boite_masque_d"):
    c=K.C(n); X=K.point(c.a(c.stations(10))); print(n,X.min(0).round(1),X.max(0).round(1))
D=pickle.load(open(C+"mailles.pkl","rb"))
for n in ("PP6_MONTANT_G","PP6_MONTANT_D"): V=D[n][0]; print(n,"a",V[:,2].min().round(1),V[:,2].max().round(1))
Q=np.load(C+"essai/apres.npz"); P,M,meta=Q["P"]/.0254,Q["M"],json.loads(str(Q["meta"])); deux=np.array([m["deux"] for m in meta])[M]; op=np.array([m["cat"]==0 for m in meta])[M]; sie=np.array([m["noeud"].startswith("SIE_") for m in meta])[M]
k=(np.abs(P).min(1)[:,0]>-1)&op&(P[:,:,2].max(1)>-185)&(P[:,:,2].min(1)<-120)&(P[:,:,1].max(1)>18); P,M,deux,sie=P[k],M[k],deux[k],sie[k]; a=P[:,0]; u=P[:,1]-a; v=P[:,2]-a; G=np.cross(u,v)
def tir(o,d,avec):
    h=np.cross(d,v); det=(u*h).sum(1); g=(np.abs(det)>1e-12)&(deux|((G@d)<0))&(avec|~sie); f=1/np.where(g,det,1); s=o-a; uu=f*(s*h).sum(1); q=np.cross(s,u); vv=f*(q@d); t=f*(v*q).sum(1); g&=(uu>=0)&(vv>=0)&(uu+vv<=1)&(t>1e-3)
    if not g.any(): return None
    i=np.flatnonzero(g)[t[g].argmin()]; return meta[M[i]]["noeud"],round(float(t[i]),1)
H=lambda t:np.array(t)/.0254
for nm,o,p in (("pilote_haut d",H((.05,.80,-3.70)),(-23.0,26.6,-150.4)),("pilote_haut g",H((.05,.80,-3.70)),(23.3,26.4,-150.4)),("photo21 d",H((.25,.78,-3.6)),(-23.3,26.9,-150.4)),("passager_g av",H((.33,.35,-5.30)),(-.666/.0254,.79/.0254,-3.446/.0254))):
    p=np.array(p,float); d=p-o; d/=np.linalg.norm(d); print(nm,"avec masques",tir(o,d,True),"| sans",tir(o,d,False))
