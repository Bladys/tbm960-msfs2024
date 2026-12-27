# k38.py : la fente de la profondeur au droit de la charniere du milieu : N14NX (par-dessous et devant), D-FBNV et RIAT (dessous)
import json,numpy as np
from sansblender import E
from PIL import Image, ImageDraw
J=json.load(open("cams.json"))["cameras"]; SRC={"nx":"aero25_833_960.jpg","ri":"riat19_orig.jpg","ds":"dfbnv_sep_orig.jpg","bl":"bl7c0508_orig.jpg","p2":"n2pd_4210_3840.jpg"}
def cam(n):
    c=J[n]; R=np.array(c["R"]); pos=np.array(c["pos"]); f=c["f"]; return (lambda P: (lambda X: np.array([c["w"]/2,c["h"]/2])+f*X[:,:2]/X[:,2:])((np.atleast_2d(P)-pos)@R.T)), c
def bande(n,x0,x1,u0,u1,s,cote=1,g=.55,off=(0,0)):
    """plan horizontal incliné tangent à la fente : abscisse x, ordonnée : distance à la lèvre vers l'arrière (a = lèvre - t), sur le dessous."""
    P,c=cam(n); I=Image.open("../../recherche/empennage/photos/"+SRC[n]).convert("RGB"); k=I.size[0]/c["w"]; A=np.asarray(I).astype(float); X=np.linspace(x0,x1,int((x1-x0)*s)); T=np.linspace(u0,u1,int((u1-u0)*s)); z=E.levre_bas(X); G=np.array([P(np.stack([cote*X,E.y_plan(X,z,-1),z-t],1)) for t in T])*k+np.array(off); u=G[...,0]; v=G[...,1]; i=np.clip(u.astype(int),0,I.size[0]-2); j=np.clip(v.astype(int),0,I.size[1]-2); a=(u-i)[...,None]; b=(v-j)[...,None]
    im=(A[j,i]*(1-a)+A[j,i+1]*a)*(1-b)+(A[j+1,i]*(1-a)+A[j+1,i+1]*a)*b; im=255*(im/255)**g; m=Image.fromarray(im.clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(m)
    for t in range(int(np.ceil(x0)),int(x1)+1): d.line([((t-x0)*s,0),((t-x0)*s,6 if t%5 else 14)],fill=(255,0,0)); (t%5==0) and d.text(((t-x0)*s+2,8),n+" "+str(t),fill=(255,0,0))
    for t in range(int(np.ceil(u0)),int(u1)+1): d.line([(0,(t-u0)*s),(6 if t else 16,(t-u0)*s)],fill=(0,255,0),width=2)
    return m
if __name__=="__main__":
    L=[bande("nx",34,56,-2,3,86,1),bande("ri",34,56,-2,3,86,1),bande("ri",34,56,-2,3,86,-1),bande("ds",34,56,-2,3,86,-1)]
    o=Image.new("RGB",(1900,sum(i.height+6 for i in L))); y=0
    for i in L: o.paste(i,(0,y)); y+=i.height+6
    o.save("ref/q4.jpg",quality=90); print(o.size)
