# Planche contact : planche.py sortie.jpg largeur_vignette colonnes image1 image2 ...
import sys
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
out, w, cols, files = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]
ims = []
for f in files:
    im = Image.open(f).convert("RGB")
    h = round(im.height * w / im.width)
    im = im.resize((w, h), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    nom = f.replace("\\", "/").split("/")[-1]
    d.rectangle((0, 0, 8 + 7*len(nom), 14), fill="black"); d.text((3, 1), nom, fill="yellow")
    ims.append(im)
rows = [ims[i:i+cols] for i in range(0, len(ims), cols)]
H = sum(max(i.height for i in r) for r in rows)
P = Image.new("RGB", (w*cols, H), "white")
y = 0
for r in rows:
    x = 0
    for i in r:
        P.paste(i, (x, y)); x += w
    y += max(i.height for i in r)
P.save(out, quality=88)
print(P.size)
