import sys; sys.path.insert(0,'mesure_sol')
import numpy as np, vue, cam
from mesures import *
from PIL import Image, ImageDraw
W,H=1645,721; J=vue.lit('essai_2312/p1_cable.png'); p=np.load('mesure_sol/p1_cam1.npy')
D=vue.Decor(taille=1024); D.ajoute('TBM960_GROUPE_PARC',0,{'GPU_APPROCHE':0,'GPU_CABLE':99},seulement=('CABLE','CABLE_FIXE','CHAINE_CABLE','FICHE')); V=Vue(D,p,W,H,J); P=D.points(V.X,V.q); m=V.X[...,0]>=0
k=5; im=Image.fromarray((np.clip(J,0,1)**.6*255).astype(np.uint8)).resize((W*k,H*k),Image.LANCZOS); dr=ImageDraw.Draw(im); res=[]
for u in np.arange(200,738,3):
    col=np.where(m[:400,u])[0]
    if not len(col): continue
    vb=col.max()+1-V.dq[1]        # silhouette basse du modele
    # pente locale
    c1=np.where(m[:400,max(0,u-6)])[0]; c2=np.where(m[:400,min(W-1,u+6)])[0]
    if not len(c1) or not len(c2): continue
    pe=(c2.max()-c1.max())/12; n=np.array([-pe,1.]); n/=np.hypot(*n); x,y,f,z=V.bord(u+.5,vb-1.5,n,demi=5,larg=2.0,sig=.5)
    vm=vb-1.5+z      # approx
    Q,nn=V.point(x-n[0]*.35,y-n[1]*.35); S=P[col.max(),u]
    # hauteur de recouvrement : ecart en pixels entre silhouette du modele et bord vu
    if Q is None: continue
    res.append((u+.5,vb,y,z-1.5*n[1]*0,f,*Q,*S)); dr.ellipse((x*k-2,y*k-2,x*k+2,y*k+2),outline=(255,0,255))
res=np.array(res); np.save('mesure_sol/p1_cable_bas.npy',res); im.crop((200*k,300*k,480*k,365*k)).save('mesure_sol/crops/p1_cb1.png'); im.crop((470*k,300*k,760*k,375*k)).save('mesure_sol/crops/p1_cb2.png')
print('  u    silhouette  bord vu  force |  point 3D au bord vu (x, y, a)   ecart au sol prevu | point le plus bas visible du modele')
for l in res[::6]: print('%6.1f %8.2f %8.2f %6.3f | %7.2f %7.3f %7.2f  %6.3f | %7.2f %7.3f %7.2f'%(l[0],l[1],l[2],l[4],l[5],l[6],l[7],l[6]-SOL(l[7]),l[8],l[9],l[10]))
