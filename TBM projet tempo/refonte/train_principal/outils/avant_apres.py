# planche avant / apres lisible par tous : avant_apres.py <sortie.jpg> <largeur d'une image> cle=titre[|x0,y0,x1,y1] ...   (cadre en fractions de l'image) ; images/avant_<cle>.png et images/apres_<cle>.png ; cle « photo_b » : la photo officielle en plus
import sys, os
from PIL import Image, ImageDraw, ImageFont
Z = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/train_principal/images/"; PHOTO = "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/photos/daher_trappe_basse_b.jpg"
S, W = sys.argv[1], int(sys.argv[2]); F = lambda t, gras=True: ImageFont.truetype("C:/Windows/Fonts/segoeui%s.ttf" % ("b" if gras else ""), t); G, FOND = 14, (24, 26, 30); L = []
def lit(f, c, w):
    im = Image.open(f).convert("RGB"); a, b = im.size
    if c: im = im.crop((int(c[0] * a), int(c[1] * b), int(c[2] * a), int(c[3] * b)))
    return im.resize((w, round(im.size[1] * w / im.size[0])), Image.LANCZOS)
def marque(im, t, coul):
    d = ImageDraw.Draw(im); f = F(24); l = d.textlength(t, font=f); d.rectangle([0, 0, l + 26, 40], fill=coul); d.text((13, 3), t, font=f, fill=(255, 255, 255)); return im
LT = 2 * W + G
for a in sys.argv[3:]:
    k, t = a.split("=", 1); t, _, c = t.partition("|"); c = tuple(float(v) for v in c.split(",")) if c else None; I = [marque(lit(Z + "%s_%s.png" % (q, k), c, W), n, coul) for q, n, coul in (("avant", "Avant", (150, 60, 50)), ("apres", "Après", (40, 120, 70)))]
    if k == "photo_b": w3 = (LT - 2 * G) // 3; I = [marque(lit(Z + "avant_photo_b.png", c, w3), "Avant", (150, 60, 50)), marque(lit(Z + "apres_photo_b.png", c, w3), "Après", (40, 120, 70)), marque(lit(PHOTO, c, w3), "Le vrai avion (photo Daher)", (60, 80, 120))]
    L.append((t, I))
H = 20 + sum(50 + max(i.size[1] for i in I) + 18 for _, I in L); P = Image.new("RGB", (LT + 2 * 20, H), FOND); d = ImageDraw.Draw(P); y = 20
for t, I in L:
    d.text((20, y), t, font=F(27), fill=(238, 238, 238)); y += 50; x = 20
    for i in I: P.paste(i, (x, y)); x += i.size[0] + G
    y += max(i.size[1] for i in I) + 18
P.save(S, quality=90); print(S, P.size)
