import sys, os
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
R="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/"
S="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/volet/ref/"
for f in ["photos_videos/TBM940_DGA1372_2021_sol_dessus_gauche_volets34_3488.jpg","photos_videos/TBM940_DGA1372_2021_sol_vue_de_dessus_volets34_1920.jpg","photos_videos/usine_Tarbes_2018-09-15_TBM910_N910ZB_arriere_volets.jpg","photos_videos/TBM850_N883CA_2011-04-27_profil_volets_atterrissage_3200.jpg","photos_videos/TBM850_C-GOWX_MSN647_accidente_volet_gauche_emplanture.png","ailerons/TBM930_N2PD_spoiler_G_leve.jpg","ailerons/TBM940_DGA1372_vue_verticale_aile_G.jpg"]:
    im=Image.open(R+f); print(f, im.size)
    im=im.convert("RGB"); k=min(1,1500/max(im.size)); im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS).save(S+"r_"+os.path.basename(f).rsplit(".",1)[0]+".jpg",quality=90)
