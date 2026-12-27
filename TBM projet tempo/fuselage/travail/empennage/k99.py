# k99.py : bouts d'emplanture des profondeurs projetés sur la vue arrière N2PD (et de profil) : ligne dessus, ligne dessous, coins ; -> ref/q5.jpg
import sys, numpy as np
from k39 import cam, SRC
from sansblender import E
from PIL import Image, ImageDraw
sys.path.insert(0, "../../src")
import mouv_fus_empennage as M, cotes_fuselage as F
def droite(A, cote, deg):
    A = np.asarray(A, float) * (cote, 1, 1); k = "G" if cote > 0 else "D"
    R = M.pose({}, dict(direction=0, profondeur=deg, tab_dir=0, tab_prof=0))["QUEUE_PROFONDEUR_" + k]; return F.applique(R, A)
def bord(xh, xb, a):
    x = np.interp(-a, [383, 386, 400.2], xh); z = np.interp(-a, [383, 386, 400.2], xb); return np.stack([x, M.y_plan(x, a, 1), a], 1), np.stack([z, M.y_plan(z, a, -1), a], 1)
if __name__ == "__main__":
    vue, deg, x0, y0, x1, y1, cote = sys.argv[1], float(sys.argv[2]), *map(float, sys.argv[3:7]), int(sys.argv[7]); xh = [float(t) for t in sys.argv[8].split("/")]; xb = [float(t) for t in sys.argv[9].split("/")]
    P, c = cam(vue); I = Image.open("../../recherche/empennage/photos/" + SRC[vue]).convert("RGB"); k = I.size[0] / c["w"]; w = 1600; s = w / (x1 - x0); h = int((y1 - y0) * s)
    im = I.transform((w, h), Image.EXTENT, (x0, y0, x1, y1), Image.BICUBIC).point(lambda t: int(255 * (t / 255) ** .6)); d = ImageDraw.Draw(im); a = np.linspace(-382.0, float(M.bf_plan(2.0)), 40)
    for q, col in ((bord(xh, xb, a)[0], (255, 0, 0)), (bord(xh, xb, a)[1], (0, 255, 0)), (bord([3.42, 3.35, 3.05], [3.42, 3.35, 2.05], a)[0], (255, 255, 0)), (bord([3.42, 3.35, 3.05], [3.42, 3.35, 2.05], a)[1], (0, 200, 255))):
        u = P(droite(q, cote, deg)) * k; u = (u - (x0, y0)) * s; d.line([tuple(t) for t in u], fill=col, width=2)
        for t in range(-400, -381, 2): i = int(np.argmin(abs(a - t))); d.ellipse([u[i, 0] - 3, u[i, 1] - 3, u[i, 0] + 3, u[i, 1] + 3], outline=col)
        print(col, np.round(u[-1] / s + (x0, y0), 1))
    im.save("ref/q5.jpg", quality=92)
