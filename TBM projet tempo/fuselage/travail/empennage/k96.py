# k96.py : bord de fuite de la direction sur la vue arrière de N2PD, redressé le long du bord : lignes du modèle (face gauche rouge, droite magenta), ligne du tab
import numpy as np,sys
from k91 import *
from k39 import ech
def bande(n,deg,Y0,Y1,lo,hi,z=7,W=1840,g=.8,trait=True,tab=0.,IM=None):
    P,c=cam(n); I=IM or Image.open("../../recherche/empennage/photos/"+SRC[n]).convert("RGB"); k=I.size[0]/c["w"]; A=np.asarray(I).astype(float)
    M=np.array(K.etat(direction=deg)["QUEUE_DIRECTION"]); ap=lambda p: p@M[:3,:3].T+M[:3,3]; pt=lambda y,a,s: P(ap(np.stack([s*E.x_derive(y,a),y,a],1)))*k
    yy=np.linspace(Y0,Y1,W); L=pt(yy,E.bf_derive(yy),0*yy); H=int((hi-lo)*z); ys=lo+np.arange(H)/z; t=np.gradient(L,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; nn=np.stack([-t[:,1],t[:,0]],1); nn*=np.sign(nn[:,:1])
    G=ech(A,L[None,:,0]+ys[:,None]*nn[None,:,0],L[None,:,1]+ys[:,None]*nn[None,:,1]); im=Image.fromarray((255*(G/255)**g).clip(0,255).astype(np.uint8)); D=ImageDraw.Draw(im)
    def ligne(p,col):
        d=p[:,None]-L[None]; i=np.argmin((d**2).sum(-1),1); e=np.array([d[j,i[j]]@nn[i[j]] for j in range(len(p))]); D.line([(float(i[j]),float((e[j]-lo)*z)) for j in range(len(p)) if 0<i[j]<W-1],fill=col)
    yt=np.linspace(Y0-2,Y1+2,240)
    if trait:
        for s,col in ((1,(255,0,0)),(-1,(255,0,255))): ligne(pt(yt,E.bf_derive(yt),s),col)
        yb=yt[(yt>28.2)&(yt<55.7)]
        if len(yb)>2:
            for s,col in ((1,(255,255,0)),(-1,(0,255,255))): ligne(pt(yb,E.ligne_tab_dir(yb),s),col)
    for y in range(int(np.ceil(Y0)),int(Y1)+1): u=(y-Y0)/(Y1-Y0)*W; D.line([(u,0),(u,5 if y%10 else 16)],fill=(255,0,0)); (y%10==0) and D.text((u+3,5),str(y),fill=(0,120,0))
    D.text((4,H-14),"%s direction %g : en haut = a droite sur la photo inverse"%(n,deg),fill=(255,0,0)); R=np.array(c["R"]); y=.5*(Y0+Y1); print(n,"px/in %.1f"%(k*c["f"]/(R@(ap(np.array([[0,y,float(E.bf_derive(y))]]))[0]-np.array(c["pos"])))[2])); return im
if __name__=="__main__":
    from k94 import colle
    L=[bande("bl",-16.5,26,65,-30,30,7),bande("bl",-16.5,64,103.5,-30,30,7)]; colle(L)
