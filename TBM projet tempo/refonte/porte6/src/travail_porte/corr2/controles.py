import sys,pickle; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/porte6/src/travail_porte/corr2/essai/fige"); import numpy as np, peau as K, pieces6_porte as M
np.set_printoptions(suppress=True,precision=2)
D={n:K.Maille(*v) for n,v in pickle.load(open(T+"refonte/porte6/src/travail_porte/corr2/mailles1.pkl","rb")).items()}
c=K.C("porte_pilote")
s=open(T+"refonte/porte6/src/travail_porte/corr/controles.py",encoding="utf-8").read(); a=s.index("A=D["); b=s.index("V=np.concatenate([D[n].V for n in")
exec(s[a:b])
for n in ("PP_GARNITURE_HAUT","PP_GARNITURE_BAS","PP6_MONTANT_G","PP6_PAROI_BASSE_G","PP6_MONTANT_D","PP6_PAROI_BASSE_D","PP6_PARE_BRISE_G"):
    m=D[n]; f=m.triangles(); V=m.V; g=np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]]); L=np.linalg.norm(g,axis=1); ok=L>1e-9; k=((g/(L[:,None]+1e-15))[:,None]*m.N[f]).sum(2).min(1)
    E=np.stack([np.linalg.norm(V[f[:,i]]-V[f[:,(i+1)%3]],axis=1) for i in range(3)],1).max(1); al=E*E/np.maximum(L,1e-12); dn=K.densite(m); print(n,len(f),"nuls",int((~ok).sum()),"retournes",int((k[ok]<0).sum()),"angle normale >25deg",int((k[ok]<np.cos(np.radians(25))).sum()),"allongement 99%",np.percentile(al[ok],99).round(0),"uv",np.round(dn,2))
import json
for s_ in ("_g","_d"):
    J=D["PP6_JOINTS"+s_.upper()]; pb=K.C("pare_brise"+s_); q,e=K.vers_carte(J.V); d=pb.proche(q)[1]; dp=c.proche(q)[1] if s_=="_g" else np.full(len(q),99.); print("joints",s_,"plus loin sur la glace, mm (negatif = au dela du bord)",d.min().round(2),"; plus pres de l'axe du jeu de porte",dp.min().round(2))
