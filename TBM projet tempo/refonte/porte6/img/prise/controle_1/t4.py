from m import *
import sys
sys.path.insert(0,T+"refonte/porte6/src"); import peau as K
h,t=pickle.load(open(D+"glace.pkl","rb"))
q,e=K.vers_carte(h); d=np.linalg.norm(h-K.exterieur(q,0),axis=1)*25.4
l,dd=K.C("vitre_porte").proche(q)
for lo,hi in ((330,380),(380,450),(450,520)):
    s=(l>lo)&(l<hi); print(lo,hi,"e",np.round(np.sort(e[s]),1),"depth",np.round(np.sort(d[s]),1),"distverre",np.round(np.sort(dd[s]),0))
