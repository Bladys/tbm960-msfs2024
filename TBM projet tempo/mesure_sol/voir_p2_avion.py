import sys,time; sys.path.insert(0,'mesure_sol')
import numpy as np, vue, cam
from avion import avion
W,H=1364,866; t=time.time()
D=avion(vue.Decor(taille=2048,livree='texture.NOIR_INTEGRAL'),capot={'CAPOT_PORTE_G':3.333,'CAPOT_PORTE_D':0},portes={'PORTE_CABINE':6.667,'PORTE_PILOTE':5.333}); p=np.load('mesure_sol/p2_cam1.npy').copy(); p[:3]+=[0,.631,-117.998]; np.save('mesure_sol/p2_cam2.npy',p); I,P,X,q,N=D.photo(p,W,H); print(D.n,time.time()-t,np.round(p,3))
vue.sauve(I,'mesure_sol/crops/r2_avion.png'); J=vue.lit('essai_2312/p2_groupe.png'); m=X[...,0]>=0; M=J.copy(); M[m]=.5*J[m]+.5*I[m]; vue.sauve(M,'mesure_sol/crops/r2_avion_mix.png')
