# -*- coding: utf-8 -*-
"""trace des lignes (e, d) du contour sur une photo calee : python trace980.py t980|n330 x0,y0,x1,y1 k sortie e,d,couleur ..."""
from relief_test import *
from PIL import Image, ImageDraw
import cam980, cam330
W0 = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"
def trace(qui, cadre, k, sortie, lignes, pts=()):
    pj, f = (cam980.p980, "t980_pilote_z.jpg") if qui == "t980" else (cam330.p330, "n330kt_ml_pil.jpg"); im = Image.open(W0 + "recherche/portes/" + f).convert("RGB").crop(cadre); im = im.resize((int(im.width * k), int(im.height * k)), 3); g = ImageDraw.Draw(im); s = np.arange(0, TOUR + .3, .3)
    for e, d, c in lignes:
        p = (pj(K.point(au(s, e)[0], d)) - cadre[:2]) * k; g.line([tuple(v) for v in p], fill=c, width=1)
        for v in range(0, 120, 10):
            i = int(v / .3); g.text(tuple(p[i]), str(v), fill=c)
    for P, c in pts:
        p = (pj(np.array([P])) - cadre[:2]) * k; x, y = p[0]; g.ellipse((x - 4, y - 4, x + 4, y + 4), outline=c)
    im.save(W0 + "travail/porte_pilote/vues/" + sortie, quality=92); print(im.size)
if __name__ == "__main__":
    q, c, k, s = sys.argv[1:5]; trace(q, tuple(map(int, c.split(","))), float(k), s, [(float(a.split(",")[0]), float(a.split(",")[1]), a.split(",")[2]) for a in sys.argv[5:]])
