import os,sys,numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
T="H:/TBM 980/TBM 960/TBM projet tempo/refonte"; os.environ["RS_TRAVAIL"]=T+"/raccords/controle_livrees/travail"
sys.path.insert(0,T+"/livree/outils"); import avion as A, rendu as R
NEW=T+"/livree/sortie/Raystudio_N530VX/texture"; OLD=A.PROJET+"/texture.RAYSTUDIO_N530VX"
L=A.complet(modules=("TBM960_EMPENNAGE","TBM960_FUSELAGE"),garde=lambda m,n,ma,al: "CLIC" not in ma and "COLLISION" not in ma)
P=L.P.reshape(-1,3); xm=P[:,0].max(); tip=P[P[:,0]>xm-6]; t=np.array([xm-10,tip[:,1].mean(),tip[:,2].min()+8])
S=R.Scene(L,nom="m"); W,H=800,520
tri,u,v,d=S.lance(R.cam(tuple(t+np.array([25,30,-70])),tuple(t),.2),W,H); S.ferme()
cache={}
def tex(d_,n):
    if (d_,n) not in cache:
        p=d_+"/"+n
        if not os.path.exists(p): p=A.TEXTURES+"/"+n
        cache[(d_,n)]=np.asarray(Image.open(p).convert("RGB"))
    return cache[(d_,n)]
seen={}
for py in range(256,286):
    for px in range(283,300):
        k=tri[py,px]
        if k<0: continue
        g=L.groupes[L.g[k]]; w=np.array([1-u[py,px]-v[py,px],u[py,px],v[py,px]]); uv=w@L.UV[k]
        if not g["alb"]: seen.setdefault((g["noeud"],g["mat"],"-"),[]).append((0,0,0,0,0,0,0,*L.P[k].mean(0))); continue
        vals=[]
        for d_ in (OLD,NEW):
            a=tex(d_,g["alb"]); n=a.shape[0]; vals.append(a[int((uv[1]%1)*n)%n,int((uv[0]%1)*n)%n])
        c=tex(NEW,g["comp"]) if g["comp"] else None; met=0
        if c is not None: m=c.shape[0]; met=int(c[int((uv[1]%1)*m)%m,int((uv[0]%1)*m)%m][2])
        seen.setdefault((g["noeud"],g["mat"],g["alb"][7:-9]),[]).append((*vals[0],*vals[1],met,*L.P[k].mean(0)))
for k,l in sorted(seen.items(),key=lambda k:-len(k[1])):
    l=np.array(l,float); print(k,len(l),"avant",np.median(l[:,:3],0).astype(int),"apres",np.median(l[:,3:6],0).astype(int),"metal",int(np.median(l[:,6])),"x %.1f y %.1f a %.1f"%tuple(np.median(l[:,7:],0)))
