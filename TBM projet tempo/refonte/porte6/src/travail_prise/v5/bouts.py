import sys; sys.dont_write_bytecode=True; sys.path[:0]=["H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src","H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage"]
import numpy as np,pieces6_prise as PR,pieces6_prise_v4 as P4; print(PR.__file__); v=np.linspace(0,4,2001)
nu,l,xs,n=PR._ordinaire(); G=nu.V.reshape(12,-1,3); gz=np.linspace(0,1,12)**1.25; t=np.linspace(0,1,4001)
from scipy.spatial import cKDTree
for M,nom in ((P4,"v4"),(PR,"v5")):
    for k in (0,3):
        for d in (0,2):          # au bord du bossage, et 2 mm au dehors
            x=M.FONDU[k]+(-d if k==0 else d); S=M.surface(np.full(2001,x),v); H=M._hermite(M._lit(np.full(4001,x)),t); print(nom,"x %.0f (x-XC %.0f) : ecart a l'ebrasement recalcule %.4f mm"%(x,x-M.XC,cKDTree(H).query(S)[0].max()*25.4))
h=[i for i in range(len(xs)) if 172<xs[i]<600 and 150<l[i]<700]; e=[np.linalg.norm(PR._hermite(PR._lit(np.full(12,xs[i])),gz)-G[:,i],axis=1).max()*25.4 for i in h]
print("ordinaire recalcule contre K.ebrasement aux stations (x, ecart mm) :",[(round(float(xs[i])),round(float(a),4)) for i,a in zip(h,e)])
print(PR.mesures()); print("creux() rend",len(P4.creux()),"valeurs en v4,",len(PR.creux()),"en v5")
