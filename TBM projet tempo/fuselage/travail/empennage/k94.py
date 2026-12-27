# k94.py : bandes redressées le long du bord de fuite de la profondeur : k94.py photo,deg,cote,X0,X1,haut,bas[,z] … ; lignes du modèle : bord de fuite dessus (magenta), dessous (rouge), ligne du tab dessus (cyan) et dessous (jaune)
import numpy as np,sys
from k91 import *
from k39 import ech
def bande(n,deg,cote,X0,X1,lo,hi,z=7,W=1840,g=.8,trait=True,IM=None):
    P,c=cam(n); I=IM or Image.open("../../recherche/empennage/photos/"+SRC[n]).convert("RGB"); k=I.size[0]/c["w"]; A=np.asarray(I).astype(float)
    M=np.array(K.etat(profondeur=deg)["QUEUE_PROFONDEUR_"+("G" if cote>0 else "D")]); ap=lambda p: (p*np.array([cote,1,1]))@M[:3,:3].T+M[:3,3]
    pt=lambda x,a,s: P(ap(np.stack([x,E.y_plan(x,a,s),a],1)))*k
    xx=np.linspace(X0,X1,W); L=pt(xx,E.bf_plan(xx),1); H=int((hi-lo)*z); ys=lo+np.arange(H)/z; t=np.gradient(L,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; nn=np.stack([-t[:,1],t[:,0]],1); nn*=np.sign(nn[:,1:2])
    G=ech(A,L[None,:,0]+ys[:,None]*nn[None,:,0],L[None,:,1]+ys[:,None]*nn[None,:,1]); im=Image.fromarray((255*(G/255)**g).clip(0,255).astype(np.uint8)); D=ImageDraw.Draw(im)
    def ligne(p,col):      # chaque point du modèle ramené en (abscisse, écart normal)
        d=p[:,None]-L[None]; i=np.argmin((d**2).sum(-1),1); e=np.array([d[j,i[j]]@nn[i[j]] for j in range(len(p))]); q=[(float(i[j]),float((e[j]-lo)*z)) for j in range(len(p)) if 0<i[j]<W-1]; D.line(q,fill=col)
    xt=np.linspace(X0-3,X1+3,240)
    if trait:
        for f,s,col in ((E.bf_plan,1,(255,0,255)),(E.bf_plan,-1,(255,0,0)),(E.ligne_tab_prof,1,(0,255,255)),(E.ligne_tab_prof,-1,(255,255,0))): ligne(pt(xt,f(xt),s),col)
    for x in range(int(np.ceil(X0)),int(X1)+1): u=(x-X0)/(X1-X0)*W; D.line([(u,0),(u,5 if x%10 else 16)],fill=(255,0,0)); (x%10==0) and D.text((u+3,5),str(x),fill=(0,120,0))
    D.text((4,H-14),"%s %g cote %d"%(n,deg,cote),fill=(255,0,0)); R=np.array(c["R"]); x=.5*(X0+X1); print(n,"px/in au milieu %.1f"%(k*c["f"]/(R@(ap(np.array([[x,float(E.y_plan(x,float(E.bf_plan(x)),1)),float(E.bf_plan(x))]]))[0]-np.array(c["pos"])))[2])); return im
def colle(L,f="ref/q5.jpg"):
    o=Image.new("RGB",(max(i.width for i in L),sum(i.height+6 for i in L))); y=0
    for i in L: o.paste(i,(0,y)); y+=i.height+6
    o.save(f,quality=92); print(o.size)
if __name__=="__main__":
    L=[]
    for a in sys.argv[1:]: v=a.split(","); L.append(bande(v[0],*(float(t) for t in v[1:3]),*(float(t) for t in v[3:7]),z=float(v[7]) if len(v)>7 else 7))
    colle(L)
