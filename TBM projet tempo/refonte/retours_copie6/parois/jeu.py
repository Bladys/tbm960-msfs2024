import sys,numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/porte6/src"]
import pieces6_porte as W; K=W.K
from scipy.spatial import cKDTree
z=np.load(T+"refonte/retours_copie6/casquette/pose.npz"); C=z["T"].astype(float); 
def semis(C,pas=.02):
    a=np.linalg.norm(np.cross(C[:,1]-C[:,0],C[:,2]-C[:,0]),axis=1)/2; k=np.repeat(np.arange(len(C)),np.maximum(3,(a/pas**2).astype(int))); g=np.random.default_rng(1); s,u=np.sqrt(g.random(len(k)))[:,None],g.random(len(k))[:,None]; return (1-s)*C[k,0]+s*(1-u)*C[k,1]+s*u*C[k,2]
g=(np.abs(C[:,:,0]).max(1)>10)&(C[:,:,1].max(1)>8); P=semis(C[g]); t=cKDTree(P); print(len(P))
for c,x in ((1,"pare_brise_g"),(-1,"pare_brise_d")):
    e=K.ebrasement(x,14.5,bord_mm=8.0,rangs=7,pas_mm=20); j=W.joint_glace(x,14.5,12.0); q=K.vers_carte(e.V)[0]*[c,1]; qj=K.vers_carte(j.V)[0]*[c,1]
    de=t.query(e.V)[0]*25.4; dj=t.query(j.V)[0]*25.4
    # par station : l'ebrasement a (rangs+1) x (m+1)
    m1=len(e.V)//8; E=e.V.reshape(8,m1,3); D=de.reshape(8,m1); Q=q.reshape(8,m1,2)
    print(x,"station, x y a du bord, q0, jeu mini par rang (bord->verre) mm")
    for i in range(m1):
        if Q[0,i,0]>20 and Q[0,i,1]>-119 or (Q[0,i,0]>10 and Q[0,i,1]>-112): print(i,E[0,i].round(1),Q[0,i].round(1),D[:,i].round(1), "verre",E[7,i].round(1))
