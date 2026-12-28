import sys; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage"]; import numpy as np, peau as K, pieces6_porte as M
M.vitre_poignee(); c=K.C("vitre_porte"); import inspect; s=inspect.getsource(M.plaque); print(s[s.index("e = K.ebrasement"):][:200]); 
import pieces6_prise as PR; e=PR.ebrasement(); n=len(PR._ordinaire(1)[1]) if hasattr(PR,"_ordinaire") else 0; m,l,x,n=PR._ordinaire(1); G=m.V.reshape(12,n+1,3); w=np.linalg.norm(np.diff(G,axis=0),axis=2).sum(0)*25.4
for a in range(1230,1780,30): i=int(np.argmin(abs(x-a))); print(a,round(float(w[i]),1),G[0,i].round(2),G[-1,i].round(2))
