# k95.py : profils d'intensité à travers le bord de fuite : écart normal (px natifs) des arêtes par rapport au bord de fuite haut du modèle
import numpy as np,sys
from k91 import *
from k39 import ech
CA={}
def profil(n,deg,cote,x,lo,hi,pas=.1,larg=.6,m=25):
    if n not in CA:
        P,c=cam(n); I=Image.open("../../recherche/empennage/photos/"+SRC[n]).convert("RGB"); CA[n]=(P,c,I.size[0]/c["w"],np.asarray(I).astype(float).mean(-1))
    P,c,k,A=CA[n]; M=np.array(K.etat(profondeur=deg)["QUEUE_PROFONDEUR_"+("G" if cote>0 else "D")]); ap=lambda p: (p*np.array([cote,1,1]))@M[:3,:3].T+M[:3,3]; pt=lambda x,a,s: P(ap(np.stack([x,E.y_plan(x,a,s),a],1)))*k
    xx=np.linspace(x-larg,x+larg,m); L=pt(xx,E.bf_plan(xx),1); t=L[-1]-L[0]; t/=np.linalg.norm(t); nn=np.array([-t[1],t[0]]); nn*=np.sign(nn[1]); s=np.arange(lo,hi,pas); G=np.array([A_ for A_ in ech(A[...,None],L[None,:,0]+s[:,None]*nn[0],L[None,:,1]+s[:,None]*nn[1])[...,0]]).mean(1)
    R=np.array(c["R"]); q=ap(np.array([[x,float(E.y_plan(x,float(E.bf_plan(x)),1)),float(E.bf_plan(x))]]))[0]; e=k*c["f"]/(R@(q-np.array(c["pos"])))[2]
    f=lambda a,sg: float((pt(np.array([x]),np.array([a]),sg)[0]-L[m//2])@nn); mod=dict(bas=f(float(E.bf_plan(x)),-1),tabh=f(float(E.ligne_tab_prof(x)),1),tabb=f(float(E.ligne_tab_prof(x)),-1)); return s,G,e,mod
if __name__=="__main__":
    n,deg,cote=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); lo,hi=(float(v) for v in sys.argv[4].split(","))
    for x in (float(v) for v in sys.argv[5].split(",")):
        s,G,e,mod=profil(n,deg,cote,x,lo,hi); g=np.gradient(np.convolve(G,np.ones(7)/7,"same"),s); i=[j for j in range(6,len(s)-6) if abs(g[j])==np.abs(g[max(0,j-8):j+9]).max() and abs(g[j])>3]
        print("%s x=%5.1f  %.1f px/in  modele bas %.1f tab dessus %.1f dessous %.1f | aretes :"%(n,x,e,mod["bas"],mod["tabh"],mod["tabb"])," ".join("%+.1f(%+.0f)"%(s[j],g[j]) for j in i))
