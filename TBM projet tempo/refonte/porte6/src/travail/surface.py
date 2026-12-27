import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/porte6/src"); import numpy as np, peau as K, json
from PIL import Image
s=np.arange(-70,70.01,.5); a=np.arange(-262,-95.9,.5); S,A=np.meshgrid(s,a,indexing="ij"); q=np.stack([S.ravel(),A.ravel()],1)
P=K.point(q); y=P[:,1]; vit=np.zeros(len(q),bool)
for n in ("pare_brise_g","pare_brise_d"): vit|=K.dans(q,K.C(n).q[::20])
for c in (1,-1): sc=K.C("casquette_g" if c>0 else "casquette_d").q; b=np.interp(np.abs(q[:,0]),np.abs(sc[np.argsort(np.abs(sc[:,0])),0]),sc[np.argsort(np.abs(sc[:,0])),1]); vit|=(q[:,0]*c>13)&(q[:,1]>b)
u=(y>-15.6)&~vit&~((np.abs(q[:,0])<=13)&(q[:,1]>-121)); e,d=K.vers_carte(P,"X"); print("points utiles",u.sum(),"; profondeur sous la peau mm : min %.1f  max %.1f ; dehors %d"%(d[u].min(),d[u].max(),(d[u]<=0).sum())); i=np.flatnonzero(u)[np.argsort(d[u])[:3]]; print("plus mince en (s,a)",q[i].tolist())
k1,k2=K.courbures(q); kk=np.maximum(np.abs(k1),np.abs(k2)); print("courbure 1/m : max %.2f (rayon mini %.0f mm), centile 99 %.2f"%(kk[u].max(),1000/kk[u].max(),np.percentile(kk[u],99))); i=np.flatnonzero(u)[np.argsort(-kk[u])[:4]]; print(q[i].tolist())
# variation de courbure et tangence : angle entre normales a 5 mm
h=5/25.4; n=K.normale(q); an=np.maximum(*[np.degrees(np.arccos(np.clip((n*K.normale(q+v)).sum(1),-1,1))) for v in ([h,0],[0,h])]); print("angle des normales a 5 mm : max %.2f deg"%an[u].max())
dk=np.maximum(*[np.abs(K.courbures(q+v)[0]-k1) for v in ([.25,0],[0,.25])]); print("saut de courbure sur 6 mm (1/m) : max %.2f, centile 99 %.2f"%(dk[u].max(),np.percentile(dk[u],99))); i=np.flatnonzero(u)[np.argsort(-dk[u])[:4]]; print(q[i].tolist())
def img(v,m,f): z=np.where(u,v,np.nan).reshape(S.shape)[:,::-1]; t=np.clip(z/m,-1,1); r=np.stack([np.where(t>0,1,1+t),1-np.abs(t),np.where(t<0,1,1-t)],-1); r[np.isnan(z)]=.6; return np.kron(r,np.ones((3,3,1)))
o=np.concatenate([img(k1,4,0),np.zeros((6,3*len(a),3)),img(k2,1.5,0)]); Image.fromarray((o*255).astype(np.uint8)).save(T+"refonte/porte6/img/peau_courbures.png")
d=json.load(open(T+"cockpit_d/zones/plafond/sortie/ouvertures.json",encoding="utf-8"))["trous"]
print("accessoires de plafond, hauteur devant S en mm :",{n:np.round(K.vers_carte(np.array(v["contour"]))[1][[0,len(v["contour"])//3,2*len(v["contour"])//3]],1).tolist() for n,v in d.items()})
q=np.array([[23.,-151.],[24,-148],[22,-154],[23,-159]]); print("masques : mm sous la peau",K.epaisseur(q).round(1),"(les coupes sont posees a 58,4)")
for y_,a_ in ((15,-215),(15,-160),(4.5,-170),(-8,-135),(-8,-145)): p=K.point(K.flanc(y_,a_,1))[0]; print("demi-largeur a y",y_,"a",a_,p.round(2)[0])
