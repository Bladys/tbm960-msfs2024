"""cote a cote : photo | modele. cote.py sortie.jpg largeur fichierA:x0,y0,x1,y1 fichierB:x0,y0,x1,y1 ..."""
import sys; from PIL import Image
o, L = sys.argv[1], int(sys.argv[2]); ims = []
for a in sys.argv[3:]:
    i = a.rfind(':'); f, z = (a[:i], a[i+1:]) if i > 2 else (a, ''); im = Image.open(f).convert('RGB')
    if z: im = im.crop(tuple(int(float(q)) for q in z.split(',')))
    ims.append(im.resize((L, round(im.height * L / im.width)), Image.LANCZOS))
h = max(i.height for i in ims); r = Image.new('RGB', (sum(i.width for i in ims) + 8 * (len(ims) - 1), h), (255, 0, 255)); x = 0
for i in ims: r.paste(i, (x, 0)); x += i.width + 8
r.save(o, quality=90); print(r.size)
