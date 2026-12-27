from PIL import Image
import numpy as np
R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"; V = R + "travail/porte_pilote/vues/"
def prof(im, xs, y0, y1, l=5):
    A = np.asarray(im, float)
    for x in xs:
        c = A[y0:y1, x - l:x + l + 1].mean(1); print(x, "y%d:" % y0, " ".join("%d" % v for v in c.mean(1)))
print("330"); prof(Image.open(R + "recherche/portes/n330kt_ml_pil.jpg").convert("RGB"), range(20, 361, 34), 530, 575)
print("hls"); prof(Image.open(V + "hls_bas.jpg").convert("RGB"), (400, 500, 540, 600, 700, 800, 900, 960, 1000), 380, 480, 3)
