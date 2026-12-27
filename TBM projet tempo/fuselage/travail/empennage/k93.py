# k93.py : N14NX : bandes verticales redressées le long de la profondeur (abscisse x, ordonnée px natifs sous la lèvre du modèle)
import numpy as np,sys
from k91 import *
from k39 import ech
deg=float(sys.argv[1]) if len(sys.argv)>1 else -10.
n=sys.argv[2] if len(sys.argv)>2 else "nx"; X0,X1=(float(v) for v in (sys.argv[3] if len(sys.argv)>3 else "14,95").split(",")); lo,hi=(int(v) for v in (sys.argv[4] if len(sys.argv)>4 else "-30,110").split(","))
P,c=cam(n); I=Image.open("../../recherche/empennage/photos/"+SRC[n]).convert("RGB"); k=I.size[0]/c["w"]; A=np.asarray(I).astype(float)
M=np.array(K.etat(profondeur=deg)["QUEUE_PROFONDEUR_G"]); ap=lambda p: p@M[:3,:3].T+M[:3,3]
W=1840; xx=np.linspace(X0,X1,W); a=E.levre_bas(xx); L=P(np.stack([xx,E.y_plan(xx,a,-1),a],1))*k; z=7; H=(hi-lo)*z
ys=lo+np.arange(H)/z; G=ech(A,np.broadcast_to(L[None,:,0],(H,W)),L[None,:,1]+ys[:,None]); im=Image.fromarray((255*(G/255)**.75).clip(0,255).astype(np.uint8)); D=ImageDraw.Draw(im)
def ligne(p,col):
    u,v=p[:,0]*k,p[:,1]*k; q=np.interp(u,L[:,0][np.argsort(L[:,0])],L[:,1][np.argsort(L[:,0])]); xr=np.interp(u,L[:,0][np.argsort(L[:,0])],xx[np.argsort(L[:,0])]); D.line([(float((r-X0)/(X1-X0)*W),float((s-t-lo)*z)) for r,s,t in zip(xr,v,q)],fill=col)
xt=np.linspace(X0,X1+4,200)
for f,s,col in ((E.bf_plan,-1,(255,0,0)),(E.bf_plan,1,(255,0,255)),(lambda x:E.ligne_tab_prof(x),-1,(255,255,0)),(E.axe_prof,-1,(0,255,0))):
    a=f(xt); ligne(P(ap(np.stack([xt,E.y_plan(xt,a,s),a],1))),col)
D.line([(0,-lo*z),(W,-lo*z)],fill=(255,255,255))
for x in range(int(X0)+1,int(X1)+1): D.line([((x-X0)/(X1-X0)*W,0),((x-X0)/(X1-X0)*W,6 if x%10 else 18)],fill=(255,0,0)); (x%10==0) and D.text(((x-X0)/(X1-X0)*W+3,8),str(x),fill=(0,120,0))
im.save("ref/q5.jpg",quality=92); print(im.size)
