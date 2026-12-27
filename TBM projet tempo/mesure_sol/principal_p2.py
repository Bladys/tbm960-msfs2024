import sys; sys.path.insert(0,'mesure_sol')
import numpy as np, vue, cam
from avion import avion
W,H=1364,866; p=np.load('mesure_sol/p2_cam3.npy'); ag=float(np.load('mesure_sol/p1_amort_g.npy')); t=float(np.load('mesure_sol/p3_t.npy'))
D=avion(vue.Decor(taille=2048,livree='texture.NOIR_INTEGRAL'),train=t,amort_g=ag,amort_d=ag,cales=True,moteur=True,helice=False); I,P,X,q,N=D.photo(p,W,H,fond=(.27,.3,.33))
J=vue.lit('essai_2312/p2_groupe.png'); m=X[...,0]>=0; M=J.copy(); M[m]=.5*J[m]+.5*I[m]; vue.sauve(M,'mesure_sol/crops/r2_princ_mix.png'); vue.sauve(I,'mesure_sol/crops/r2_princ.png')
