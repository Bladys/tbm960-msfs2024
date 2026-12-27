# silhouette basse de la nacelle relevée sur les photos : bord le plus contrasté par colonne près de la silhouette du modèle
import numpy as np
from PIL import Image, ImageFilter
Image.MAX_IMAGE_PIXELS = None
V = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/equipement/"; I = "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/"
def profil(f, xs, y0, y1, lisse, sens):      # sens +1 : clair au-dessus, sombre dessous
    P = np.asarray(Image.open(f).convert("L").filter(ImageFilter.GaussianBlur(lisse)), float); R = []
    for x, a, b in zip(xs, y0, y1):
        c = P[int(a):int(b), int(x)]; g = np.diff(c) * -sens; k = int(np.argmax(g)); R.append((x, a + k + .5, g[k]))
    return np.array(R)
xs = np.arange(2972, 3090, 6); yl = np.interp(xs, [2972, 3091], [2122, 2053]); r = profil(I + "TBM900_N694PB_air_to_air_2015-07-21.jpg", xs, yl - 9, yl + 22, 1, 1); print("n694", r.round(1).tolist())
xs = np.arange(3300, 3372, 6); yl = np.interp(xs, [3300, 3372], [787, 797]); r = profil(I + "TBM980_AOPA_260115-3_air_dessus_avant_droite_4000.jpg", xs, yl - 8, yl + 10, 1, 1); print("a980", r.round(1).tolist())
