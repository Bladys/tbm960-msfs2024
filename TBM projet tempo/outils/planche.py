# assemble plusieurs pages en une planche : planche.py sortie.png colonnes largeur img1 img2 ...
import sys
from PIL import Image
out, cols, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
ims = []
for p in sys.argv[4:]:
    im = Image.open(p).convert('RGB'); ims.append(im.resize((w, int(im.height*w/im.width)), Image.LANCZOS))
h = max(i.height for i in ims); rows = (len(ims)+cols-1)//cols
sheet = Image.new('RGB', (cols*w, rows*h), 'white')
for k, im in enumerate(ims): sheet.paste(im, ((k%cols)*w, (k//cols)*h))
sheet.save(out); print(sheet.size)
