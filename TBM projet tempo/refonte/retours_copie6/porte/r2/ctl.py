# aretes libres, faces fines, retournees de la garniture neuve
import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src")
import numpy as np, peau as K, pieces6_porte as M, pieces6_prise as PR
from collections import Counter
for c in(1,-1):
    m=PR.ebrasement(c); T=m.triangles(); V=m.V*25.4; k=np.round(V/.002).astype(np.int64); _,r=np.unique(k,axis=0,return_inverse=True); r=r.ravel(); t=r[T]; ok=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,2]!=t[:,0]); print("cote",c,"triangles",len(t),"degeneres",(~ok).sum()); t=t[ok]
    E=Counter(tuple(sorted((a,b))) for f in t.tolist() for a,b in((f[0],f[1]),(f[1],f[2]),(f[2],f[0]))); P=np.zeros((r.max()+1,3)); P[r]=V
    lib=[e for e,n in E.items() if n==1]; q,h=K.vers_carte(P[np.array(lib)].mean(1)/25.4); d=np.abs((PR.contour() if c>0 else __import__("pieces6_fente").contour_droite()).proche(q)[1]); au=[(e,round(float(a),1),round(float(b),1)) for e,a,b in zip(lib,d,-h) if a>.4 and b<52]; print(" libres",len(lib),"hors des deux bords",len(au),au[:6]); print(" aretes a 3 faces",sum(n>2 for n in E.values()))
    X=V[m.triangles()]; f=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]); a=np.linalg.norm(f,axis=1); n=f/a[:,None]; N=m.N[m.triangles()]; s=(n[:,None]*N).sum(2); b=np.flatnonzero(s.min(1)<.5); print(" coins a plus de 60 deg de leur face",len(b)); 
    for i in b[np.argsort(-a[b])][:12]: x=X[i].mean(0); L=np.linalg.norm(X[i]-np.roll(X[i],1,0),axis=1); print("   aire %.4f mm2, cotes %s, cos %s, H %s"%(a[i]/2,L.round(2),s[i].round(2),(x/25.4).round(2)))
