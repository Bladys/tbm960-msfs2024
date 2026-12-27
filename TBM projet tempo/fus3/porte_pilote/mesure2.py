import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_pilote/src")
import numpy as np, os
import file_attente
import pieces_fus_porte_pilote as Q
from pieces_fus_porte_pilote import *; _n=Q._n
np.set_printoptions(precision=4,suppress=True)
s=s_y(1.45,False); print("s",s)
pt=lambda d,e,s=s: K.point(au(s)[0]+e*au(s)[1],d)[0]
for d,e in ((-2.44,.20),(-2.38,.06),(-2.22,-.12),(-1.98,-.175),(-1.45,-.225),(-.70,-.165),(-.10,-.15),(.18,-.10),(0,0),(0,.035)): print(d,e,pt(d,e))
A=pt(-2.38,.06); B=MV.CORDON[1]; P=F.matrice(*F.AXES["PORTE_PILOTE"]); B1=F.applique(P,B[None])[0]; print("A",A,"B1",B1)
M=F.etire(A,B,A,B1); u=_n(B-A); bd=pt(-.10,-.15); q=F.applique(np.linalg.inv(M),bd[None])[0]; b0=(q-A)-((q-A)@u)*u; print("bosse fermee sans vrille",b0, "u",u)
bas=np.array([0,-1.0,0]); bas=_n(bas-(bas@u)*u); ang=np.degrees(np.arctan2(np.cross(bas,_n(b0))@u,bas@_n(b0))); print("angle de bas vers b0 :",ang)
P2=np.array([pt(d,e) for d,e in ((-2.44,.20),(-2.38,.06),(-2.22,-.12),(-1.98,-.175),(-1.45,-.225),(-.70,-.165),(-.10,-.15),(.18,-.10))])
R=F.matrice(A,B,ang); Mi=np.linalg.inv(M@R); print("ferme, avec vrille:\n",F.applique(Mi,np.r_[P2,B1[None]]))
