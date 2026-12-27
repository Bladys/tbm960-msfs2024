import sys
from PIL import Image
R, O = sys.argv[1], sys.argv[2]
L = [("ailerons/TBM700_N101NX_logement_spoiler_G_dessus.jpg", None), ("ailerons/TBM700_N101NX_logement_spoiler_D.jpg", None), ("ailerons/TBM930_N2PD_spoiler_G_leve.jpg", None), ("volets_photos/bas_N101NX/commande_spoiler_LH_2148706.jpg", None), ("ailerons/TBM940_DGA1372_spoiler_G_encoche.jpg", None)]
for i, (f, b) in enumerate(L):
    im = Image.open(R + "/" + f).convert("RGB"); print(f, im.size); im.thumbnail((1500, 1500)); im.save("%s/sp%d.jpg" % (O, i), quality=88)
