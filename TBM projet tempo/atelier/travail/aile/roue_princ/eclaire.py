import sys
import numpy as np
from PIL import Image, ImageOps
Image.MAX_IMAGE_PIXELS=None
P="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/"; S=sys.argv[1]+"/"
def fait(f,b,n,g,mx=1100,lim=99.0):
    a=np.asarray(Image.open(P+f).convert("RGB").crop(b)).astype(float); lo=np.percentile(a,1); hi=np.percentile(a,lim); a=np.clip((a-lo)/(hi-lo),0,1)**g; im=Image.fromarray((a*255).astype("uint8")); k=mx/max(im.size); im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS); im.save(S+n+".png"); print(n,im.size)
fait("TBM960_N4MD_2024-11-09_6000.jpg",(3630,2580,3730,2690),"n4md_g_zoom",.55,1100,90)
fait("TBM930_N11MA_2023-10-13.jpg",(3220,2225,3310,2335),"n11ma_g_zoom",.6,1100,97)
fait("TBM960_N961PG_2024-04-13_avant_droite_6000.jpg",(3530,2400,3720,2590),"n961pg_g_zoom",.6,1100,97)
