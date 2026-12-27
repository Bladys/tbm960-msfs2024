import numpy as np, sys
from trc import *
from cotes_aile import PEAU, uv
c = cam("hegm")
L = dict(pied_gris=[(565,345),(500,450),(440,560),(390,650),(350,720),(312,830),(285,930),(262,1010),(245,1080),(240,1150)], bord_boudin=[(760,330),(700,420),(620,520),(560,620),(500,720),(450,820),(410,920),(390,1020),(385,1100),(388,1200)], bord_oreille=[(215,1058),(243,1000),(260,900),(300,740),(350,600),(400,460),(450,355),(520,250),(590,150)], joint_haut=[(450,352),(565,345),(760,330),(955,315)], mastic=[(200,1065),(220,1130),(240,1195)])
for n, Q in L.items():
    P = coupe(c, [(3300+x/2,1200+y/2) for x,y in Q], dans_aile, 60, 260)
    print(n)
    for q, p in zip(Q, P):
        x = p[0]; v = np.linspace(-12, 9, 4201); S = PEAU.point(np.stack([np.full(len(v), -x), v], 1)); k = np.argmin(np.hypot(S[:,1]-p[1], S[:,2]-p[2])); print("   ", q, "x %.2f y %.2f a %.2f v %.2f" % (*p, v[k]))
