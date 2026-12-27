import sys,time; sys.path.insert(0,'mesure_sol')
import numpy as np, vue, cam
W,H=1085,1082
D=vue.Decor(taille=2048); D.ajoute('TBM960_CALES_AVANT',0); p=np.load(sys.argv[1]); I,P,X,q,N=D.photo(p,W,H)
J=vue.lit('essai_2312/p3_cale.png'); m=X[...,0]>=0; M=J.copy(); M[m]=.5*J[m]+.5*I[m]; vue.sauve(M,'mesure_sol/crops/r3c_mix.png'); vue.sauve(I,'mesure_sol/crops/r3c.png')
