import numpy as np, forme as F, centre as C
np.set_printoptions(suppress=True,precision=2,linewidth=200)
print("LEV\n",C.LEV); print("CON\n",C.CON); print("BOR\n",C.BOR)
y=np.arange(11,20,.5); print("porte",np.c_[y,F.bord_porte(y)])
print("U0 section\n",C.f(np.array([9.0]),np.arange(0,14.))[0])
for u in (6,7,8,10): print(u,C.f(np.array([float(u)]),np.array([4,6,8,9,11,13.]))[0].tolist())
