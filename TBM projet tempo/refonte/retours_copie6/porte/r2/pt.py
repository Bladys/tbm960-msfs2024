import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src")
import numpy as np, pieces6_prise as PR
PR.ebrasement(1); S=PR._M["S",1]
for i in(S.ia,S.ib): print(i,"l",S.l[i],"x",S.x[i],"m",S.m(np.array([S.l[i]])), [ (S.p(np.array([S.l[i]]),np.array([v]))[0]*.0254).round(4).tolist() for v in(.5,1.5,2.5,3)])
print("m autour",[(round(float(a),1),round(float(S.m(np.array([a]))[0]),4)) for a in np.arange(S.l[S.ia],S.l[S.ia]+30,3)])
