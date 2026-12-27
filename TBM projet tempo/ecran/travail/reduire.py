# vue reduite : l'ecran tel qu'il occupe environ 600 pixels de large dans une fenetre de jeu de 1920
import pathlib
from PIL import Image
D = pathlib.Path("H:/TBM 980/TBM 960/TBM projet tempo/ecran/essai/captures")
for f in sorted(D.glob("[pm]fd_*.jpg")):
    im = Image.open(f); print(f.name, im.size)
for a, b in (("pfd_04_montee_en_virage", "lisibilite_600px_pfd"), ("mfd_03_decollage", "lisibilite_600px_mfd")):
    Image.open(D / (a + ".jpg")).resize((600, 375), Image.LANCZOS).save(D / (b + ".png"))
