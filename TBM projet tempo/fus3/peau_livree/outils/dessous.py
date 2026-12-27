"""apercu de la livree vue de dessous (projection droite), nez en haut, x > 0 (gauche) a droite. usage : dessous.py <sortie> <a haut> <a bas> [points]"""
import sys; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; sys.path.insert(0,W+"fus3/peau_livree/src")
import numpy as np, surface_fuselage as S, decoration as D
from PIL import Image, ImageDraw
s,a1,a0=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); p=.05; x=np.arange(-23,23,p); a=np.arange(a1,a0,-p); X,A=np.meshgrid(x,a); t=np.linspace(np.pi/2,np.pi,400)
Y=np.full(X.shape,np.nan)
for i in range(0,len(a)):
    Q=S.point(t,np.full(400,a[i])); k=int(np.argmax(Q[:,0])); q=Q[k:][::-1]; Y[i]=np.where(np.abs(x)<=q[-1,0],np.interp(np.abs(x),q[:,0],q[:,1]),np.nan)
m=~np.isnan(Y); C=np.full((*X.shape,3),.75); c,_,_=D.couleur(np.stack([X[m],Y[m],A[m]],1).astype(np.float32),.05); C[m]=np.clip(c,0,1)
im=np.where(C<=.0031308,C*12.92,1.055*np.maximum(C,1e-6)**(1/2.4)-.055); im=Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(im)
if len(sys.argv)>4:                                   # points releves : photo 554 (croix vertes) et guide (croix jaunes)
    HF=[(18.69,-239.57),(17.53,-242.78),(15.05,-248.11),(13.02,-251.35),(10.69,-254.03),(7.83,-256.06),(18.25,-240.08),(17.46,-241.36),(16.42,-242.70),(15.06,-244.14),(13.11,-245.75),(10.62,-247.24),(7.86,-248.40)]; GU=[(18.88,-238.31),(18.37,-239.28),(15.75,-245.37),(12.47,-251.08),(8.16,-255.29),(1.16,-255.71),(-5.9,-254.8),(16.15,-240.79),(13.84,-242.77),(11.48,-244.63),(8.39,-245.47),(4.43,-245.06),(.55,-244.76),(-7.65,-243.54)]
    for L,co in ((HF,(0,255,0)),(GU,(255,220,0))):
        for u,v in L: i,j=(u+23)/p,(a1-v)/p; d.line((i-6,j,i+6,j),fill=co,width=2); d.line((i,j-6,i,j+6),fill=co,width=2)
im.save(s); print(im.size)
