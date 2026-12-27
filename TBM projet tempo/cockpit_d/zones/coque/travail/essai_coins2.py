import numpy as np, sys, noyau, exporte, lisse_coins as LC, importlib
from loupe import neuve
import apercu as A
from jours import camera
from PIL import Image
exporte.tout(); S=[(n,n.f,n.P,getattr(n,"f_haut",None)) for n in noyau.NAPPES if n.ile in LC.LESQUELS and hasattr(n,"f")]; im=[]
def cas(**k):
    for n,f,P,h in S: n.f,n.P=f,P; n.f_haut=h
    for a,b in k.items(): setattr(LC,a,b)
    LC.applique(); M=A.mailles([n for n,*_ in S],k=2,haute=True)+[m for m in neuve()]
    for K in ((1,24.5,-150,17.5,26.3,-130,.13),(-1,24.5,-150,-17.5,26.3,-130,.13)):
        A.rend(M,camera(K[:3],K[3:6],K[6]),760,480,"images/_c.png",lisse=40); im.append(Image.open("images/_c.png").convert("RGB").copy())
exec(open("cas.txt").read())
c=Image.new("RGB",(1520,480*(len(im)//2))); [c.paste(i,(760*(k%2),480*(k//2))) for k,i in enumerate(im)]; c.save("images/suite.png")
