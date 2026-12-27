# camera des deux gros plans du noeud (mount_rh2 et mount_lh2, quart 1 ; lh retourne) d'apres le roulement, la face dressee, la douille et les axes des tubes ; repere T
import sys, json, math
sys.dont_write_bytecode=True; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/src")
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
import cotes_train as K
Y0,Z0=K.PIVOT_T[1],K.PIVOT_T[2]; XD,ZD=K.DIR_ARBRE["x"],K.DIR_ARBRE["z"]; xa,xb=K.PALIER["x"]; RP=K.PALIER["r"]; rb=K.PALIER["r_bague"]; yb,yh=K.DIR_DOUILLE["y"]; rd=K.DIR_DOUILLE["r"]
H2T=np.array(K.H2T); T_=lambda p: (H2T@np.r_[np.array(p,float),1])[:3]
A0=np.array([XD,29.05,ZD]); A1=T_((5.65,-16.206,-72.1)); C0,C1=T_(K.PATTE_C["depart"]),T_(K.PATTE_C["bout"]); n_=lambda v: v/np.linalg.norm(v); DA,DC=n_(A1-A0),n_(C1-C0)
t=np.linspace(0,2*np.pi,181); rond=lambda x,r: np.stack([np.full(181,x),Y0+r*np.cos(t),Z0+r*np.sin(t)],1); dcyl=lambda y,r: np.stack([XD+r*np.cos(t),np.full(181,y),ZD+r*np.sin(t)],1)
# mesures : (px) ; lh deja retourne (950 - x)
OB=dict(rh=dict(bague=(378,548,317,487),face=(None,598,268,532),haut=[(386.5,104)],bas=[(184,413),(320,443)],axeA=[(100,56)],bordC=[((950,115),(950,215)),((750,202),(750,296))]),
        lh=dict(bague=(950-580,950-415,331,499),face=(None,950-368,286,547),haut=[(950-545,132)],bas=[(950-774,400),(950-640,446)],axeA=[(950-805,60)],bordC=[((950,178),(950,270)),((750,247),(750,350))]))
def pj(q,P):
    R=Rot.from_rotvec(q[:3]).as_matrix(); p=np.atleast_2d(P)@R.T+q[3:6]; return np.stack([q[6]*p[:,0]/p[:,2]+475,q[6]*p[:,1]/p[:,2]+356],1)
def ligne(q,p,d): a,b=pj(q,np.array([p,p+d*6])); return a,n_(b-a)
def res(q,o,detail=False):
    r=[]; u=pj(q,rond(xa+.015,rb)); r+=[(u[:,0].min()-o["bague"][0]),(u[:,0].max()-o["bague"][1]),(u[:,1].min()-o["bague"][2]),(u[:,1].max()-o["bague"][3])]
    u=pj(q,rond(xa,RP)); r+=[.6*(f_-v) for f_,v in ((u[:,0].max(),o["face"][1]),(u[:,1].min(),o["face"][2]),(u[:,1].max(),o["face"][3]))]
    h=pj(q,dcyl(yh,rd)); b=pj(q,dcyl(yb,rd)); a_,d_=ligne(q,np.array([XD,yb,ZD]),np.array([0,1.,0])); nn=np.array([-d_[1],d_[0]]); lat=lambda P: (P-a_)@nn
    cote=lambda P,s: P[np.argmax(s*lat(P))]
    s=np.sign(lat(pj(q,np.array([[XD,Y0,Z0]])))[0]); e=cote(h,s)-np.array(o["haut"][0]); r+=[.7*e[0],.7*e[1]]; e=cote(b,-s)-np.array(o["bas"][0]); r+=[.7*e[0],.7*e[1]]
    a_,d_=ligne(q,A0,DA); nn=np.array([-d_[1],d_[0]]); r+=[.5*(np.array(p)-a_)@nn for p in o["axeA"]]
    a_,d_=ligne(q,C0,DC); nn=np.array([-d_[1],d_[0]]); r+=[.5*((np.array(p)+np.array(p2))/2-a_)@nn for p,p2 in o["bordC"]]
    return np.array(r) if detail else np.r_[r,(q[6]-1054)/60]
S={}
for v in ("rh","lh"):
    best=None
    for ax in (-.4,0,.4):
        for ay in (-.4,0,.4):
            R0=np.array([[0,0,1.],[0,-1.,0],[1.,0,0]]); R0=Rot.from_euler("xyz",[ax,ay,-.15]).as_matrix()@R0; c=np.array([xa,Y0,Z0]); q0=np.r_[Rot.from_matrix(R0).as_rotvec(),-R0@c+np.array([0,.5,11.4]),1054]
            s=least_squares(res,q0,args=(OB[v],),loss="soft_l1",f_scale=4)
            if best is None or s.cost<best.cost: best=s
    q=best.x; R=Rot.from_rotvec(q[:3]).as_matrix(); print(v,"f %.0f"%q[6],"camera T",np.round(-R.T@q[3:6],1),"reste px",np.round(res(q,OB[v],True),1)); S[v]=dict(R=R.tolist(),t=q[3:6].tolist(),f=float(q[6]))
json.dump(S,open(W+"/train/travail/verin/cale_gp.json","w"))
