from plan import *
def px(vue, pts, x):
    R = []
    for q in pts: o, d = rayon(vue, np.array(q, float)); t = (x - o[0]) / d[0]; p = o + t * d; R.append((round(float(p[1]), 2), round(float(p[2]), 2)))
    return R
for v, p in (("865d", (13.9, 4.5, 50.5)), ("906", (13.9, 4.5, 49.0)), ("874", (13.9, 4.5, 48.0)), ("906", (17.0, -6.5, 46.0)), ("906", (19.95, -5, 54.2))):
    q = PA.V(*p); a = [np.asarray(pix(v, (q + np.array((0, e, 0)))[None])[0], float).ravel()[:2] for e in (-1, 1)]; b = [np.asarray(pix(v, (q + np.array((0, 0, e)))[None])[0], float).ravel()[:2] for e in (-1, 1)]; print(v, p, "px par pouce en hauteur %.1f, en longueur %.1f" % (np.linalg.norm(a[1] - a[0]) / 2, np.linalg.norm(b[1] - b[0]) / 2), np.round(a, 0).tolist())
print("dessus et dessous, plan x")
for x in (13.0, 13.5, 14.0):
    print(x, "865d haut", px("865d", [(40, 668), (100, 693), (150, 705)], x), "bas", px("865d", [(40, 795), (100, 828), (150, 835)], x)); print("    906 haut", px("906", [(1050, 485), (1130, 495), (1230, 503), (1340, 510)], x)); print("    874 haut", px("874", [(780, 537), (880, 556), (950, 572)], x))
