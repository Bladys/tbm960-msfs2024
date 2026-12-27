import numpy as np, profil2 as Q
b=np.array([11.873,-15.117]); h=np.array([9.792,-11.664]); t=(h-b)/np.hypot(*(h-b)); n=np.array([-t[1],t[0]])
c=Q.c
def cam(P): return Q.C.cam(c,np.asarray(P,float))
def surplaque(w,H,e=0): X=b+t*H+n*e; return cam([X[0],X[1],-w])
