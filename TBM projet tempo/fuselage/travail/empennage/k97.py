# k97.py : profils d'intensité à travers le bord de fuite de la direction (vue arrière de N2PD) : arêtes en px natifs depuis le bord de fuite du modèle
import numpy as np
from k91 import *
from k39 import ech
P,c=cam("bl"); I=Image.open("../../recherche/empennage/photos/"+SRC["bl"]).convert("RGB"); A=np.asarray(I).astype(float)
def profil(y,lo=-22,hi=12,deg=-16.5,larg=.5,m=31,pas=.1):
    M=np.array(K.etat(direction=deg)["QUEUE_DIRECTION"]); ap=lambda p: p@M[:3,:3].T+M[:3,3]; yy=np.linspace(y-larg,y+larg,m); L=P(ap(np.stack([0*yy,yy,E.bf_derive(yy)],1))); t=L[-1]-L[0]; t/=np.linalg.norm(t); nn=np.array([-t[1],t[0]]); nn*=np.sign(nn[0]); s=np.arange(lo,hi,pas)
    G=ech(A,L[None,:,0]+s[:,None]*nn[0],L[None,:,1]+s[:,None]*nn[1]).mean(1); return s,G
if __name__=="__main__":
    for y in (30,33,38,42,46,50,54,58,62,65,68,72,75,77,79,81,83,85.5,87,90,94,98,100.8,102,103):
        s,G=profil(y); r=[]
        for ch in range(3):
            g=np.gradient(np.convolve(G[:,ch],np.ones(5)/5,"same"),s); r.append(" ".join("%+.1f(%+.0f)"%(s[j],g[j]) for j in range(6,len(s)-6) if abs(g[j])==np.abs(g[max(0,j-7):j+8]).max() and abs(g[j])>9))
        print("y %5.1f R: %s\n         B: %s"%(y,r[0],r[2]))
