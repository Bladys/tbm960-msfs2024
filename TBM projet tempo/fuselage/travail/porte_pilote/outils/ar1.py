from relief_test import *
from cam980 import p980
np.set_printoptions(precision=2, suppress=True, linewidth=200)
def surf(s, e, d): q, w, t = au([s], e); return K.point(q, d)[0]
print("s : projection t980 de la crete theorique, et champ f_haut le long de e a d de la crete")
for s in (44, 48, 52, 55, 57, 58, 59, 60, 61, 62, 63, 64, 66):
    fs = np.array(FACE_S); o = np.argsort(fs[:, 0]); e, d = np.interp(s, fs[o, 0], fs[o, 1]), np.interp(s, fs[o, 0], fs[o, 2]); P = surf(s, e, d); r = [float(v[0]) for v in REL(P[None])]
    # silhouette reelle : parmi les points de la garniture a cette abscisse, le plus a droite dans l'image
    E, D = np.meshgrid(np.arange(-6, .5, .05), np.arange(-5, -.8, .05), indexing="ij"); q, w, t = au(np.full(E.size, s), 0); Q = K.point(q + E.reshape(-1, 1) * w, D.ravel()); f = f_haut(Q); m = f < 0; px = p980(Q[m]); i = px[:, 0].argmax()
    print(s, "crete", p980(P[None]).round(0)[0], "e %.2f d %.2f w %.2f wi %.2f D %.2f" % (r[3], r[2], r[4], r[12], r[10]), " max x image", px[i].round(0), "e %.2f d %.2f" % (E.ravel()[m][i], D.ravel()[m][i]))
