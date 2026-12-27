import sys,time; sys.path.insert(0,'mesure_sol')
import numpy as np, vue, cam
from avion import avion
W,H=1645,721; t=time.time(); ag=float(np.load('mesure_sol/p1_amort_g.npy'))
D=avion(vue.Decor(taille=2048,livree='texture.NOIR_INTEGRAL'),portes={'TRAPPE_GPU':2.0},amort_g=ag,cales=True); p=np.load('mesure_sol/p1_cam1.npy'); I,P,X,q,N=D.photo(p,W,H); print(D.n,time.time()-t,np.round(p,3))
vue.sauve(I,'mesure_sol/crops/r1.png'); J=vue.lit('essai_2312/p1_cable.png'); m=X[...,0]>=0; M=J.copy(); M[m]=.5*J[m]+.5*I[m]; vue.sauve(M,'mesure_sol/crops/r1_mix.png')
