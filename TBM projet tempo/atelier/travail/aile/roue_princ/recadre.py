import sys
from PIL import Image, ImageOps
Image.MAX_IMAGE_PIXELS=None
P="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/"; S=sys.argv[1]+"/"
L=[("TBM960_N4MD_2024-11-09_6000.jpg",(3560,2440,3860,2740),"n4md_g"),("TBM930_N11MA_2023-10-13.jpg",(3170,2120,3400,2380),"n11ma_g"),("TBM700A_XO125_RIAT2019_dessous_train_rentre_6720.jpg",(2480,2560,2900,2800),"xo125_g"),
("TBM960_N4MD_2024-11-09_6000.jpg",(2540,2420,2880,2860),"n4md_d"),("TBM960_N330KT_2024-04-09_6000.jpg",None,None),("TBM960_N961PG_2024-04-13_avant_droite_6000.jpg",None,None)]
for f,b,n in L:
    if not n: continue
    im=Image.open(P+f).convert("RGB").crop(b); k=1100/max(im.size); im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS); im=ImageOps.autocontrast(im,cutoff=.5); im.save(S+n+".png"); print(n,im.size)
