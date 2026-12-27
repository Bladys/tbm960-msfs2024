import sys,time; sys.path.insert(0,'mesure_sol')
import numpy as np, vue
D=vue.Decor(); t=time.time()
D.ajoute('TBM960_GROUPE_PARC',0,{'GPU_APPROCHE':0,'GPU_CABLE':99})
p=np.load('mesure_sol/p2_init.npy'); I,P,X,q,N=D.photo(p,1364,866); print(time.time()-t,'s',D.n)
vue.sauve(I,'mesure_sol/crops/r2_0.png'); J=vue.lit('essai_2312/p2_groupe.png'); m=X[...,0]>=0; M=J.copy(); M[m]=.5*J[m]+.5*I[m]; vue.sauve(M,'mesure_sol/crops/r2_0_mix.png')
