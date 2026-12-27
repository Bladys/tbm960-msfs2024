"""N2PD (EBACE 2018 BL7C0504) : bas des faces d'extremite des deux cales avant, redresse en mm -> la face posee au sol est-elle nervuree ?"""
import numpy as np, json, sys, io, contextlib
sys.path.insert(0,sys.path[0])
from pose_e18 import coupe,proj
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates
with contextlib.redirect_stdout(io.StringIO()): import mesure_e18 as M
V=sys.path[0]+"/.."; p=json.load(open(sys.path[0]+"/pose_e18.json")); mm=25.4
im=Image.open(V+"/commons/TBM930_N2PD_EBACE2018_BL7C0504_5677.jpg").convert("RGB"); W,H=im.size
def redresse(nom,G,D,disque,x0,x1,y0,y1,k,out,gam=1.9):
    with contextlib.redirect_stdout(io.StringIO()): g,u,n,_=M.bloc(nom,G,D,{},disque)
    xs=np.arange(x0,x1,1/k); ys=np.arange(y1,y0,-1/k); X,Y=np.meshgrid(xs,ys)
    P=g[None,None,:]+(X/mm)[...,None]*u+np.array([0,1,0])*(Y/mm)[...,None]-np.array([0,g[1],0])
    q=np.array(proj(p,P.reshape(-1,3))).reshape(X.shape+(2,)); l,t=int(q[...,0].min())-3,int(q[...,1].min())-3; r,b=int(q[...,0].max())+4,int(q[...,1].max())+4
    a=np.asarray(im.crop((l,t,r,b))).astype(float); o=np.stack([map_coordinates(a[...,c],[q[...,1]-t,q[...,0]-l],order=1) for c in range(3)],-1)
    o8=(255*(np.clip(o,0,255)/255)**(1/gam)).astype(np.uint8); I=Image.fromarray(o8); d=ImageDraw.Draw(I)
    for z in range(int(np.ceil(x0/10)*10),int(x1)+1,10): d.line([((z-x0)*k,0),((z-x0)*k,6 if z%50 else 14)],fill=(255,255,0)); d.text(((z-x0)*k+2,8),str(z),fill=(255,255,0))
    for z in range(int(np.ceil(y0/5)*5),int(y1)+1,5): d.line([(0,(y1-z)*k),(8,(y1-z)*k)],fill=(0,255,255)); d.text((10,(y1-z)*k-6),str(z),fill=(0,255,255))
    I.save(out); gris=o@np.array([.299,.587,.114]); return xs,ys,gris
for nom,G,D,disque,out in (("ar",(4303,2676.0),(4372,2681.3),M.arD,"L_E18_nez_ar_base_mm.png"),("av",(4537,2699.8),(4609,2704.5),M.avD,"L_E18_nez_av_base_mm.png")):
    xs,ys,g=redresse(nom,G,D,disque,-25,165,-6,22,10,V+"/crops/"+out); print(nom)
    for h in (5,4,3,2,1,0):
        i=np.argmin(abs(ys-h)); s=np.arange(-20,162,4); print("  h=%d mm"%h," ".join("%d:%d"%(z,np.interp(z,xs,g[i])) for z in s))
    # profil moyen entre 1 et 5 mm et minima
    m=g[(ys>1)&(ys<5)].mean(0); from scipy.signal import find_peaks
    f=np.convolve(m,np.ones(15)/15,"same"); c,_=find_peaks(-f,prominence=1.5,distance=50); print("  minima (mm)",xs[c].round(1).tolist(),"valeurs",f[c].round(0).tolist())
