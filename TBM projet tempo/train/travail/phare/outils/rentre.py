# garde du phare au-dessus de la face exterieure des trappes fermees, train rentre : pose de K, puis pose lue sur la photo (lacet, decalage)
import sys, math
from repere import *
import peau_ventre as PV
J=K.etat(0.0,None,0.0,0.0)["JAMBE"]
def garde(P_T):
    P=np.atleast_2d(P_T); h=P@K.T2H[:3,:3].T+K.T2H[:3,3]; h=h@J[:3,:3].T+J[:3,3]; return h,np.array([ (q[1]-PV.y_peau(q[0],q[2])) for q in h ])
A=np.radians(np.arange(0,360,5))
def cercle_(o,B,R_,z): return o+(R_*np.cos(A))[:,None]*B[:,0]+(R_*np.sin(A))[:,None]*B[:,1]+z*B[:,2]
BK=np.stack([XL,YL,ZL],1); BC=U3@base(roulis=0.0)
for nom,o,B in (("pose de K",O,BK),("pose lue",G0,BC),("pose lue sans lacet",G0,BK)):
    for R_,z in ((2.40,0.0),(2.36,.03),(1.80,.115),(1.80,.12)):
        h,g=garde(cercle_(o,B,R_,z)); i=g.argmin(); print("%-22s R %.2f z %+.3f : garde mini %.3f in en x %.2f y %.2f a %.2f (angle %d)"%(nom,R_,z,g[i],*h[i],int(np.degrees(A[i]))))
