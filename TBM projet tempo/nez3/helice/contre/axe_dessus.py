# -*- coding: utf-8 -*-
"""centre des contours gauche/droite sur la vue de dessus officielle"""
from PIL import Image; import numpy as np
im=np.asarray(Image.open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refs/capot/dessus.jpg").convert("L")).astype(float)
print(im.shape)
def bord(y,x0,x1,s=200):
    l=im[y]; 
    # premier passage sous s en venant de x0 vers x1
    pas=1 if x1>x0 else -1; x=x0
    while x!=x1:
        a,b=l[x],l[x+pas]
        if a>=s>b: return x+pas*(a-s)/(a-b)
        x+=pas
    return None
for y in list(range(36,200,8)):
    g=bord(y,300,590); d=bord(y,900,600); print(y,None if g is None else round(g,1),None if d is None else round(d,1), None if None in (g,d) else round((g+d)/2,2), None if None in (g,d) else round(d-g,1))
print("arriere")
for y in range(380,930,25):
    l=im[y]; w=np.where(l<200)[0]
    # composante contenant 590
    x=590
    g=x
    # cherche bords exterieurs : derniers pixels blancs >245 autour
    b=np.where(l>246)[0]; gs=b[b<560]; ds=b[b>620]
    print(y, gs.max() if len(gs) else None, ds.min() if len(ds) else None)
