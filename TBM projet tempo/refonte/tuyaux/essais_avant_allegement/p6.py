from plan import *
import neuf3 as N3, neuf2 as N2
def px(vue, pts, x):
    R = []
    for q in pts: o, d = rayon(vue, np.array(q, float)); t = (x - o[0]) / d[0]; p = o + t * d; R.append((round(float(p[1]), 2), round(float(p[2]), 2)))
    return R
for x in (15.0, 15.5, 16.0, 16.5, 17.0, 17.5):
    print("x %.1f 906" % x, px("906", [(816, 1290), (880, 1292), (950, 1287), (1180, 1280)], x), " 874", px("874", [(540, 1192), (560, 1190), (620, 1187), (690, 1180)], x))
# tirant dore et jambe
print("906 tirant", px("906", [(1215, 1280), (1330, 1289)], 17.0), px("906", [(1215, 1280), (1330, 1289)], 17.6))
