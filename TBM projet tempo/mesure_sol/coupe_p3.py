import sys; sys.path.insert(0,'mesure_sol')
import numpy as np, vue, cam
from mesures import *
from avion import avion
from PIL import Image, ImageDraw
W,H=1085,1082; J=vue.lit('essai_2312/p3_cale.png'); p=np.load('mesure_sol/p3_cam1.npy'); t=float(np.load('mesure_sol/p3_t.npy'))
D=avion(vue.Decor(taille=1024),train=t,chariot=False,moteur=False,cales=True,helice=False,ailes=False,principal=False,fuselage=False); V=Vue(D,p,W,H,J)
k=5; im=Image.fromarray((np.clip(J,0,1)**.6*255).astype(np.uint8)).resize((W*k,H*k),Image.LANCZOS); dr=ImageDraw.Draw(im); res=[]
# face proche de la cale arriere, coupee par le sol ; de (727,739.5) a (864,717)
g=np.array([(728,739.8),(760,736.0),(790,731.0),(806,728.5),(822,725.5),(850,720.5),(862,718.0)],float)
for u in np.arange(730,863,2.0):
    if 803<u<828: continue        # corde
    v=np.interp(u,g[:,0],g[:,1]); pente=(np.interp(u+3,g[:,0],g[:,1])-np.interp(u-3,g[:,0],g[:,1]))/6; x,y,f,z=V.bord(u,v,np.array([-pente,1.]),demi=3,larg=1.5)
    Q,n=V.point(x,y-.4,('CALES',))
    if Q is None or f<.02: continue
    res.append((x,y,*Q,f)); dr.ellipse((x*k-2,y*k-2,x*k+2,y*k+2),outline=(255,0,255))
res=np.array(res); np.save('mesure_sol/p3_coupe.npy',res); im.crop((670*k,690*k,890*k,760*k)).save('mesure_sol/crops/p3_coupe_pts.png')
for l in res[::5]: print('u %.1f v %.2f  x %.2f y %.3f a %.2f  sol prevu %.3f ecart %.3f  force %.3f'%(l[0],l[1],l[2],l[3],l[4],SOL(l[4]),l[3]-SOL(l[4]),l[5]))
e=res[:,3]-SOL(res[:,4]); c=np.polyfit(res[:,4]-res[:,4].mean(),res[:,3],1); print('cale AR : a moyen %.2f x %.2f y %.3f ; ecart moyen %.3f median %.3f ecart type %.3f ; pente locale dy/da %.4f'%(res[:,4].mean(),res[:,2].mean(),res[:,3].mean(),e.mean(),np.median(e),e.std(),c[0]))
# pneu avant : contour bas visible, points de tangence du rendu
X,q=V.X,V.q; nm=D.noms(X); nomp=[z[3] for z in D.T]; P=D.points(X,q); roue=np.array([n=='ROUE_DETAIL' for n in nomp]); m=(nm>=0)&roue[np.maximum(nm,0)]
print('contour bas du pneu avant : pixel du rendu, point 3D (pouces), et bord mesure sur la capture')
for u in range(470,700,20):
    i=np.where(m[:,u])[0]
    if not len(i): continue
    i=i.max(); x,y,f,z=V.bord(u+.5,i+1,np.array([0,1.]),demi=5,larg=1.0); print('  u %d v rendu %.1f capture %.2f (%.3f) point'%(u,i+1-V.dq[1],y,f),np.round(P[i,u],2),'normale vers le bas')
print('bas du pneu libre y = %.3f, contact charge %.3f'%(-47.891-6.94,-47.891-6.40))
