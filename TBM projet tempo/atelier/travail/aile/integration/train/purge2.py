import sys, numpy as np
W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "commun", W + "aile", W + "travail/aile/puits/ref"]
import cotes_aile as G, cams
from PIL import Image
from scipy.optimize import least_squares
np.set_printoptions(suppress=True, precision=2)
ph = np.asarray(Image.open(r"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/TBM940_D-FBNV_2025-09-24_dessous_train_sorti_4032.jpg").convert("RGB"), float)
def tache(x0, y0, x1, y1):
    w = ph[y0:y1, x0:x1].mean(2); fond = np.median(w); s = np.maximum(fond - w - 6, 0); yy, xx = np.mgrid[y0:y1, x0:x1]; m = s.sum(); c = np.array([(s * xx).sum() / m, (s * yy).sum() / m]) + .5; e = np.array([np.sqrt((s * (xx + .5 - c[0]) ** 2).sum() / m), np.sqrt((s * (yy + .5 - c[1]) ** 2).sum() / m)]); return c, e, fond, w.min()
def sur_peau(uv, cote):
    f = lambda q: (cams.proj("dt2", [[q[0], G.y_bas(q[0], q[1]), q[1]]], cote)[0] - uv); return least_squares(f, [80, -160]).x
for nom, b, cote, ref in (("purge exterieure, aile droite", (2142, 1375, 2182, 1394), -1, G.PURGES[0]), ("purge interieure, aile droite", (2370, 1562, 2404, 1592), -1, G.PURGES[1])):
    c, e, fond, mi = tache(*b); q = sur_peau(c, cote); print(nom, "centre px", c, "etalement", e, "fond %.0f min %.0f" % (fond, mi), "-> x %.2f a %.2f" % tuple(q), "modele", ref, "px du modele", cams.proj("dt2", [[ref[0], G.y_bas(*ref), ref[1]]], cote)[0])
# bord haut de la porte ouverte sur la photo : transition sombre -> clair le long de colonnes
J_ = G.de_ferme("porte_jambe")
for u in (2160, 2180, 2200, 2220, 2240, 2260):
    col = ph[1380:1420, u].mean(1); i = int(np.argmax(np.diff(col))); v = 1380 + i + 1
    X = np.linspace(-163, -150, 200); T = G.applique(J_, G.peau(np.full(200, 78.9), X, "b", 0)); p = cams.proj("dt2", T, -1); k = np.argmin(np.abs(p[:, 0] - u)); print("colonne", u, "bord photo v", v, "bord modele v %.1f" % p[k, 1], "ecart px %.1f" % (v - p[k, 1]), "a", X[k])
d = cams.proj("dt2", [[82.6, -19.5, -156], [82.6, -20.5, -156], [81.6, -19.5, -156]], -1); print("px pour 1 in vers le bas", d[1] - d[0], "pour 1 in vers le fuselage", d[2] - d[0])
