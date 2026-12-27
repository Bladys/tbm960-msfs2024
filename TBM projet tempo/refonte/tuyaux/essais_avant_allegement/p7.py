from plan import *
def px(vue, pts, x):
    R = []
    for q in pts: o, d = rayon(vue, np.array(q, float)); t = (x - o[0]) / d[0]; p = o + t * d; R.append((round(float(p[1]), 2), round(float(p[2]), 2)))
    return R
for x in (12.5, 13.0, 13.5, 14.0, 14.5, 15.0):
    print("x %.1f 906" % x, px("906", [(1066, 530), (1200, 545), (1325, 560)], x), " 865d", px("865d", [(40, 722), (140, 742), (225, 765)], x), "avant 906", px("906", [(387, 666), (450, 687), (520, 705), (587, 720), (631.5, 679), (668.5, 642)], x))
