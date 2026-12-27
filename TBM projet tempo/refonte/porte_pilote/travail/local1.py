import sansbl, sys, numpy as np, math
import pieces_fus_porte_pilote as M
K=M.K; F=M.F; P1=F.matrice(*F.AXES["PORTE_PILOTE"])
for e in (-1.5,-1.6,-1.8,-2.0,-2.2):
    q=K.de_points(K.point(M.au([57.8],e)[0],-3.0)); o=K.point(q,-5.2)[0]; R=M.rep_sur(M.f_haut,o,K.normale(q)[0]); 
    z=np.arange(-1.0,.2,.01); r=M.VO_P[1]; H=[]
    for v in np.arange(0,2*math.pi,.4):
        g=M.f_haut((R@[r*math.cos(v),r*math.sin(v),0,1])[:3]+z[:,None]*R[:3,2]); k=(g<=0).nonzero()[0]; H.append(round(float(z[k.max()]),2) if len(k) else None)
    d=K.de_points(R[None,:3,3]); print(e,"pose",np.round(R[:3,3],2),"n",np.round(R[:3,2],2),"n peau",np.round(K.normale(q)[0],2),"r",r,H)
print("voyant haut"); n=M._n([.77,.62,.16])
for a in (-131.52,-131.2,-130.8,-130.4):
  for dy in (0,-.4,-.8):
    c=np.array([18.41,24.56,a])+dy*np.array([-.62,.77,0])*-1
    try: R=M.rep_sur(M.f_haut,c-3*n,n)
    except BaseException as E: print(a,dy,"rien"); continue
    H=[]
    for v in np.arange(0,2*math.pi,.6):
        g=M.f_haut((R@[r*math.cos(v),r*math.sin(v),0,1])[:3]+z[:,None]*R[:3,2]); k=(g<=0).nonzero()[0]; H.append(round(float(z[k.max()]),2) if len(k) else None)
    pp=R[:3,3]; q=K.de_points(pp[None]); print(a,dy,"pose",np.round(pp,2),"n",np.round(R[:3,2],2),H)
print("vis haut"); 
