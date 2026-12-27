# avance en a (in) a donner au bord d'attaque et au bord de fuite du winglet pour rejoindre deux photos calees : F-HAHF 651 et F-HEGM (retournee)
import sys, io, contextlib, math
src=open(sys.argv[2]+"/cinq.py",encoding="utf-8").read(); src=src[:src.rindex('if __name__')]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
import numpy as np
from PIL import Image
from scipy.spatial.transform import Rotation as Ro
from scipy.ndimage import map_coordinates, gaussian_filter
E=sys.argv[2]; p=np.load(E+"/hegm.npy"); J=__import__("json").load(open(E+"/photos_saumon.json",encoding="utf-8"))["cameras"]
def cam_(c):
    R,P,f,W,H=np.array(c["R"]),np.array(c["pos"]),c["f"],c["w"],c["h"]; return lambda X: (np.c_[W/2+f*(((X-P)@R.T)[:,0]/((X-P)@R.T)[:,2]), H/2+f*(((X-P)@R.T)[:,1]/((X-P)@R.T)[:,2])], f/((X-P)@R.T)[:,2])
for photo,cle,L,sig in ((sys.argv[3],"hegm",75,1.5),(sys.argv[4],"hahf651",14,.7)):
    cam=cam_(J[cle]); im=np.asarray(Image.open(photo).convert("RGB"),float); G=np.stack([gaussian_filter(im[...,k],sig) for k in range(3)],-1); print("=====",cle)
    def bord(c,n):
        t=np.arange(-L,L+.05,.25); P=c[None]+t[:,None]*n[None]; s=np.stack([map_coordinates(G[...,k],[P[:,1],P[:,0]],order=1) for k in range(3)],1); return t,np.linalg.norm(np.gradient(s,axis=0),axis=1)
    for nom,Q,vs in (("BA",np.arange(249.5,265.6,1.0),np.linspace(-2.5,2.5,101)),("BF",np.arange(249.5,265.6,1.0),None)):
        pr=[]
        for q in Q:
            v=vs if vs is not None else np.array([float(np.ravel(S._long(np.array([q]))[1])[0]),-float(np.ravel(S._long(np.array([q]))[0])[0])]); X=pt(np.full(len(v),q),v); pr.append((X,)+cam(X))
        mid=np.array([u.mean(0) for _,u,_ in pr]); d=np.gradient(mid,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); n=np.stack([d[:,1],-d[:,0]],1); n=np.where((n[:,0:1]<0)==(nom=="BA"),n,-n)
        for q,(X,u,z),m in zip(Q,pr,n):
            i=int(np.argmax(u@m)); c=u[i]; k=(cam(X[i:i+1]+[0,0,1.0])[0][0]-c)@m/z[i]; t,g=bord(c,m); j=[j for j in range(1,len(t)-1) if g[j]>g[j-1] and g[j]>=g[j+1] and g[j]>.22*g.max()]
            print(nom,q,c.round(0).tolist(),"k %.2f"%k,"  avance a donner (in) :",[(round(float(t[a]/z[i]/k),2),round(float(g[a]),1)) for a in j][:8])
