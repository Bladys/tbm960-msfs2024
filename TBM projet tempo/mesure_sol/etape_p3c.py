import sys,time; sys.path.insert(0,'mesure_sol')
import numpy as np, vue, cam
from apparie import *; from recale import recale
W,H=1085,1082
D=vue.Decor(taille=4096); D.ajoute('TBM960_CALES_AVANT',0); J=vue.lit('essai_2312/p3_cale.png'); Jg=gris(J)
mp=np.ones((H,W),bool); mp[:8,615:]=False; mp[244:280,276:812]=False; mp[580:606,134:160]=False
p=np.load('mesure_sol/p3c_init.npy')
for tour,(R,h,s,tk) in enumerate(((20,20,2.0,6.0),(10,16,1.2,3.0),(6,14,.8,2.0),(4,14,.6,1.5),(3,14,.6,1.2),(3,14,.6,1.2))):
    I,P,X,q,N=D.photo(p,W,H,fond=(.27,.3,.33)); m=(X[...,0]>=0); A=flou(gris(I),s); B=flou(Jg,s*.6); r=apparie(A,B,m,h=h,R=R,pas=6,masque_photo=mp,seuil=.7,couvre=.45)
    X3,uv,L=equations(r,P); ok=np.isfinite(X3).all(1); r,X3,uv,L=r[ok],X3[ok],uv[ok],L[ok]
    p,e,w,C,bon=recale(X3,uv,L,p,tukey=tk); print('tour',tour,len(r),bon.sum(),'eqm %.3f'%np.sqrt((e[bon]**2).mean()),np.round(p,3)); print('   sigma',np.round(np.sqrt(np.diag(C)),3))
np.save('mesure_sol/p3c_cam1.npy',p); np.savez('mesure_sol/p3c_vig.npz',r=r,X=X3,uv=uv,L=L,w=w,e=e,bon=bon)
I,P,X,q,N=D.photo(p,W,H,fond=(.27,.3,.33)); m=(X[...,0]>=0); M=J.copy(); M[m]=.5*J[m]+.5*I[m]; vue.sauve(M,'mesure_sol/crops/r3c_mix.png'); vue.sauve(I,'mesure_sol/crops/r3c.png')
