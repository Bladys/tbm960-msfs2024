# carte des pieces vues en premier : carte.py <image> ox,oy,oz tx,ty,tz champ x0,y0,x1,y1 (pixels sur 1200x680) facteur
import sys,numpy as np; sys.path.insert(0,"refonte/avion/src"); import gltf_np as G
from PIL import Image
S=sys.argv[1]; o=np.array(eval(sys.argv[2])); c=np.array(eval(sys.argv[3])); fov=float(sys.argv[4]); x0,y0,x1,y1=eval(sys.argv[5]); K=float(sys.argv[6]); P=(sys.argv[7] if len(sys.argv)>7 else "cockpit_d/integration/final/projet/model")+"/TBM960_%s_LOD0.gltf"
f=c-o; f/=np.linalg.norm(f); r=np.cross([0,1,0],f)*-1; r/=np.linalg.norm(r); h=np.cross(r,f); X,Y=np.meshgrid(np.arange(x0,x1,1/K),np.arange(y0,y1,1/K)); D=f+r*((X[...,None]/1200*2-1)*fov)+h*((1-Y[...,None]/680*2)*fov*680/1200); R=D.reshape(-1,3)
V,N=[],[]
for m in ("FUSELAGE","PORTES","CABINE","COCKPIT"):
    for n,k,mat,X_,I in G.Modele(P%m).morceaux():
        if n.startswith("TBM960_COL") or "COLLISION" in n or "OCCULT" in n or "invisible" in str(mat.get("extensions","")): continue
        V.append(X_[I]); N+=[m[:3]+":"+n+"/"+mat["name"].replace("TBM960_","")]*len(I)
V=np.vstack(V); N=np.array(N); q=V-o; z=q@f; ok=(z>.02).all(1); zz=np.maximum(z,1e-6); u=((q@r)/zz/fov+1)*600; w=(1-(q@h)/zz/fov*1200/680)*340
NR=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]); dev=(NR*(V[:,0]-o)).sum(1)<0; g=ok&dev&(u.max(1)>x0)&(u.min(1)<x1)&(w.max(1)>y0)&(w.min(1)<y1); V,N,u,w,z=V[g],N[g],u[g],w[g],z[g]; H,L=X.shape; Zb=np.full((H,L),9.); Id=np.full((H,L),-1)
for i in range(len(V)):
    a0,a1=max(0,int((u[i].min()-x0)*K)),min(L,int((u[i].max()-x0)*K)+2); b0,b1=max(0,int((w[i].min()-y0)*K)),min(H,int((w[i].max()-y0)*K)+2)
    if a0>=a1 or b0>=b1: continue
    xx,yy=X[b0:b1,a0:a1],Y[b0:b1,a0:a1]; (p0,p1,p2),(s0,s1,s2)=u[i],w[i]; d=(p1-p0)*(s2-s0)-(p2-p0)*(s1-s0)
    if abs(d)<1e-9: continue
    A=((xx-p0)*(s2-s0)-(p2-p0)*(yy-s0))/d; B=((p1-p0)*(yy-s0)-(xx-p0)*(s1-s0))/d; m=(A>=0)&(B>=0)&(A+B<=1); iz=1/((1-A-B)/z[i,0]+A/z[i,1]+B/z[i,2]+1e-12); m&=iz<Zb[b0:b1,a0:a1]; Zb[b0:b1,a0:a1][m]=iz[m]; Id[b0:b1,a0:a1][m]=i
noms=sorted({N[i] for i in np.unique(Id) if i>=0}); C=np.zeros((H,L,3),np.uint8); PAL=[(200,180,150),(90,60,40),(230,60,60),(60,160,230),(80,200,90),(240,200,40),(180,80,220),(20,20,20),(255,140,0),(0,220,220),(130,130,130),(255,170,200)]
for k,n in enumerate(noms):
    m=(Id>=0)&(N[np.maximum(Id,0)]==n); C[m]=PAL[k%12]; yy,xx=np.nonzero(m); print(PAL[k%12],n,int(m.sum()),"prof %.3f"%np.median(Zb[m]))
C[Id<0]=(255,0,255); print("rien (magenta)",int((Id<0).sum())); Image.fromarray(C).resize((min(1400,L*2),min(1400,L*2)*H//L),0).save(S)
np.savez(S[:-4]+".npz",Id=Id,Z=Zb,D=D,o=o)
