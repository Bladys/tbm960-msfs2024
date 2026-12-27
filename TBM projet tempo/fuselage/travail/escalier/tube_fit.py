# axe 3D du tube deploye : centre du cercle de racine et centre de la boule de l'embout, trois photos calees
import sys; sys.path.insert(0,".")
import numpy as np
from scipy.optimize import least_squares
import pj, mouv_fus_escalier as K
from n2_tube import ideal
RT,RB=.492,.500; AX={"fhahf651":(8.42,-3.75,-.62,18.70),"n960dh":(8.99,-2.76,.25,19.55)}
def pt(ph,s):
    a,b,_,_=AX[ph]; A,B=np.array([25.86,a,K.A_R]),np.array([41.40,b,K.A_R]); d=(B-A)/np.linalg.norm(B-A); return pj.px(ph,A+s*d)[0]
p0,p1=np.array([730,285.]),np.array([118,968.]); t=(p1-p0)/np.linalg.norm(p1-p0); m=np.array([-t[1],t[0]])
N2=[ideal(p0+3*t-2.2*m)[0],ideal(p0+916.5*t+.8*m)[0]]
def modele(ph,A,B):
    """points vus : bord proche du cercle de racine, et contour de la boule dans le sens du tube"""
    c=pj.C[ph]; o=np.array(c["pos"]); u=(B-A)/np.linalg.norm(B-A); w=o-A; w/=np.linalg.norm(w); n=w-(w@u)*u; n/=np.linalg.norm(n); a=pj.px(ph,A+RT*n)[0]
    b=pj.px(ph,B)[0]; b2=pj.px(ph,B+.01*u)[0]; e=(b2-b)/np.linalg.norm(b2-b); z=abs((B-o)@np.array(c["R"])[2]); return a,b+e*RB*c["f"]/z
def f(q,plan=None,s2=3.):
    A,B=(q[:3],q[3:]) if plan is None else (np.r_[q[:2],plan],np.r_[q[2:4],plan]); r=[]
    for ph in AX: a,b=modele(ph,A,B); r+=[a-pt(ph,AX[ph][2]),b-pt(ph,AX[ph][3])]
    r+=[(pj.px("n2_H",A)[0]-N2[0])/s2,(pj.px("n2_H",B)[0]-N2[1])/s2]; return np.concatenate(r)
def dit(n,A,B,r): print("%-14s racine"%n,np.round(A,2),"boule",np.round(B,2),"L %.2f"%np.linalg.norm(B-A),"pente %.1f"%np.degrees(np.arctan2(A[1]-B[1],B[0]-A[0])),"lacet %.1f"%np.degrees(np.arctan2(B[2]-A[2],B[0]-A[0])),"residus px",np.round(r[:8],1),"n2",np.round(r[8:],1))
for s2 in (2.,4.,8.):
    r=least_squares(f,[25.7,8.8,K.A_R,41,-2.6,K.A_R],kwargs=dict(s2=s2)); J=np.linalg.inv(r.jac.T@r.jac); dit("libre n2/%g"%s2,r.x[:3],r.x[3:],f(r.x,None,1.)); print("     sigmas",np.round(np.sqrt(np.diag(J)),2))
for a in (-196.4,-196.68,-196.9):
    r=least_squares(f,[25.7,8.8,41,-2.6],kwargs=dict(plan=a,s2=4.)); dit("a = %.2f"%a,np.r_[r.x[:2],a],np.r_[r.x[2:],a],f(r.x,a,1.))
