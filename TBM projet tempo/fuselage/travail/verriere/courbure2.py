# carte de la courbure de la surface S sur la vitre gauche : ecart d'angle des normales entre points voisins (degres par pouce)
import sys, numpy as np; sys.dont_write_bytecode=True
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"; sys.path.insert(0,W+(sys.argv[1] if len(sys.argv)>1 else "src")); import surface_fuselage as S
from PIL import Image
a=np.arange(-95.0,-131.0,-.25); t=np.radians(np.arange(2,96,.5)); T,A=np.meshgrid(t,a); X=S.point(T.ravel(),A.ravel(),0).reshape(*T.shape,3); N=S.normale(T.ravel(),A.ravel()).reshape(*T.shape,3)
def ang(u,v): return np.degrees(np.arccos(np.clip((u*v).sum(-1),-1,1)))
da=ang(N[1:],N[:-1])/np.linalg.norm(X[1:]-X[:-1],axis=-1); dt=ang(N[:,1:],N[:,:-1])/np.linalg.norm(X[:,1:]-X[:,:-1],axis=-1)
print("selon a : max %.1f deg/po, centiles 50/90/99 : %s"%(da.max(),np.percentile(da,[50,90,99]).round(2))); print("selon theta : max %.1f, centiles %s"%(dt.max(),np.percentile(dt,[50,90,99]).round(2)))
i=np.argsort(da.ravel())[::-1][:12]; print("plis selon a :",[tuple(np.round([da.ravel()[k],*X[:-1].reshape(-1,3)[k],np.degrees(T[:-1].ravel()[k])],1).tolist()) for k in i])
i=np.argsort(dt.ravel())[::-1][:12]; print("plis selon theta :",[tuple(np.round([dt.ravel()[k],*X[:,:-1].reshape(-1,3)[k]],1).tolist()) for k in i])
m=np.zeros((*T.shape,3),np.uint8); m[:-1,:,0]=np.clip(da*18,0,255); m[:,:-1,1]=np.clip(dt*18,0,255)
# reflet du ciel vu par la camera de f10
c=np.array([0,24.,-118]); d=np.array([.62,.34,.70]); d/=np.linalg.norm(d); o=c+d*96*70/36; V=X-o; V/=np.linalg.norm(V,axis=-1,keepdims=True); R=V-2*(V*N).sum(-1,keepdims=True)*N; r=np.clip((1-R[...,1])*255,0,255).astype(np.uint8)
q=np.concatenate([m,np.stack([r]*3,-1),((N*.5+.5)*255).astype(np.uint8)],1); Image.fromarray(q).resize((q.shape[1]*4,q.shape[0]*6),Image.NEAREST).save(W+"travail/verriere/courbure2.png"); print(q.shape)
