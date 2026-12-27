# garde du phare au-dessus de la face exterieure des trappes fermees, train rentre (dans Blender, a cause de peau_ventre)
import sys, math
sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import numpy as np, cotes_train as K, peau_ventre as PV
J=K.etat(0.0,None,0.0,0.0)["JAMBE"]; A=np.radians(np.arange(0,360,5))
def base(a,b):
    n=np.array([-a,-b,1.0]); n/=np.linalg.norm(n); x=np.array([1.0,0,0]); x=x-(x@n)*n; x/=np.linalg.norm(x); return np.stack([x,np.cross(n,x),n],1)
def garde(P):
    h=P@K.T2H[:3,:3].T+K.T2H[:3,3]; h=h@J[:3,:3].T+J[:3,3]; g=[]
    for q in h:
        n=PV.normale_peau(q[0],q[2]); p=PV.point_peau(q[0],q[2]); g.append(-(q-p)@n)
    return h,np.array(g)
i_=math.radians(K.PHARE_INCL); BK=np.stack([[1,0,0],[0,math.cos(i_),math.sin(i_)],[0,-math.sin(i_),math.cos(i_)]],1); O=np.array(K.PHARE_T)
def sur_T(a,b):                      # lacet a et tangage b ajoutes au repere de K
    return BK@base(a,b)
G0=O+BK@np.array([-.030,.084,0.0])
for nom,o,B in (("pose de K",O,BK),("pose lue",G0,sur_T(.113,.015)),("centre lu, sans lacet",G0,BK)):
    for R_,z in ((2.40,-.04),(2.36,.0),(1.80,.115)):
        P=o+(R_*np.cos(A))[:,None]*B[:,0]+(R_*np.sin(A))[:,None]*B[:,1]+z*B[:,2]; h,g=garde(P); i=g.argmin(); print("GARDE %-22s R %.2f z %+.3f : mini %.3f in en x %.2f y %.2f a %.2f (angle %d) ; a l'oppose %.3f"%(nom,R_,z,g[i],*h[i],int(round(np.degrees(A[i]))),g[(i+36)%72]))
