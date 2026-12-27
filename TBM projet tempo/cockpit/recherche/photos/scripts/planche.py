# Planche contact : planche.py sortie.jpg largeur_vignette colonnes image1 image2 ...
import sys
from PIL import Image, ImageDraw
out, w, cols = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
fs = sys.argv[4:]
ims = []
for f in fs:
    try:
        im = Image.open(f).convert("RGB")
    except Exception as e:
        print("illisible", f, e); continue
    t = f.replace("\\", "/").split("/")[-1] + " %dx%d" % im.size
    h = int(im.height * w / im.width)
    im = im.resize((w, max(1, h)))
    ims.append((im, t))
rows = [ims[i:i+cols] for i in range(0, len(ims), cols)]
H = sum(max(i.height for i, _ in r) + 16 for r in rows)
S = Image.new("RGB", (w*cols, H), (30, 30, 30))
d = ImageDraw.Draw(S)
y = 0
for r in rows:
    hh = max(i.height for i, _ in r)
    for k, (i, t) in enumerate(r):
        S.paste(i, (k*w, y+14)); d.text((k*w+3, y+1), t[:int(w/6)], fill=(255, 230, 120))
    y += hh + 16
S.save(out, quality=88)
print(out, S.size)
