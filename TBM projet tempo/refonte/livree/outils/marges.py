# -*- coding: utf-8 -*-
"""Derniere passe sur les textures modifiees : chaque texel de marge (16 texels de 4096 autour des ilots) qui contredit le texel d'ilot le plus proche prend sa valeur, si l'un des deux a ete change par la livree.
Sans elle, un lisere (clair autour des pieces noircies, sombre au bout des bandes) apparait de loin, quand la carte graphique reduit la texture. Rien ne change A L'INTERIEUR des ilots.
marges.py [ecrit] [TEXTURE ...] ; sans « ecrit » : compte seulement."""
import os, sys, time
import numpy as np
from PIL import Image
import avion as A, rendu as R, uvmap as U, noircir as Z
Image.MAX_IMAGE_PIXELS = None
COULEUR = ["CAPOT", "FUSELAGE_AV", "FUSELAGE_MI", "FUSELAGE_AR", "EMPENNAGE", "OUVRANTS", "AILE", "VOILURE", "HELICE"]; MATIERE = ["EMPENNAGE", "AILE", "VOILURE", "HELICE"]; SEUIL = {"ALBD": 16, "COMP": 10}
_L = None


def changees(sorte):
    """planches de cette sorte (ALBD ou COMP) que la livree a modifiees par rapport a Noir integral : noms sans TBM960_ ni suffixe. Aucune liste a tenir a jour."""
    o = set()
    for f in sorted(os.listdir(R.SORTIE)):
        if f.startswith("TBM960_") and f.endswith("_%s.png" % sorte) and "ETIQUETTES" not in f and os.path.exists(R.NOIR + "/" + f) and open(R.NOIR + "/" + f, "rb").read() != open(R.SORTIE + "/" + f, "rb").read(): o.add(f[7:-len(sorte) - 5])
    return o


def lot():
    global _L
    if _L is None: _L = A.complet(sans=())
    return _L


def passe(t, sorte, ecrit=False):
    A.attends(1.8, "marges " + t); nom = "TBM960_%s_%s.png" % (t, sorte); L = lot(); alb = "TBM960_%s_ALBD.png" % t; G = [i for i, g in enumerate(L.groupes) if g["alb"] == alb]
    if not G or not os.path.exists(R.SORTIE + "/" + nom): print("%-28s absente de ces modeles" % nom, flush=True); return 0
    b, x = (np.array(Image.open(d + "/" + nom)) for d in (R.NOIR, R.SORTIE)); n = x.shape[0]; C = U.remplit(L.UV[np.isin(L.g, G)], n) >= 0; I = Z.etend(np.where(C, np.arange(n * n, dtype=np.int32).reshape(n, n), -1).astype(np.int32), max(16 * n // 4096, 4))
    yy, xx = np.nonzero(~C & (I >= 0)); q = I[yy, xx]; vy, vx = q // n, q % n; del I; ch = (b != x).any(-1); e = np.abs(x[yy, xx].astype(np.int16) - x[vy, vx].astype(np.int16)).max(1); touche = ch[yy, xx] | ch[vy, vx]; m = touche & (e > SEUIL[sorte]); e0 = np.abs(b[yy, xx].astype(np.int16) - b[vy, vx].astype(np.int16)).max(1)
    print("%-28s ilots %4.1f %% ; marge %8d texels, touchee par la livree %7d, en desaccord %6d (temoin au meme endroit %6d), hors zone touchee %d" % (nom, 100 * C.mean(), len(yy), touche.sum(), m.sum(), (touche & (e0 > SEUIL[sorte])).sum(), (~touche & (e > SEUIL[sorte])).sum()), flush=True)
    if ecrit and m.any():
        a = x.copy(); a[yy[m], xx[m]] = x[vy[m], vx[m]]; assert not (a != x).any(-1)[C].any(); s = Image.open(R.SORTIE + "/" + nom); i = Image.fromarray(a); assert i.mode == s.mode and i.size == s.size; s.close(); i.save(R.SORTIE + "/" + nom, optimize=False, compress_level=9); print("   ecrit : %d texels de marge changes, 0 dans un ilot" % m.sum(), flush=True)
    return int(m.sum())


if __name__ == "__main__":
    e = "ecrit" in sys.argv[1:]; q = [z for z in sys.argv[1:] if z != "ecrit"]; t0 = time.time()
    for s, l in (("ALBD", COULEUR), ("COMP", MATIERE)):
        for t in l:
            if not q or t in q: passe(t, s, e)
    print("%.0f s" % (time.time() - t0))
