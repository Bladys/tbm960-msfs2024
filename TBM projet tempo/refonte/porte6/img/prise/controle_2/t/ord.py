import pickle,sys,numpy as np
sys.dont_write_bytecode=True; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/porte6/src")
import peau as K, pieces6_porte as M
D=T+"refonte/porte6/img/prise/controle_2/t/"
A=pickle.load(open(D+"neuf.pkl","rb"))["PP_GARNITURE_HAUT"]; C=pickle.load(open(D+"topo.pkl","rb"))["C"]
H=lambda v: np.stack([v[:,0],v[:,2],-v[:,1]],1)/0.0254
V=H(A["v"]); t=A["t"]
for c in np.unique(C):
    s=C==c; q,e=K.vers_carte(V[np.unique(t[s])][::7]); print(c,s.sum(),"e",e.min().round(1),e.max().round(1))
M.vitre_poignee(); o=K.ebrasement("vitre_porte6",12.0,bord_mm=9.0,rangs=11,pas_mm=24,tendre=False)
To=[]
for f in o.F:
    f=[int(i) for i in f if i>=0]; To.append(f[:3])
    if len(f)==4: To.append([f[0],f[2],f[3]])
pickle.dump((o.V,To),open(D+"ord.pkl","wb"))
