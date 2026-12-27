# Têtes douteuses : photo maîtresse (pixels d'origine, seulement tournés et agrandis) et vidéo, côte à côte.
import numpy as np
from PIL import Image, ImageDraw, ImageOps
H=np.load("c/dj_h.npy"); ww=Image.open("img/tbmaero/dashboard-2022-retouches-RVB.jpg").convert("RGB")
def src(vx,vy): p=H@[40+vx/1.15,150+vy/1.15,1]; return p[:2]/p[2]
L=[("ESS BUS 1",153,540),("PFD 1",278,540),("COM 1",405,540),("GPS/NAV 1",530,540),("ADC 1",655,540),("ENG AFR 1",783,540),("ENG AFR 2",905,540),
   ("AUDIO",540,748),("GPS/NAV 2",540,950),("AP CTRL",173,955),("PFD 2",297,955),("AIRFR",182,1155),("STORM",787,1140),("(9) R3",1155,943),
   ("ICE DETEC",197,1342),("PROP",313,1342),("A/C COMP",913,1308),("FADEC B",1252,1305),("MFD",325,1517),("CABIN",440,1517),("DATA LINK",908,1492),
   ("OXY PRESS",340,1692),("L WS",457,1690),("PITOT R",570,1688),("DME",915,1668),("FUEL SEL",1028,1660),("GND CLR",430,1882),("(5) R8",785,1858)]
S=Image.new("RGB",(7*270,4*292),(40,40,40)); d=ImageDraw.Draw(S)
for i,(n,x,y) in enumerate(L):
    X,Y=src(x,y); k=270/26.; r=13; a=np.deg2rad(47); c,s=np.cos(a)/k,np.sin(a)/k   # texte penché d'environ 47° sur la photo
    t=ww.transform((266,266),Image.AFFINE,(c,-s,X-c*133+s*133,s,c,Y-s*133-c*133),Image.BICUBIC); t=ImageOps.autocontrast(t,cutoff=1)
    S.paste(t,((i%7)*270,(i//7)*292+22)); d.text(((i%7)*270+4,(i//7)*292+5),n+"  %d,%d"%(X,Y),fill=(255,230,90))
S.save("c/doutes_ww.jpg",quality=93); print(S.size)
