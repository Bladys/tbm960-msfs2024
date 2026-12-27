import sansbl, sys, numpy as np, math
import pieces_fus_porte_pilote as M
n=M._n([.77,.62,.16]); r=M.VO_P[1]; z=np.arange(-1.0,.2,.01); t=np.array([-.62,.77,0]); t/=np.linalg.norm(t)
for a in (-131.52,-131.65,-131.8,-132.0,-132.2):
  for u in (0,-.1,-.2,-.35,-.5):
    c=np.array([18.41,24.56,a])+u*t
    try: R=M.rep_sur(M.f_haut,c-3*n,n)
    except BaseException as E: print(a,u,"rien"); continue
    H=[]
    for v in np.arange(0,2*math.pi,.6):
        g=M.f_haut((R@[r*math.cos(v),r*math.sin(v),0,1])[:3]+z[:,None]*R[:3,2]); k=(g<=0).nonzero()[0]; H.append(float(z[k.max()]) if len(k) else -9)
    print(a,u,"pose",np.round(R[:3,3],2),"n",np.round(R[:3,2],2),"min %.2f"%min(H),"max %.2f"%max(H))
