# apercu.py : garniture + accoudoir neufs, camera de p14, a cote de la photo (rapide, sans Blender) ; argument "libre" : vue de face
import sys, numpy as np; V=sys.argv[1:] ; sys.argv=["x"]; sys.path[:0]=["refonte/retours_copie8/porte"]
from PIL import Image
def rot(r): t=np.linalg.norm(r)+1e-12; k=r/t; X=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*X+(1-np.cos(t))*X@X
d=np.load("refonte/retours_copie8/porte/essai.npz"); L=[(d["V"+n],d["N"+n],d["F"+n],d["T"+n]) for n in "ag"]
def rend(R,o,f,cx,cy,box,E,so):
    W,H=int((box[2]-box[0])*E),int((box[3]-box[1])*E); Z=np.full((H,W),1e9); C=np.zeros((H,W,3))+.35; so=np.array(so)/np.linalg.norm(so)
    for P,N,F,T in L:
        c=(P-o)@R.T; u=np.c_[(f*c[:,0]/c[:,2]+cx-box[0])*E,(f*c[:,1]/c[:,2]+cy-box[1])*E]; g=np.r_[F[:,[0,1,2]],F[F[:,3]>=0][:,[0,2,3]]]; tt=np.r_[T,T[F[:,3]>=0]]
        for t,m in zip(g,tt):
            a=u[t]; w=c[t,2]; x0,y0=np.maximum(np.floor(a.min(0)).astype(int),0); x1,y1=np.minimum(np.ceil(a.max(0)).astype(int)+1,[W,H]); ar=(a[1,0]-a[0,0])*(a[2,1]-a[0,1])-(a[1,1]-a[0,1])*(a[2,0]-a[0,0])
            if x1<=x0 or y1<=y0 or ar==0: continue
            nf=np.cross(P[t[1]]-P[t[0]],P[t[2]]-P[t[0]])
            if nf@(P[t[0]]-o)>0: continue
            X,Y=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5); l1=((X-a[0,0])*(a[2,1]-a[0,1])-(Y-a[0,1])*(a[2,0]-a[0,0]))/ar; l2=((a[1,0]-a[0,0])*(Y-a[0,1])-(a[1,1]-a[0,1])*(X-a[0,0]))/ar; l0=1-l1-l2; k=(l0>=-1e-6)&(l1>=-1e-6)&(l2>=-1e-6)
            if not k.any(): continue
            z=l0*w[0]+l1*w[1]+l2*w[2]; k&=z<Z[y0:y1,x0:x1]
            if not k.any(): continue
            n=l0[...,None]*N[t[0]]+l1[...,None]*N[t[1]]+l2[...,None]*N[t[2]]; n/=np.linalg.norm(n,axis=2,keepdims=True)+1e-9; al=dict(noir_mat=(.03,.03,.03),z_moule_paroi=(.42,.36,.30)).get(str(m),(.72,.64,.54)); s=.42+.58*np.clip(n@so,0,1)+.1*n[...,1]
            Z[y0:y1,x0:x1][k]=z[k]; C[y0:y1,x0:x1][k]=(np.array(al)*s[...,None])[k]
    return Image.fromarray((np.clip(C,0,1)**.8*255).astype(np.uint8))
w=np.load("refonte/retours_copie8/porte/cale3_0.npy"); w2=np.load("refonte/retours_copie8/porte/cale964_0.npy"); P1=Image.open("refonte/retours_copie8/photos/p14.jpg").convert("RGB"); P2=Image.open("refonte/porte6/refs/04_n964bl_face_interieure_entiere.jpg").convert("RGB")
def paire(w,ph,B,E): a=rend(rot(w[:3]),w[3:6],w[6],w[7],w[8],B,E,(-.6,.65,-.45)); return [ph.crop(B).resize(a.size,Image.LANCZOS),a]
if "zoom" in V: I=paire(w,P1,(60,1800,330,2060),1.9)+paire(w,P1,(540,1380,820,1680),1.8)
else: I=paire(w,P1,(60,1330,860,2230),1.0)+paire(w2,P2,(440,340,1330,1350),.9)
h=max(i.height for i in I); o=Image.new("RGB",(sum(i.width for i in I)+18,h)); x=0
for i in I: o.paste(i,(x,0)); x+=i.width+6
o.thumbnail((2000,2000)); o.save("refonte/retours_copie8/porte/apercu%s.jpg"%("_zoom" if "zoom" in V else ""),quality=88); print(o.size)
