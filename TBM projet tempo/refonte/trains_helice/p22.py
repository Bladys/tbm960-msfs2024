from pbr import *
from PIL import Image
A = "H:/TBM 980/TBM 960/TBM projet tempo/train/aopa/"
im = Image.open(A + "02_ax1nri.jpg").convert("RGB"); a = np.asarray(im).astype(int); c = np.where(a.max(2).max(0) > 60)[0]; print(im.size, c.min(), c.max())
m = a.max(2).mean(0); d = np.where(m > 40)[0]; im = im.crop((d.min(), 0, d.max(), im.size[1])); im.save("travail/aopa_entier.jpg", quality=92); print(im.size)
cote(MOI + "p21_avant_face.png", "travail/aopa_entier.jpg", MOI + "cmp_avant_face.jpg", 1000, ("NOUS", "Vrai TBM 960 de 2024 (AOPA)"))
