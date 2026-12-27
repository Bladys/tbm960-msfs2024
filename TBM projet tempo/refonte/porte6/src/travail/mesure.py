"""profondeur sous la peau exterieure des faces interieures du modele actuel, par piece : cartes (s, a) au pouce"""
import sys,os,numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; D=T+"refonte/porte6/src/travail/"; sys.path.insert(0,T+"refonte/avion/src/fuselage")
import surface_fuselage as F, tolerie as TO
from scipy.interpolate import RegularGridInterpolator as RG
s_=np.arange(-80,80.01,.5); a_=np.arange(-280,-89.9,.5); f=D+"ext.npz"
if os.path.exists(f): z=np.load(f); X,N=z["X"],z["N"]
else:
    A,B=np.meshgrid(s_,a_,indexing="ij"); z0=TO._long(np.zeros(A.size),B.ravel()); th=TO.tour(TO._angle(A.ravel()+z0,B.ravel())); X=F.point(th,B.ravel()).reshape(A.shape+(3,)); N=F.normale(th,B.ravel()).reshape(A.shape+(3,)); np.savez(f,X=X,N=N)
IX,IN=RG((s_,a_),X,bounds_error=False,fill_value=None),RG((s_,a_),N,bounds_error=False,fill_value=None)
z=np.load(D+"modele_actuel.npz"); P=z["P"].astype(float)/.0254; M=z["M"]; nom=z["noms"]
g=(P[:,:,2].max(1)<-88)&(P[:,:,2].min(1)>-280)&(np.array([not n.startswith("COCKPIT|SIE") and "SIEGES" not in n for n in nom])[M]); P,M=P[g],M[g]
E=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); ar=np.linalg.norm(E,axis=1)/2; E/=2*ar[:,None]+1e-12
k=np.clip(np.ceil(ar/.05),1,400).astype(int); i=np.repeat(np.arange(len(P)),k); r=np.random.default_rng(1).random((len(i),2)); r=np.where(r.sum(1)[:,None]>1,1-r,r); r[np.r_[True,np.diff(i)>0]]=1/3
Q=P[i,0]+(P[i,1]-P[i,0])*r[:,:1]+(P[i,2]-P[i,0])*r[:,1:]; print(len(Q))
th=np.arctan2(Q[:,0],Q[:,1]-F.YC(Q[:,2])); sa=np.stack([TO._long(th,Q[:,2])-TO._long(np.zeros(len(Q)),Q[:,2]),Q[:,2]],1); d=np.zeros(len(Q))
for _ in range(12):
    X0,n=IX(sa),IN(sa); R=Q-X0; d=(R*n).sum(1); t=R-d[:,None]*n; e=(IX(sa+[.25,0])-IX(sa-[.25,0]))/.5; e2=(IX(sa+[0,.25])-IX(sa-[0,.25]))/.5
    a11,a12,a22=(e*e).sum(1),(e*e2).sum(1),(e2*e2).sum(1); b1,b2=(e*t).sum(1),(e2*t).sum(1); de=a11*a22-a12**2; sa=sa+.8*np.stack([(a22*b1-a12*b2)/de,(a11*b2-a12*b1)/de],1); sa[:,0]=np.clip(sa[:,0],-79,79); sa[:,1]=np.clip(sa[:,1],-279,-90.5)
np.savez_compressed(D+"nuage.npz",sad=np.c_[sa,d].astype(np.float32),M=M[i],n=(E[i]*IN(sa)).sum(1).astype(np.float32),noms=nom,Q=Q.astype(np.float32))
