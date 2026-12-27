# reduit ou recadre une image de reference dans le dossier de travail
import sys, os
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
R = "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/"; D = os.path.dirname(os.path.abspath(__file__)) + "/ref/"
for a in sys.argv[1:]:
    q = a.split("|"); f, n = q[0], q[1]; im = Image.open(R + f).convert("RGB"); print(f, im.size)
    if len(q) > 2 and q[2]: im = im.crop([int(v) for v in q[2].split(",")])
    m = int(q[3]) if len(q) > 3 else 1600; k = m / max(im.size)
    if k < 1 or (len(q) > 3 and k != 1): im = im.resize((round(im.size[0] * k), round(im.size[1] * k)), Image.LANCZOS)
    im.save(D + n + ".png"); print("  ->", n, im.size)
