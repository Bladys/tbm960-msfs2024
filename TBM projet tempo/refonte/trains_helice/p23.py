from pbr import *
S = charge_pbr(["TRAIN_DROIT"], dict(TRAIN_DROIT=dict(AMORTISSEUR_PRINCIPAL_D=.95)))
print(sorted({(s["noeud"], len(s["V"])) for s in S if "ETIQUETTES" in s["mat"]}))
im1 = rp(S, regarde((-1.45, -.74, -3.75), (-1.882, -.756, -4.089), .10), 1000, 800, MOI + "travail/p23_droite_pression.png", soleil=(.6, .6, .7))
S = charge_pbr(["TRAIN_GAUCHE"], dict(TRAIN_GAUCHE=dict(AMORTISSEUR_PRINCIPAL_G=.95)))
# le meme point, cote gauche, sous le meme angle
from PIL import Image
a = Image.open(MOI + "travail/p04_pression.png").convert("RGB"); b = Image.open(MOI + "travail/p23_droite_pression.png").convert("RGB"); o = Image.new("RGB", (2010, 800)); o.paste(a, (0, 0)); o.paste(b, (1010, 0)); o.save(MOI + "travail/p23_gauche_droite.jpg", quality=90)
