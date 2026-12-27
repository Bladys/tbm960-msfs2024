# redresse la photo b dans le plan x = levre + d ; a vers la droite (avant), h vers le haut : la roue vue du fuselage
import sys; sys.path.insert(0,'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/roue_princ')
from photob import mb,C,L
import numpy as np
from PIL import Image, ImageDraw, ImageOps
from scipy.ndimage import map_coordinates
S='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/roue_princ/ref/'
I=np.asarray(Image.open('H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/photos/daher_trappe_basse_b.jpg').convert('RGB'),float)
f,n,A,s,O=C; E=110; R=3.6; N=int(2*R*E)
a=(np.arange(N)+.5)/E-R; h=R-(np.arange(N)+.5)/E; AA,HH=np.meshgrid(a,h)
T=[]
for d in (1.0,1.45,1.77):
    q=O+(L+d)*n+AA[...,None]*A+HH[...,None]*s; u=750+f*q[...,0]/q[...,2]; v=500.5-f*q[...,1]/q[...,2]
    J=np.stack([map_coordinates(I[...,k],[v,u],order=3,mode='nearest') for k in range(3)],-1); im=Image.fromarray(J.clip(0,255).astype('uint8')); im=ImageOps.autocontrast(im,cutoff=1); g=ImageDraw.Draw(im)
    X=lambda a_,h_:((a_+R)*E,(R-h_)*E)
    for r in (1.0,1.5,2.0,2.5,3.0,3.5): g.line([X(r*np.cos(t),r*np.sin(t)) for t in np.linspace(0,2*np.pi,181)],fill=(80,140,255) if r!=3 else (255,60,60),width=1)
    for t in (53,113,173,233,293,353): c,k=np.cos(np.radians(t)),np.sin(np.radians(t)); g.line([X(1.5*c,1.5*k),X(3.4*c,3.4*k)],fill=(255,220,0),width=1); g.text(X(3.45*c,3.45*k),str(t),fill=(255,255,0))
    g.text((8,8),'d=%.2f'%d,fill=(255,255,0)); T.append(im)
W=Image.new('RGB',(N*3+20,N)); [W.paste(t,(i*(N+10),0)) for i,t in enumerate(T)]; W.save(S+'b_plan.png'); print(W.size)
