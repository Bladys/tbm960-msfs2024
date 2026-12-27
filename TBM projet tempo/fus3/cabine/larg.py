import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/cabine/src")
import file_attente
import numpy as np
import pieces_fus_cabine as K
np.set_printoptions(precision=2,suppress=True,linewidth=220)
def dense(p):
    V=np.asarray(p.v,float); P=[]
    for f in p.f:
        q=V[list(f)]; c=q.mean(0); P+= [q,c[None],(q+np.roll(q,1,0))/2,(q+c)/2]
    return np.concatenate(P)
Q=np.arange(-15,11,1.0); Y=np.arange(2,-8.1,-.5)
def table(P,s,nom):
    print(nom); print("  y\\q "+" ".join("%5.0f"%q for q in Q))
    for y in Y:
        L=[]
        for q in Q:
            k=(abs(P[:,2]-q)<.5)&(abs(P[:,1]-y)<.3); L.append((s*P[k,0]).max() if k.any() else np.nan)
        print("%5.1f "%y+" ".join("%5.2f"%l for l in L))
ag=K.siege_passager(K.ESCALIER,K.INTER_G,usb=-5.97,dx=.5,tete=(16.76,.06,.07)); P=dense(ag[0]); table(P,1,"arriere gauche, exterieur"); table(P,-1,"arriere gauche, interieur")
mg=K.siege_passager(K.EXT_MG,K.INT_M,incl=K.INCL_M,tete=(16.76,.06,-.45),dx=.35,dy=K.DY_M-1.1,dos=(7.55,9.3),recul=K.RECUL,da=1.65); P=dense(mg[0]); Y=np.arange(-3,-13.1,-.5); Q=np.arange(-20,11,1.0); table(P,1,"intermediaire gauche, exterieur"); table(P,-1,"intermediaire gauche, interieur")
