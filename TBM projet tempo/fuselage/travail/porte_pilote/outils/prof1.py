"""profils horizontaux de la photo t980 et du rendu, moyennes le long du montant arriere : position du pli chant / face"""
import numpy as np
from PIL import Image, ImageDraw
R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"; V = R + "travail/porte_pilote/vues/"
A = np.asarray(Image.open(R + "recherche/portes/t980_pilote_z.jpg").convert("RGB"), float); im = Image.open(V + "v980_v.png").convert("RGB"); B = np.asarray(im.resize((A.shape[1], A.shape[0]), 3), float)
def bord(I, y, x0, x1, seuil=60):          # premier x clair apres la bande noire
    l = I[y, x0:x1].mean(1); return l
H = 230; L = 4 * 190; o = Image.new("RGB", (2 * L + 20, H * 5), "white"); D = ImageDraw.Draw(o); x0, x1 = 60, 250
for r, yc in enumerate((130, 290, 350, 430, 500)):
    for k, I in enumerate((A, B)):
        # le montant penche : on suit la pente locale de la bande noire, relevee par le minimum de luminance entre x 60 et 130
        lig = []
        for y in range(yc - 14, yc + 15):
            l = I[y, :, :].mean(1); xb = 60 + int(np.argmin(l[60:135])) if yc > 200 else 0; lig.append(np.roll(I[y], -(xb - 100) if yc > 200 else 0, axis=0)[x0:x1])
        m = np.mean(lig, 0); X0 = k * (L + 20); Y0 = r * H
        for c, col in ((0, "red"), (1, "green"), (2, "blue")): D.line([(X0 + 4 * i, Y0 + H - 5 - m[i, c] * .85) for i in range(x1 - x0)], fill=col, width=2)
        for x in range(x0, x1, 10): D.line([(X0 + 4 * (x - x0), Y0), (X0 + 4 * (x - x0), Y0 + (12 if x % 50 == 0 else 5))], fill="black")
        D.text((X0 + 5, Y0 + 14), ("photo" if k == 0 else "rendu") + " y %d" % yc, fill="black")
o.save(V + "zz1.jpg", quality=90); print(o.size)
