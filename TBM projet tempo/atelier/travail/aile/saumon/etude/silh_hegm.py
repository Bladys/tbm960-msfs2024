# ecart de silhouette du winglet entre le modele (surface du module) et F-HEGM (retournee), le long du bord d'attaque, de la crete et du bord de fuite
import sys, io, contextlib, math
src=open(sys.argv[2]+"/cinq.py",encoding="utf-8").read(); src=src[:src.rindex('if __name__')]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
import numpy as np
from PIL import Image
from scipy.spatial.transform import Rotation as Ro
from scipy.ndimage import map_coordinates, gaussian_filter
p=np.load(sys.argv[2]+"/hegm.npy"); W,H=6720,4480
def cam(X): R=Ro.from_rotvec(p[3:6]).as_matrix(); q=(X-p[:3])@R.T; f=math.exp(p[6]); return np.c_[W/2+f*q[:,0]/q[:,2], H/2+f*q[:,1]/q[:,2]], f/q[:,2]
im=np.asarray(Image.open(sys.argv[3]).convert("RGB"),float); G=np.stack([gaussian_filter(im[...,k],1.5) for k in range(3)],-1)
def bord(c,n,L=75):
    t=np.arange(-L,L+.5,.5); P=c[None]+t[:,None]*n[None]; s=np.stack([map_coordinates(G[...,k],[P[:,1],P[:,0]],order=1) for k in range(3)],1); g=np.linalg.norm(np.gradient(s,axis=0),axis=1); return t,g
out=[]
for nom,Q,vs in (("BA",np.arange(247,265.6,.75),np.linspace(-2.5,2.5,101)),("BF",np.arange(249,265.6,1.0),None)):
    pr=[]
    for q in Q:
        if vs is None: v=np.array([float(np.ravel(S._long(np.array([q]))[1])[0])]); u,z=cam(pt(np.full(1,q),v)); pr.append((u,z))
        else: u,z=cam(pt(np.full(len(vs),q),vs)); pr.append((u,z))
    mid=np.array([u.mean(0) for u,_ in pr]); d=np.gradient(mid,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); n=np.stack([d[:,1],-d[:,0]],1); n=np.where((n[:,0:1]<0)==(nom=="BA"),n,-n)      # vers l'exterieur : a gauche pour le bord d'attaque
    for q,(u,z),m in zip(Q,pr,n):
        i=int(np.argmax(u@m)); c=u[i]; t,g=bord(c,m); k=[j for j in range(1,len(t)-1) if g[j]>g[j-1] and g[j]>=g[j+1] and g[j]>.18*g.max()]; out.append((nom,q,c.round(0).tolist(),round(float(z[i]),1),[(round(float(t[j]/z[i]),2),round(float(g[j]),1)) for j in k][:9]))
for o in out: print(*o)
