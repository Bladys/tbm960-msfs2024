# redresse les photos dans un plan de la jambe. repere jambe : x vers l'exterieur, a vers l'avant (depuis l'axe du fut), hb hauteur au-dessus du bas du fut
import sys, os, numpy as np
sys.dont_write_bytecode=True
D='H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/'
sys.path.insert(0,D+'outils')
import camera_gowx as cg, camera_b as cb, mesure_b as mb
from PIL import Image, ImageDraw
T='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/jambe/ref/'
V=np.load(D+'outils/cam_gowx3.npy'); H0G=V[7]
def pg(P):  # (x,a,hb) -> pixels C-GOWX
    P=np.atleast_2d(np.asarray(P,float)).copy(); P[:,2]+=H0G; return cg.pj(P,V[:3],V[3:6],V[6]*1000)
CB=mb.cam(3500); H0B=16.44
def pb(P,h0=None):
    P=np.atleast_2d(np.asarray(P,float)).copy(); P[:,2]+=H0B if h0 is None else h0
    f,n,A,s,O=CB; q=O+P[:,:1]*n+P[:,1:2]*A+P[:,2:3]*s; return np.c_[750+f*q[:,0]/q[:,2],500.5-f*q[:,1]/q[:,2]]
def bilin(I,p):
    x,y=p[:,0]-.0,p[:,1]-.0; h,w=I.shape[:2]; x0=np.clip(np.floor(x).astype(int),0,w-2); y0=np.clip(np.floor(y).astype(int),0,h-2); u=np.clip(x-x0,0,1)[:,None]; v=np.clip(y-y0,0,1)[:,None]
    return (I[y0,x0]*(1-u)+I[y0,x0+1]*u)*(1-v)+(I[y0+1,x0]*(1-u)+I[y0+1,x0+1]*u)*v
def plan_x(img,proj,x,a0,a1,h0,h1,e,out,gauche_avant=True,pas=1):
    """image du plan x = cste ; gauche = avant si vue de l'exterieur"""
    I=np.asarray(Image.open(img).convert('RGB'),float); W,H=int((a1-a0)*e),int((h1-h0)*e); u=(np.arange(W)+.5)/e; v=(np.arange(H)+.5)/e
    a=(a1-u) if gauche_avant else (a0+u); hh=h1-v; A,HH=np.meshgrid(a,hh); P=np.stack([np.full(A.size,x),A.ravel(),HH.ravel()],1); C=bilin(I,proj(P)).reshape(H,W,3); im=Image.fromarray(C.clip(0,255).astype('uint8')); d=ImageDraw.Draw(im)
    for k in range(int(np.ceil(a0)),int(a1)+1):
        X=(a1-k)*e if gauche_avant else (k-a0)*e; d.line([(X,0),(X,H)],fill=(255,80,80) if k==0 else ((90,160,255) if k%5==0 else (70,70,90)),width=1); d.text((X+2,2),str(k),fill=(255,255,0))
    for k in range(int(np.ceil(h0)),int(h1)+1):
        Y=(h1-k)*e; d.line([(0,Y),(W,Y)],fill=(255,80,80) if k==0 else ((90,160,255) if k%5==0 else (70,70,90)),width=1); d.text((2,Y+1),str(k),fill=(255,255,0))
    im.save(T+out); print(out,im.size)
if __name__=='__main__':
    plan_x(D+'gowx/gowx_p11_img1.jpeg',pg,.65,-6,19,-3,19.5,56,'g_cote_x065.png')
    plan_x(D+'gowx/gowx_p11_img1.jpeg',pg,2.0,-6,19,-3,19.5,56,'g_cote_x200.png')
    plan_x(D+'photos/daher_trappe_basse_b.jpg',pb,-.85,-6,19,-9,13,56,'b_cote_xm085.png',gauche_avant=False)
    plan_x(D+'photos/daher_trappe_basse_b.jpg',pb,-2.2,-6,10,-9,13,70,'b_cote_xm220.png',gauche_avant=False)
