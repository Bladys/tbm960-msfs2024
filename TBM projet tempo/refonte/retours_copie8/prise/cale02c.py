import sys, numpy as np; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage","refonte/retours_copie8/prise"]
from scipy.optimize import least_squares
import cale02 as A
G=np.unique(np.concatenate([A.pc("PP_GARNITURE_HAUT"),A.pc("PP_JOINT_GLACE")]).round(1),axis=0); G=G[(G[:,2]<-115.5)&(G[:,1]>16.5)]
A.G=G; n=len(A.B)
def res(w): p=A.pr(w,G); return np.r_[(A.pr(w,np.array(A.C))-A.q2).ravel()*1.0,A.bord(p,A.B,A.tB,A.nB),A.bord(p,A.J[:7],A.tJ[:7],A.nJ[:7])*.6,(w[6]-1250)/300*3,(w[7]-640)/60*2,(w[8]-360)/60*2]
S=[]
w=np.load(A.D+"prise/cale02_b.npy")
for k in range(4):
    w0=w.copy(); w0[3:6]+=np.random.default_rng(k).normal(0,1.0 if k else 0,3); z=least_squares(res,w0,loss="soft_l1",f_scale=4,x_scale=np.r_[[.02]*3,[1]*3,60,30,30],diff_step=1e-4,max_nfev=60); S.append((z.cost,z.x)); print("cout %.1f"%z.cost,"oeil",z.x[3:6].round(1),"f %.0f c %.0f %.0f"%tuple(z.x[6:]),flush=True)
S.sort(key=lambda z:z[0]); w=S[0][1]; r=res(w); print("temoins",r[:4].round(1),"\nvitre",r[4:4+n].round(1),"\njoint",(r[4+n:4+n+7]/.6).round(1)); np.save(A.D+"prise/cale02_0.npy",w)
