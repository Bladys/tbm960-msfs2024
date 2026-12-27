import sys, numpy as np; sys.dont_write_bytecode=True
SP="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,SP+"/train/src")
import peau_ventre as P
X=np.arange(0,20.01,.5); A=np.arange(-104,-39.9,1.); Y=np.full((len(X),len(A)),np.nan)
for i,x in enumerate(X):
    for j,a in enumerate(A):
        try: Y[i,j]=P.y_peau(float(x),float(a))
        except Exception as e: pass
np.savez(SP+"/train/travail/soute/outils/peau.npz",X=X,A=A,Y=Y); np.set_printoptions(precision=2,suppress=True,linewidth=200)
print("A",A[::6]); 
for i in range(0,len(X),4): print(X[i],Y[i,::6])
print("normale",[np.round(P.normale_peau(x,-85.),3).tolist() for x in (0,4,7,10,14)])
