from plan import *
def px(vue, pts, x):
    R = []
    for q in pts: o, d = rayon(vue, np.array(q, float)); t = (x - o[0]) / d[0]; p = o + t * d; R.append((round(float(p[1]), 2), round(float(p[2]), 2)))
    return R
for x in (17.0, 17.4, 17.8, 18.2):
    print("x %.1f  906 (y, s)" % x, px("906", [(1197, 871), (1183.7, 983.7), (1121.4, 1330.6), (1107, 1463)], x), " 874", px("874", [(812.4, 1124.8), (774.3, 1286.7)], x))
print("L(1.95,-1.6,.9)", np.round(PA._l(QN_, 1.95, -1.6, .9), 2))
