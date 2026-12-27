# les dernieres lignes de peindre.py : seulement les trois textures du cone, en deux finitions
import sys, os, numpy as np
from PIL import Image
T, SORTIE = sys.argv[1], sys.argv[2]; NOIR = SORTIE + ".CONE_NOIR"
def ecris(a, nom, dossier=SORTIE):
    os.makedirs(dossier, exist_ok=True); a = np.clip(a[::-1] * 255 + .5, 0, 255).astype(np.uint8); Image.fromarray(a).save(os.path.join(dossier, nom), optimize=False, compress_level=6); print("  ", nom, a.shape)
def lis(nom, mode="RGB"):
    im = Image.open(os.path.join(T, nom + ".png")).convert(mode); assert im.width == 2048, im.size
    return np.asarray(im, np.float32)[::-1] / 255
ca, cn = lis("cone_ao", "L"), lis("cone_normale"); co = .15 + .85 * ca
for nom, dossier in (("poli", SORTIE), ("noir", NOIR)):
    o = lis("cone_orm_" + nom); ecris(lis("cone_couleur_" + nom), "TBM960_CONE_ALBD.png", dossier); ecris(np.dstack([co, o[..., 1], o[..., 2]]), "TBM960_CONE_COMP.png", dossier)
ecris(cn, "TBM960_CONE_NORM.png")
