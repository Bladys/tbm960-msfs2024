# Relecture de la photo de face du TBM 960 (AOPA, 6590 px) : cotes par rapport a l'axe de la jambe
from PIL import Image
import numpy as np
Image.MAX_IMAGE_PIXELS=None
D="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/"
im=np.asarray(Image.open(D+'cotes/aopa_24_TBM_960_02_face.jpg').convert('L')).astype(float)
def trans(y,x0,x1,seuil=140):
    y0=int(round(y)); r=im[y0-1:y0+2,x0:x1].mean(0); out=[]
    for i in range(len(r)-1):
        a,b=r[i]-seuil,r[i+1]-seuil
        if a*b<0: out.append((x0+i+a/(a-b),'v' if b>0 else 's'))   # v = debut du vide clair, s = debut du sombre
    return out
S=1124.4/152.52; print('echelle %.3f px/in (voie officielle, milieux des pneus et axes des tubes)'%S)
ROULIS=1.0/92
G=dict(axe=3887.3,ligne_axe=2588,essieu=2694.5,sens=+1,x0=3860,x1=3950)
R=dict(axe=2763.2,ligne_axe=2574,essieu=2679.5,sens=-1,x0=2700,x1=2796)
for h in [27,26.5,26,25.5,25,24.5,24,23.5,23,22.5,22,21.5,21,20.5,20,19.5,19,18.5,18,17.5,17,16.5,16,15.5,15,14.5,14,13.5,13,12.5,12]:
    L=[]
    for g in (G,R):
        y=g['essieu']-h*S
        t=[(g['sens']*(x-g['axe']-ROULIS*(g['ligne_axe']-y))/S,k) for x,k in trans(y,g['x0'],g['x1'])]
        if g['sens']<0: t=[(x,'s' if k=='v' else 'v') for x,k in t][::-1]
        L.append(' '.join('%6.2f%s'%q for q in t))
    print('h %4.1f | G %-62s | D %s'%(h,L[0],L[1]))
