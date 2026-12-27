import sys; sys.dont_write_bytecode = True
from atelier import *
def px(vue, q, x): o, d = rayon(vue, np.array(q, float)); k = (x - o[0]) / d[0]; p = o + k * d; return p[1:]
print("bord arriere et joint, a x donne : (y, s)")
for x in (12.0, 12.5, 13.0, 13.5, 14.0, 14.5, 15.0, 15.5, 16.0):
    print(x, "arriere 877", px("877", (676, 915), x).round(2), "906", px("906", (1344, 765), x).round(2), "865g", px("865g", (949, 870), x).round(2), "| joint 877", px("877", (661, 915), x).round(2), "906", px("906", (1325, 768), x).round(2), "865g", px("865g", (930, 868), x).round(2), "874", px("874", (955, 795), x).round(2), "| haut 865g", px("865g", (910, 841), x).round(2), "bas 906", px("906", (1310, 786), x).round(2), "874", px("874", (930, 813), x).round(2))
