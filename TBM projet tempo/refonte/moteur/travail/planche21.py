# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
D = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/"
F = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 18)
def leg(im, t):
    o = Image.new("RGB", (im.width, im.height + 28), (20, 20, 20)); o.paste(im, (0, 28)); ImageDraw.Draw(o).text((8, 1), t, fill=(240, 240, 240), font=F); return o
a = Image.open(D + "travail/crochet_morceaux.png").convert("RGB"); n1 = a.crop((0, 27, 760, 646)); n2 = a.crop((0, 679, 760, 1298)); H = 619
r = Image.open(D + "travail/c846_crochet.png").convert("RGB"); r = r.crop((150, 250, 760, 900)); r = r.resize((int(r.width * H / r.height), H), Image.LANCZOS); r = ImageEnhance.Brightness(r).enhance(1.6)
n2 = n2.resize((int(760 * 1), H))
P = [leg(n1, "nous, porte gauche pendant l'ouverture (2,6 s) : crochet en deux morceaux"), leg(n2, "nous, porte droite, même instant"), leg(r, "vrai 960 (vidéo, 846 s, éclairci) : tige d'une pièce")]
W = sum(p.width for p in P) + 12; o = Image.new("RGB", (W, P[0].height), (255, 255, 255)); x = 0
for p in P: o.paste(p, (x, 0)); x += p.width + 6
o.save(D + "21_crochet_en_morceaux.png"); print(o.size)
