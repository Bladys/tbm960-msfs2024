# k39.py : fente de la profondeur redressée le long de la lèvre du modèle : photo au-dessus, rendu au-dessous (ri_dess, ds_plan, nx…)
import json,numpy as np,sys
from sansblender import E
from PIL import Image, ImageDraw
JJ=json.load(open("cams.json")); J=JJ["cameras"]; VU=JJ["vues"]; SRC={"nx":"aero25_833_960.jpg","ri":"riat19_orig.jpg","ds":"dfbnv_sep_orig.jpg","bl":"bl7c0508_orig.jpg","p2":"n2pd_4210_3840.jpg"}
def cam(n):
    c=J[n]; R=np.array(c["R"]); pos=np.array(c["pos"]); f=c["f"]; return (lambda P: (lambda X: np.array([c["w"]/2,c["h"]/2])+f*X[:,:2]/X[:,2:])((np.atleast_2d(P)-pos)@R.T)), c
def ech(A,u,v):
    i=np.clip(np.floor(u).astype(int),0,A.shape[1]-2); j=np.clip(np.floor(v).astype(int),0,A.shape[0]-2); a=np.clip(u-i,0,1)[...,None]; b=np.clip(v-j,0,1)[...,None]; return (A[j,i]*(1-a)+A[j,i+1]*a)*(1-b)+(A[j+1,i]*(1-a)+A[j+1,i+1]*a)*b
def bande(vue,x0,x1,u0,u1,s,cote=1,g=.55,ref=None):
    n=VU[vue]["photo"] if "photo" in VU[vue] else vue[:2]; P,c=cam(n); I=Image.open("../../recherche/empennage/photos/"+SRC[n]).convert("RGB"); k=I.size[0]/c["w"]; X=np.linspace(x0,x1,int((x1-x0)*s)); T=np.linspace(u0,u1,int((u1-u0)*s)); z=(ref or E.levre_bas)(X); G=np.array([P(np.stack([cote*X,E.y_plan(X,z,-1),z-t],1)) for t in T]); A=np.asarray(I).astype(float); p=ech(A,G[...,0]*k,G[...,1]*k); q=VU[vue]; r=Image.open("vues/r_%s.png"%vue).convert("RGB"); B=np.asarray(r).astype(float); m=ech(B,(G[...,0]-q["x0"])*r.size[0]/q["w"],(G[...,1]-q["y0"])*r.size[1]/q["h"]); L=[]
    for im,gg,t0 in ((p,g,"photo"),(m,1.0,"rendu")):
        im=Image.fromarray((255*(im/255)**gg).clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(im)
        for t in range(int(np.ceil(x0)),int(x1)+1): d.line([((t-x0)*s,0),((t-x0)*s,5 if t%5 else 12)],fill=(255,0,0)); (t%5==0) and d.text(((t-x0)*s+2,6),"%d"%t,fill=(255,0,0))
        for t in range(int(np.ceil(u0)),int(u1)+1): d.line([(0,(t-u0)*s),(8 if t else 24,(t-u0)*s)],fill=(0,255,0),width=2)
        d.text((30,20),"%s %s cote %d"%(vue,t0,cote),fill=(255,255,0)); L.append(im)
    return L
if __name__=="__main__":
    L=[]
    for a in sys.argv[1:]: v,x0,x1,c=a.split(","); L+=bande(v,float(x0),float(x1),-2.2,3.2,1900/(float(x1)-float(x0)),int(c))
    o=Image.new("RGB",(1900,sum(i.height+4 for i in L))); y=0
    for i in L: o.paste(i,(0,y)); y+=i.height+4
    o.save("ref/q4.jpg",quality=90); print(o.size)
