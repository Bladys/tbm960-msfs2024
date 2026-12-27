import sys
from PIL import Image, ImageOps
Image.MAX_IMAGE_PIXELS=None
P="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/"; S=sys.argv[1]+"/"
L=[("TBM960_N961PG_2024-04-13_avant_droite_6000.jpg",(3500,2360,3740,2600),"n961pg_g"),("TBM960_N961PG_2024-04-13_avant_droite_6000.jpg",(2640,2540,2980,2880),"n961pg_d"),("TBM960_N330KT_2024-04-09_6000.jpg",(2660,2680,3000,2920),"n330kt_d")]
for f,b,n in L:
    im=Image.open(P+f).convert("RGB").crop(b); k=1100/max(im.size); im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS); im=ImageOps.autocontrast(im,cutoff=.5); im.save(S+n+".png"); print(n,im.size)
