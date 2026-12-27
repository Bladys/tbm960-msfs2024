# planche.py <dossier des rendus neufs> <sortie.jpg> : vrai avion / avant / apres
import sys
from PIL import Image, ImageDraw, ImageFont
D, out = sys.argv[1:3]; A = "refonte/tuyaux/images/avant_"; V = "refonte/outils/video_moteur/v%s.png"; f = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 26); g = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 20); W = 760
def coupe(p, c, l=W):
    i = Image.open(p).convert("RGB"); i = i.crop(tuple(round(a * b) for a, b in zip(c, (i.width, i.height, i.width, i.height)))) if c else i; return i.resize((l, round(i.height * l / i.width)), Image.LANCZOS)
L = []
for t, v, c in (("Vue d'ensemble du côté gauche", "906", None), ("Vannes, bulbe et tubes inox", "906", (.13, .13, .80, .66)), ("Bas du compartiment : coude, tirant, gaines annelées", "906", (.30, .60, .80, 1)), ("Caisson de la batterie", "877", (.20, .52, .90, 1)), ("Gaines rouges et tube d'air", "874", (.05, .15, .75, .75))):
    L.append((t, [("Vrai TBM 960", coupe(V % v, c)), ("Avant", coupe(A + "r_v%s.png" % v, c)), ("Après", coupe(D + "/r_v%s.png" % v, c))]))
for t, n in (("Croix des vannes, à 30 cm", "croix"), ("Coude inox du bas, à 30 cm", "coude"), ("Batterie, à 30 cm", "batterie"), ("Gaine rouge, à 30 cm", "gaine"), ("Dessus", "dessus"), ("Côté droit (aucune photo du vrai : estimé)", "droite")):
    L.append((t, [("Avant", coupe(A + "p_%s.png" % n, None, 1144)), ("Après", coupe(D + "/p_%s.png" % n, None, 1144))]))
H = sum(max(i.height for _, i in q) + 78 for _, q in L); o = Image.new("RGB", (3 * W + 16, H), (24, 25, 28)); d = ImageDraw.Draw(o); y = 0
for t, q in L:
    d.text((10, y + 4), t, font=f, fill="white"); x = 0
    for n, i in q: d.text((x + 10, y + 42), n, font=g, fill=(255, 214, 90)); o.paste(i, (x, y + 72)); x += i.width + 8
    y += max(i.height for _, i in q) + 78
o.save(out, quality=88); print(o.size)
