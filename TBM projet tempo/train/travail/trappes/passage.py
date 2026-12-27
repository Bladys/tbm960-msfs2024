import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import numpy as np, cotes_train as K, math
o=np.array(K.VERIN_AR); p0=np.array(K.AXE_VERIN)
def dist(a,b,c,d,n=241):
    P=a+np.linspace(0,1,n)[:,None]*(b-a); Q=c+np.linspace(0,1,n)[:,None]*(d-c); D=np.linalg.norm(P[:,None]-Q[None],axis=2); i=np.unravel_index(D.argmin(),D.shape); return D[i],P[i[0]],Q[i[1]],i[0]/(n-1)
for k in (1,.5,.22,.15,.11,.08,.06,.05,.04,.03,.02,.01,0):
    M=K.etat(k,None,0,0); ph=K.angle_jambe(k); s=K.angle_arbre(ph); e=K._pt(M["JAMBE"],K.AXE_VERIN); t=""
    for c in (1,-1):
        a=K._pt(M["PORTE_G" if c>0 else "PORTE_D"]@K.m_porte(c,K.ouverture(c)),K.accroche(c)); b=K._bout(c,s); d,P,Q,z=dist(a,b,o,e); L=np.linalg.norm(b-a); t+="  c %+d dist %.3f a z %.2f (a %.1f) s %.2f |"%(c,d,z*L,P[2],np.linalg.norm(Q-o))
    print("P sortie %.2f arbre %.1f"%(k,s),t)
