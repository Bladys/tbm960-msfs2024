from m import *
import sys,gl
sys.path.insert(0,T+"refonte/porte6/src"); import peau as K
o=gl.load(gl.M+"TBM960_PORTES_LOD0.gltf")
g=[]
for n,m,W,t in o:
    if n=="VITRE_PILOTE": g.append((W,t,m))
for W,t,m in g:
    U=W[np.unique(t)]; print(m,len(t),np.round(U.min(0),3),np.round(U.max(0),3))
W,t,_=g[0]; U=W[np.unique(t)]
h=U/.0254          # model x,y,z -> H x,y,a
q,e=K.vers_carte(h); d=K.exterieur(q,0); dist=np.linalg.norm(h-d,axis=1)*25.4
print("e mm",np.percentile(e,[0,5,50,95,100]).round(2)); print("epaisseur ext->glace",np.percentile(dist,[0,50,100]).round(2), "epaisseur S->ext", np.percentile(K.epaisseur(q),[0,50,100]).round(1))
l,dd=K.C("vitre_porte").proche(q); v=K.verre("vitre_porte"); print("dist au verre", np.round([v.proche(q)[1].min(),v.proche(q)[1].max()],1))
s=(l>300)&(l<530); print("zone bossage: e",np.round([e[s].min(),e[s].max()],2) if s.any() else None, s.sum())
np.save(D+"glace.npy",h); pickle.dump((h,t),open(D+"glace.pkl","wb"))
