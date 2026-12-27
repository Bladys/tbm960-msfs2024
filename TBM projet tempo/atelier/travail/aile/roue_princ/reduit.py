import sys
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
P="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/"; S=sys.argv[1]+"/"
for n in ("TBM960_N4MD_2024-11-09_6000.jpg","TBM960_N14NX_2025-04-12_5184.jpg","TBM960_F-HAHF_2022-10-20_6000.jpg","TBM700A_XO125_RIAT2019_dessous_train_rentre_6720.jpg","TBM960_N330KT_2024-04-09_6000.jpg","TBM960_N961PG_2024-04-13_avant_droite_6000.jpg","TBM930_N11MA_2023-10-13.jpg","TBM940_D-FBNV_2025-09-24_dessous_train_sorti_4032.jpg"):
    im=Image.open(P+n).convert("RGB"); print(n,im.size); im.thumbnail((1500,1500)); im.save(S+n[:22]+"_petit.jpg",quality=88)
