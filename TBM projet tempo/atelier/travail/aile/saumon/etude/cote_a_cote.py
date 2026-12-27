# photo recadree, rendu sous la meme camera, melange a moitie : une image a trois etages
import sys, json
from PIL import Image
from PIL import ImageFilter
e, vues, nom, photo, sortie = sys.argv[1:6]; q = json.load(open(e + "/photos_saumon.json"))["vues"][nom]
im = Image.open(photo).convert("RGB").crop((q["x0"], q["y0"], q["x0"] + q["w"], q["y0"] + q["h"])); r = Image.open(vues + "/r_%s.png" % nom).convert("RGB"); im = im.resize(r.size, Image.LANCZOS)
m = Image.blend(im, r, .5); P = Image.new("RGB", (r.width, r.height * 3 + 20), (255, 0, 0)); [P.paste(x, (0, i * (r.height + 10))) for i, x in enumerate((im, r, m))]; P.save(sortie, quality=92)
