# photo b : flanc du pneu deroule en polaire, bande de roulement deroulee ; profil G.PNEU
import sys; sys.path.insert(0,'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/roue_princ')
from photob import mb,C,L
import numpy as np
from PIL import Image, ImageDraw, ImageOps
from scipy.ndimage import map_coordinates, gaussian_filter
S='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/roue_princ/ref/'
I=np.asarray(Image.open('H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/photos/daher_trappe_basse_b.jpg').convert('RGB'),float)
f,n,A,s,O=C
PN=np.array([(4.88,2.10),(5.5,2.45),(6.3,2.74),(6.9,2.78),(7.5,2.70),(8.1,2.48),(8.5,2.10),(8.72,1.50),(8.80,.80),(8.80,0)])
def lit(x,a,h):
    q=O+x[...,None]*n+a[...,None]*A+h[...,None]*s; u=750+f*q[...,0]/q[...,2]; v=500.5-f*q[...,1]/q[...,2]; return np.stack([map_coordinates(I[...,k],[v,u],order=3,mode='nearest') for k in range(3)],-1)
# flanc : colonnes = angle (0 = avant, 90 = haut, vu du fuselage) de 200 a -90 ; lignes = rayon 8.3 -> 4.7
ang=np.linspace(200,-90,1900); r=np.linspace(8.3,4.7,int(3.6*110)); AN,RR=np.meshgrid(np.radians(ang),r); w=np.interp(RR,PN[:8,0],PN[:8,1]); J=lit(-w,RR*np.cos(AN),RR*np.sin(AN))
g=J.mean(-1); g=g-gaussian_filter(g,30); g=(g-g.mean())/g.std(); im=Image.fromarray((128+42*g).clip(0,255).astype('uint8')).convert('RGB'); d=ImageDraw.Draw(im)
for k in range(-90,201,10): X=(200-k)/290*1900; d.line([(X,0),(X,396)],fill=(255,220,0) if k%30==0 else (90,90,60)); d.text((X+2,2),str(k),fill=(255,255,0))
for k in (5,5.5,6,6.5,7,7.5,8): Y=(8.3-k)*110; d.line([(0,Y),(1900,Y)],fill=(80,140,255)); d.text((2,Y),str(k),fill=(120,200,255))
col=Image.fromarray((J*1.6).clip(0,255).astype('uint8'))
# bande : colonnes = x de -2.6 a 2.6, lignes = angle 60 -> -60
W=np.interp; x=np.linspace(-2.6,2.6,1040); t=np.radians(np.linspace(70,-50,700)); P=PN[4:][::-1]; R=np.interp(np.abs(x),P[:,1],P[:,0]); XX,TT=np.meshgrid(x,t); RR=np.broadcast_to(R,XX.shape); K=lit(XX,RR*np.cos(TT),RR*np.sin(TT)); k=K.mean(-1)
m=k[200:560].mean(0); im2=Image.fromarray((K*2).clip(0,255).astype('uint8')); d2=ImageDraw.Draw(im2)
for q in np.arange(-2.5,2.6,.5): X=(q+2.6)*200; d2.line([(X,0),(X,20)],fill=(255,255,0)); d2.text((X+2,2),'%.1f'%q,fill=(255,255,0))
s_=gaussian_filter(m,2.0); mi=[i for i in range(3,len(s_)-3) if s_[i]==s_[max(0,i-25):i+26].min()]; print('creux', [(round(float(x[i]),2),round(float(s_[i]),1)) for i in mi])
for i in range(0,1040,20): pass
Z=Image.new('RGB',(1900,396*2+10+720)); Z.paste(im,(0,0)); Z.paste(col,(0,406)); Z.paste(im2,(0,812)); Z.save(S+'b_pneu_deroule.png'); print(Z.size)
