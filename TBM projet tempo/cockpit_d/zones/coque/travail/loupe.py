# -*- coding: utf-8 -*-
"""loupe.py nom=ox,oy,oa,vx,vy,va,g ... [ext] [vois] : vues libres de la coque (nappes.npz), planche de vignettes images/loupe.png"""
import sys; from jours import *
from PIL import Image, ImageDraw
def neuve():
    z = np.load("porte_refonte.npz"); c = lambda n: (205, 198, 182) if "CLAIR" in n else ((60, 60, 62) if "GRIS" in n else (150, 150, 155)); return [(z[k], z[k[:-1] + "t"], c(k)) for k in z.files if k.endswith("|v")]
def main(A, sortie="images/loupe.png", L=760, H=520, col=2):
    q = [a[5:].split("+") for a in A if a.startswith("seul=")]; li = ([float(a[6:]) for a in A if a.startswith("lisse=")] or [35])[0]; so = ([a[7:] for a in A if a.startswith("sortie=")] or [sortie])[0]; A = [a for a in A if not a.startswith(("seul=", "lisse=", "sortie="))]; sortie = so; M = coque("h" if "haute" in A else "b", seul=q[0] if q else None); M += voisins() if "vois" in A else []; M += neuve() if "neuve" in A else []; M += [e[:3] for e in exterieur() if "sansverre" not in A or e[2] != (150, 190, 235)] if "ext" in A else []; I = []
    for a in A:
        if "=" not in a: continue
        n, v = a.split("="); v = [float(x) for x in v.split(",")]; rend(M, camera(v[:3], v[3:6], v[6]), L, H, D + "images/_l.png", ciel=(1, 0, .9) if "ext" in A else (.75, .82, .92), deux="ext" in A, lisse=li); im = Image.open(D + "images/_l.png").convert("RGB").copy(); ImageDraw.Draw(im).text((6, 4), n, fill=(255, 255, 0)); I.append(im)
    W = Image.new("RGB", (L * min(col, len(I)), H * ((len(I) + col - 1) // col)))
    for k, im in enumerate(I): W.paste(im, ((k % col) * L, (k // col) * H))
    W.save(D + sortie)
if __name__ == "__main__": main(sys.argv[1:])
