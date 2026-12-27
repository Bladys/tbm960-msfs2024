from commun import *
from PIL import Image
q = PH["vues"]["hf_pilote"]; c = PH["cameras"][q["photo"]]; print(q, {k: c[k] for k in c if k not in ("R",)})
import glob
f = [g for e in ("jpg", "png", "jpeg") for g in glob.glob(W + "/fuselage/recherche/**/*%s*.%s" % (q["photo"], e), recursive=True)]; print(f[:10])
