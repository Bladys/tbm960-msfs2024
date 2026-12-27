# -*- coding: utf-8 -*-
"""vitrine.py nom=ox,oy,oa,vx,vy,va,g ... sortie=x.png : la coque et ses voisins en teintes unies vraisemblables, sans textures ; pieces de porte fixes comprises"""
import sys; from jours import *
from loupe import neuve
from PIL import Image
COUL = dict(planche_cotes=(58, 56, 60), planche_centre=(58, 56, 60), console=(62, 60, 63), volants=(40, 40, 43), sieges=(196, 178, 150), plafond=(74, 73, 76), g3000=(18, 20, 26))
def scene():
    M = coque(); V = np.load("voisins.npz")
    for z, c in COUL.items():
        if z + "|v" in V.files: M.append((V[z + "|v"], V[z + "|t"], c))
    M.append((np.array([(-20.6, 9.6, -112.3), (20.6, 9.6, -112.3), (20.6, 17.4, -111.5), (-20.6, 17.4, -111.5)]), np.array([(0, 1, 2, 3), (3, 2, 1, 0)]), (18, 20, 26)))
    return M + neuve()
if __name__ == "__main__":
    so = [a[7:] for a in sys.argv if a.startswith("sortie=")][0]; M = scene(); L, H = 1500, 950
    for a in sys.argv[1:]:
        if a.startswith("sortie=") or "=" not in a: continue
        n, v = a.split("="); v = [float(x) for x in v.split(",")]; f = so.replace(".png", "_%s.png" % n); rend(M, camera(v[:3], v[3:6], v[6]), 2 * L, 2 * H, f, ciel=(.80, .86, .93), lisse=40); Image.open(f).convert("RGB").resize((L, H), Image.LANCZOS).save(f); print(f)
