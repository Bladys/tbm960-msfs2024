from PIL import Image
import numpy as np
R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"; V = R + "travail/porte_pilote/vues/"
A = np.asarray(Image.open(R + "recherche/portes/t980_pilote_z.jpg").convert("RGB"), float)
print("t980 (R moyen ; V)")
for x in (215, 260, 300, 340, 370, 390, 400, 415, 430, 445, 460, 475, 490, 500, 508, 514, 519):
    y0 = {215: 530, 260: 540, 300: 545, 340: 555, 370: 562}.get(x, 570); c = A[y0:y0 + 45, x - 2:x + 3].mean(1); print(x, "y%d:" % y0, " ".join("%d" % v for v in c.mean(1)))
