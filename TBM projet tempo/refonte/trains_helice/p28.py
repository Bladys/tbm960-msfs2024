from pbr import *
from PIL import Image
S = charge_pbr(["FUSELAGE", "AILE_GAUCHE", "TRAIN_GAUCHE"], dict(TRAIN_GAUCHE=dict(TRAIN_PRINCIPAL_G=6.6667))); L = []
for o in ((4.5, -2.6, 5.0), (3.0, -2.4, 6.0), (5.5, -2.2, 3.0), (2.0, -2.6, 5.0)):
    im, Q, mc, ma, F = rp(S, regarde(o, (1.45, -.52, -4.15), .085), 640, 360, None, soleil=(.6, -.3, .5), ombre=False); L.append(im.convert("RGB"))
o = Image.new("RGB", (1290, 730)); [o.paste(i, (650 * (k % 2), 370 * (k // 2))) for k, i in enumerate(L)]; o.save(MOI + "travail/p28_essais.png")
