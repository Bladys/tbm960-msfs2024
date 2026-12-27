import sys; sys.path.insert(0,'mesure_sol')
import numpy as np, vue, cam
from mesures import *
from PIL import Image, ImageDraw
W,H=1645,721; J=vue.lit('essai_2312/p1_cable.png'); p=np.load('mesure_sol/p1_cam1.npy')
D=vue.Decor(taille=1024); D.ajoute('TBM960_GROUPE_PARC',0,{'GPU_APPROCHE':0,'GPU_CABLE':99},seulement=('CABLE','CABLE_FIXE','CHAINE_CABLE','FICHE')); V=Vue(D,p,W,H,J)
# guides releves a l'oeil sur l'agrandissement (pixels), puis bord cherche a +-2 px perpendiculairement
def poly(P,pas=1.0):
    P=np.array(P,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; s=np.arange(0,d[-1],pas); Q=np.stack([np.interp(s,d,P[:,0]),np.interp(s,d,P[:,1])],1); T=np.stack([np.interp(s+1.5,d,P[:,0])-np.interp(s-1.5,d,P[:,0]),np.interp(s+1.5,d,P[:,1])-np.interp(s-1.5,d,P[:,1])],1); T/=np.hypot(*T.T)[:,None]; return Q,T
G={'brin gauche, bord gauche':([(640,327.3),(660,330.2),(680,333.6),(700,337.4),(712,341),(722,344.4),(730,348.2),(735,351.2),(738.6,355),(741.2,359),(742.6,363),(743.1,367.5),(742.2,371.5)],-1),
   'brin gauche, bord droit':([(746.6,351.2),(750,354.6),(752.2,358),(753,362),(752.8,366),(751.8,369.5)],+1),
   'brin droit, bord gauche':([(751.4,350.4),(755,354),(757.6,358),(759.4,362),(760.6,366)],-1),
   'brin droit, bord droit':([(760.8,348.4),(764,352),(766.4,355.6),(767.3,360),(767.4,364)],+1)}
k=8; im=Image.fromarray((np.clip(J,0,1)**.55*255).astype(np.uint8)).crop((630,315,780,385)).resize((150*k,70*k),Image.LANCZOS); dr=ImageDraw.Draw(im); R={}
for nom,(P,s) in G.items():
    Q,T=poly(P); res=[]
    for (u,v),t in zip(Q,T):
        n=np.array([-t[1],t[0]])*(1 if s<0 else -1)      # normale vers l'exterieur du brin (gauche/bas pour -1, droite pour +1)
        if (s<0 and n[0]>0 and abs(n[0])>abs(n[1])) or (s>0 and n[0]<0): n=-n
        if s<0 and abs(n[1])>=abs(n[0]) and n[1]<0: n=-n
        x,y,f,z=V.bord(u,v,n,demi=2.2,larg=1.0,sig=.4); q,nn=V.point(x-n[0]*.3,y-n[1]*.3); dr.ellipse(((x-630)*k-2,(y-315)*k-2,(x-630)*k+2,(y-315)*k+2),outline=(255,0,255))
        if q is None: continue
        res.append((x,y,*q,f,z))
    res=np.array(res); R[nom]=res; print(nom)
    for l in res[::3]: print('   u %.1f v %.1f  x %.2f y %.3f a %.2f  force %.3f'%(l[0],l[1],l[2],l[3],l[4],l[5]))
im.save('mesure_sol/crops/p1_bords.png'); np.save('mesure_sol/p1_cable_bords.npy',R,allow_pickle=True)
