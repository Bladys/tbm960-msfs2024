import numpy as np, sys, copy, noyau, exporte, lisse_coins as LC
exporte.tout(); S=[(n,n.f,n.P,getattr(n,"f_haut",None)) for n in noyau.NAPPES if n.ile in LC.LESQUELS and hasattr(n,"f")]
import apercu as A
from jours import camera
from PIL import Image
im=[]
for mu,LC.NORMAL,LC.RANG['entourage_porte'] in ((4.,True,(3.,5.33)),(.5,True,(2.,4.)),(1.,True,(3.,6.5))):
    for n,f,P,h in S: n.f,n.P=f,P; n.f_haut=h
    LC.MU=mu; print(mu); X,D=LC.applique(); g=np.linalg.norm(D,axis=1)*25.4
    for s in (1,-1):
        q=X[:,0]*s>0; print("  cote",s,"max",g[q].max().round(1),X[q][g[q].argmax()].round(1),"moy",g[q&(g>.1)].mean().round(1))
    M=A.mailles([n for n,*_ in S])
    for K in ((-1,24.5,-150,-15.5,28,-128,.24),(1,24.5,-150,15.5,28,-128,.24)):
        A.rend(M,camera(K[:3],K[3:6],K[6]),760,480,"images/_c.png",lisse=40); im.append(Image.open("images/_c.png").convert("RGB").copy())
c=Image.new("RGB",(1520,1440)); [c.paste(i,(760*(k%2),480*(k//2))) for k,i in enumerate(im)]; c.save("images/suite.png")
