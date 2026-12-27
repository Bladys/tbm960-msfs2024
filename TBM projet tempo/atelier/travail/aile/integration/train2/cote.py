# photo b a gauche, rendu a droite, meme cadrage : cote.py rendu.png x0 y0 x1 y1 zoom sortie [auto]
import sys
from PIL import Image, ImageOps
r, x0, y0, x1, y1, z, s = sys.argv[1:8]; x0, y0, x1, y1, z = map(float, (x0, y0, x1, y1, z)); p = Image.open("H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_puits/images/retrofit_trappe_basse_2.jpg").convert("RGB"); q = Image.open(r).convert("RGB"); k = q.size[0] / (1197 - 675); T = (int((x1 - x0) * z), int((y1 - y0) * z))
a = p.crop((x0, y0, x1, y1)).resize(T, Image.LANCZOS); b = q.crop(((x0 - 675) * k, (y0 - 53) * k, (x1 - 675) * k, (y1 - 53) * k)).resize(T, Image.LANCZOS)
if len(sys.argv) > 8: a, b = ImageOps.autocontrast(a, cutoff=1), ImageOps.autocontrast(b, cutoff=1)
w = Image.new("RGB", (2 * T[0] + 8, T[1]), "red"); w.paste(a, (0, 0)); w.paste(b, (T[0] + 8, 0)); w.save(s); print(w.size)
