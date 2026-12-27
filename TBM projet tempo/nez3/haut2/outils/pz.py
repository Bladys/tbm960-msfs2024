# cameras de l'image z1ljcq (1280x720) : quatre calages independants ; projection des points de K
import sys, json, numpy as np
sys.dont_write_bytecode=True
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; SRC=W+"/nez3/haut2/src"; sys.path.insert(0,SRC)
import cotes_train as K
from scipy.spatial.transform import Rotation as Ro
def cam(q):
    R=Ro.from_rotvec(q[3:6]).as_matrix(); C=np.array(q[:3]); f=q[6]; k1,k2=q[7],q[8]
    def pj(X):
        Y=(np.atleast_2d(np.asarray(X,float))-C)@R.T; u=Y[:,:2]/Y[:,2:]; r2=(u**2).sum(1); g=1+k1*r2+k2*r2*r2; return np.array([640.,360.])+f*u*g[:,None]
    def rayon(u,v):
        p=(np.array([u,v])-[640.,360.])/f; q_=p.copy()
        for _ in range(80): r2=q_@q_; q_=p/(1+k1*r2+k2*r2*r2)
        d=R.T@np.r_[q_,1]; return C.copy(),d/np.linalg.norm(d)
    return pj,rayon,C
w=np.load(W+"/train/travail/soute/outils/camz1.npy")
CAMS={"z1p":cam(np.r_[w[:6],w[6]/1.5,-0.2736516655420163,0.05855017014573583]),"j7":cam(np.load(W+"/relecture_nez/train_contre/cam_joint_7.npy")),"j9":cam(np.load(W+"/relecture_nez/train_contre/cam_joint_9.npy"))}
def auplan(n,u,v,axe,val): o,d=CAMS[n][1](u,v); return o+d*(val-o[axe])/d[axe]
