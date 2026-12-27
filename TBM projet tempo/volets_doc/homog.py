import numpy as np
from scipy.optimize import least_squares
# unites du dessin (plan de la platine) et pixels de la photo chariot_interne_RH_2148564
D=dict(A=(108.6,-65.2),B=(132.8,-89.4),C=(146.9,-87.3),T=(139.1,-78.5),E=(130.2,-69.5),F=(144.3,-67.3),G=(160.7,-63.3),H=(199.9,-55.5),I=(195.9,-27.6),J=(155.6,-35.1),X1=(125.2,-46.7),X2=(186.2,-37.5))
P=dict(A=(118,474),B=(349,163),C=(500,157),T=(427,278),E=(353,389),F=(506,384),G=(675,397),H=(1096,408),I=(1133,717),J=(683,717),X1=(339,647),X2=(998,628))
k=list(D); d=np.array([D[i] for i in k]); p=np.array([P[i] for i in k],float); p[:,1]*=-1; p=p*1.0
# la photo est vue a l envers : y photo vers le bas = y dessin vers le haut -> miroir ? tester similitude directe et miroir
def sim(d,p,mir):
    q=p.copy(); 
    if mir: q[:,1]*=-1
    dc,qc=d.mean(0),q.mean(0); A=(d-dc); B=(q-qc)
    U,S,Vt=np.linalg.svd(B.T@A); R=Vt.T@np.diag([1,np.sign(np.linalg.det(Vt.T@U.T))])@U.T; s=(S*[1,np.sign(np.linalg.det(Vt.T@U.T))]).sum()/(B**2).sum()
    r=A-(s*(R@B.T)).T; return s,np.degrees(np.arctan2(R[1,0],R[0,0])),np.sqrt((r**2).sum(1)),q
for m in (0,1):
    s,a,e,_=sim(d,p,m); print('miroir',m,'echelle %.4f u/px angle %.1f'%(s,a),'erreurs',np.round(e,1),'rms %.2f'%np.sqrt((e**2).mean()))
best=1 if sim(d,p,1)[2].mean()<sim(d,p,0)[2].mean() else 0
q=sim(d,p,best)[3]; o=q.mean(0); q=(q-o)/300
def hom(v,q): 
    H=np.append(v,1).reshape(3,3); w=(H@np.c_[q,np.ones(len(q))].T).T; return w[:,:2]/w[:,2:]
s0,a0,_,_=sim(d,p,best)
A=np.linalg.lstsq(np.c_[q,np.ones(len(q))],d,rcond=None)[0]; af=np.c_[q,np.ones(len(q))]@A
print('affine: erreurs',np.round(np.hypot(*(af-d).T),2),'valeurs singulieres',np.linalg.svd(A[:2].T)[1]/300)
v0=np.r_[A.T.ravel(),0,0]; f=least_squares(lambda v:(hom(v,q)-d).ravel(),v0)
print('homographie: erreurs',np.round(np.hypot(*(hom(f.x,q)-d).T),2),'termes',f.x[6:]); 
J=np.array([(hom(f.x,np.array([[h,0]]))-hom(f.x,np.array([[-h,0]])))[0]/(2*h) for h in (.01,)]+[(hom(f.x,np.array([[0,h]]))-hom(f.x,np.array([[0,-h]])))[0]/(2*h) for h in (.01,)])
print('echelles locales au centre',np.linalg.svd(J)[1]/300,'rapport',np.linalg.svd(J)[1][0]/np.linalg.svd(J)[1][1])
