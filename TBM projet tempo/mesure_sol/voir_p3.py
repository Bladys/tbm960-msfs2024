import sys,time; sys.path.insert(0,'mesure_sol')
import numpy as np, vue, cam
from avion import avion, noeud, trs
W,H=1085,1082; t=float(sys.argv[1]); pc=np.load('mesure_sol/p3c_cam1.npy')
M=noeud('TBM960_TRAIN','TRAIN_COULISSANT',{'TRAIN_AVANT':t})@trs((0,-.3820,.0648)); Mi=M.copy(); Mi[:3,3]/=.0254
p=pc.copy(); p[:3]=Mi[:3,:3]@pc[:3]+Mi[:3,3]; p[3:6]=cam.vers_w(cam.rodrigues(pc[3:6])@Mi[:3,:3].T); print('camera dans le repere avion, t =',t,np.round(p,3)); np.save('mesure_sol/p3_cam0.npy',p)
D=avion(vue.Decor(taille=2048,livree='texture.NOIR_INTEGRAL'),train=t,chariot=False,moteur=False,cales=True,helice=False,ailes=False,principal=False); I,P,X,q,N=D.photo(p,W,H,fond=(.27,.3,.33))
J=vue.lit('essai_2312/p3_cale.png'); m=X[...,0]>=0; M=J.copy(); M[m]=.5*J[m]+.5*I[m]; vue.sauve(M,'mesure_sol/crops/r3_mix.png'); vue.sauve(I,'mesure_sol/crops/r3.png')
