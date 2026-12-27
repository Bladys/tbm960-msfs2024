from plan import *
def px(vue, pts, x):
    R = []
    for q in pts: o, d = rayon(vue, np.array(q, float)); t = (x - o[0]) / d[0]; p = o + t * d; R.append((round(float(p[1]), 2), round(float(p[2]), 2)))
    return R
o, d = rayon("906", np.array([1282., 1310.])); print("camera 906", o, d)
for x in (18.0, 18.5, 19.0, 19.5, 19.95, 20.5):
    print("x %.2f  bord gauche (y, s)" % x, px("906", [(1325, 1165), (1290, 1205), (1265, 1250), (1232, 1310), (1200, 1400), (1180, 1440)], x), " coin caisson", px("906", [(1330, 1165), (1345, 1440)], 22.7), " n162", px("906", [(1180, 1280)], x - 3))
# contour du haut de la gaine : points du dessus (tangente horizontale)
