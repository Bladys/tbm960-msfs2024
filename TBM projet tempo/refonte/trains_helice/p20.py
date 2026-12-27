from pbr import *
from PIL import Image
L = []
for nom, t in (("drapeau", .13), ("petit pas", 2.35), ("inverse", 3.31)):
    S = charge_pbr(["HELICE"], {"HELICE": {"PROPELLER_PITCH": t}}); v = np.concatenate([s["V"].reshape(-1, 3) for s in S if s["noeud"] == "CONE_HELICE"]); c = v[np.argmax(v[:, 2])]
    im, Q, mc, ma, F = rp(S, regarde(np.array((.42, .52, .62)), np.array((-.01, .20, .02)), .24), 700, 640, MOI + "travail/p20_%s.png" % nom.replace(" ", "_"), soleil=(.6, .7, .5)); L.append((nom, Image.open(MOI + "travail/p20_%s.png" % nom.replace(" ", "_")).convert("RGB")))
o = Image.new("RGB", (2100, 670), (20, 20, 20)); from PIL import ImageDraw; d = ImageDraw.Draw(o)
for i, (n, im) in enumerate(L): o.paste(im, (700 * i, 30)); d.text((700 * i + 8, 8), n, fill=(255, 255, 255))
o.save(MOI + "p20_pied_de_pale.jpg", quality=90)
