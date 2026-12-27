# controle_serre.py <serre_J.npz> [cote] : aucun pixel couvert par deux groupes d'ilots, distance entre groupes, remplissage
import sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ND
z = np.load(sys.argv[1]); C = int(sys.argv[2]) if len(sys.argv) > 2 else 4096; T, g = z["T"] * C, z["g"]; im = Image.new("I", (C, C), 0); d = ImageDraw.Draw(im); conflit = 0
od = np.argsort(g, kind="stable")
for i in od: d.polygon([tuple(p) for p in T[i].tolist()], fill=int(g[i]) + 1)
A = np.asarray(im); print("remplissage dessine : %.3f" % (A > 0).mean())
# distance entre deux groupes : pour chaque pixel vide, les deux groupes voisins les plus proches ; plus simple : epaissir de k pixels et compter les contacts entre groupes differents
for k in (1, 2, 3, 4, 5):
    n = 0
    for dy in range(-k, k + 1):
        for dx in range(0, k + 1):
            if max(abs(dx), abs(dy)) != k or (dx == 0 and dy < 0): continue
            a = A[max(0, dy):C + min(0, dy), dx:]; b = A[max(0, -dy):C + min(0, -dy), :C - dx]; n += int(((a != b) & (a > 0) & (b > 0)).sum())
    print("couples de pixels de groupes differents a %d pixel(s) : %d" % (k, n))
