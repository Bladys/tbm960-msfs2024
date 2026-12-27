import sys,json,numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/avion/src/fuselage")
import surface_fuselage as S, tolerie as TO, cotes_fuselage as F
def sa(P): th=np.arctan2(P[:,0],P[:,1]-S.YC(P[:,2])); return np.stack([TO._long(th,P[:,2])-TO._long(np.zeros(len(P)),P[:,2]),P[:,2]],1)
def cont(n,d=0):
    k,C=F.contour(n,d); return TO.direct(sa(k.point(C)))
for n in F.NOMS:
    C=cont(n); print("%-14s s %.1f a %.1f  a %.1f a %.1f  n %d"%(n,C[:,0].min(),C[:,0].max(),C[:,1].min(),C[:,1].max(),len(C)))
D=json.load(open(T+"cockpit_d/zones/coque/sortie/bord_porte.json")); A=np.array(D["arete"]); Np=np.array(D["normale"]); q=A-np.array(D["prof_arete"])[:,None]*Np
C=cont("pilote"); Q=sa(q)
def sd(Q,C):
    A_=C; B=np.roll(C,-1,0); u=B-A_; r=Q[:,None]-A_[None]; t=np.clip((r*u).sum(2)/(u*u).sum(1),0,1); d=np.linalg.norm(r-t[...,None]*u,axis=2); i=d.argmin(1)
    cr=u[i,0]*r[np.arange(len(Q)),i,1]-u[i,1]*r[np.arange(len(Q)),i,0]; return np.where(cr>0,-1,1)*d.min(1)
e=sd(Q,C); print("arete coque : ecart au contour exterieur (carte peau)"); print([(round(float(A[i,1]),1),round(float(A[i,2]),1),round(float(e[i]),2)) for i in range(0,len(A),40)])
for a,b in (("vitre_pilote","pilote"),("F3","cabine"),("R2","issue"),("vitre_pilote","pilote")):
    e=sd(cont(a),cont(b)); print(a,"dans",b,"bande",(-e).min().round(2),(-e).max().round(2))
print("AXES",F.AXES)
