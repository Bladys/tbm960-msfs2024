# k91.py : gros plans du bord de fuite de la profondeur sur chaque photo calée : k91.py vue x,x,… [w h zoom] ; traits = bord haut et bas du modèle
import sys,numpy as np
from PIL import Image, ImageDraw
from sansblender import E
from k39 import cam,SRC
import mouvement_fus as K
ET=dict(bl=-9.3,p2=-10,nx=-10,ri=0,ds=0)
def tuile(n,x,w=60,h=44,z=7.8,cote=1,deg=None,g=1.0,trait=True):
    P,c=cam(n); im=Image.open("../../recherche/empennage/photos/"+SRC[n]).convert("RGB"); k=im.size[0]/c["w"]; d=ET[n] if deg is None else deg
    M=np.array(K.etat(profondeur=float(d))["QUEUE_PROFONDEUR_"+("G" if cote>0 else "D")]); ap=lambda p: (p*np.array([cote,1,1]))@M[:3,:3].T+M[:3,3]
    xx=np.linspace(x-4,x+4,17); a=E.bf_plan(xx); L=[P(ap(np.stack([xx,E.y_plan(xx,a,s),a],1)))*k for s in (1,-1)]; q=L[0][8]
    x0,y0=int(q[0]-w/2),int(q[1]-h/2); b=im.crop((x0,y0,x0+w,y0+h)).resize((int(w*z),int(h*z)),Image.LANCZOS)
    if g!=1: b=b.point(lambda v: int(255*(v/255)**g))
    D=ImageDraw.Draw(b)
    if trait:
        for l in L: D.line([((p[0]-x0)*z,(p[1]-y0)*z) for p in l],fill=(255,0,0))
    D.text((4,4),"%s x=%g"%(n,cote*x),fill=(0,160,0)); return b
def planche(T,n=4,f="ref/q5.jpg"):
    w=max(t.width for t in T)+4; h=max(t.height for t in T)+4; o=Image.new("RGB",(n*w,((len(T)+n-1)//n)*h))
    for i,t in enumerate(T): o.paste(t,((i%n)*w,(i//n)*h))
    o.save(f,quality=92); print(o.size)
if __name__=="__main__":
    T=[]
    for n in ("p2","nx","ri","ds"):
        for x in (88,72,50,20): T.append(tuile(n,x,trait=(x!=72)))
    planche(T)
