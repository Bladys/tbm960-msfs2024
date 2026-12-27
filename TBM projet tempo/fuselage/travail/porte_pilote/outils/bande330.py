"""bande redressee de n330 : abscisse s en largeur (graduee), ecart e au contour en hauteur (de e0 en haut a e1 en bas), a la profondeur d fixe ou d_tube : python bande330.py s0 s1 e0 e1 d|tube sortie [photo|rendu]"""
import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()): from pts25 import *
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates
s0, s1, e0, e1 = (float(v) for v in sys.argv[1:5]); dq = sys.argv[5]; V = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/porte_pilote/vues/"
I = np.asarray(Image.open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/recherche/portes/n330kt_ml_pil.jpg" if (sys.argv + [""] * 8)[7] != "rendu" else V + "v330.png").convert("RGB").resize((960, 1560), 3), float)
S_ = np.linspace(s0, s1, 1500); E_ = np.linspace(e0, e1, 420); q, w, _ = au(S_); d = np.array([float(Q.d_tube(s)) for s in S_]) if dq == "tube" else np.full(len(S_), float(dq)); B = np.zeros((420, 1500, 3))
for i, e in enumerate(E_):
    p = p330(K.point(q + e * w, d)); B[i] = np.stack([map_coordinates(I[:, :, c], [p[:, 1], p[:, 0]], order=1, mode="constant") for c in range(3)], 1)
o = Image.fromarray(B.clip(0, 255).astype(np.uint8)); D = ImageDraw.Draw(o)
for s in np.arange(math.ceil(s0), s1): X = (s - s0) / (s1 - s0) * 1500; D.line([(X, 0), (X, 10)], fill="red"); D.text((X + 2, 8), "%d" % s, fill="red")
for e in np.arange(math.ceil(e0 * 5) / 5 if e0 < e1 else math.floor(e0 * 5) / 5, e1, .2 if e1 > e0 else -.2): Y = (e - e0) / (e1 - e0) * 420; D.line([(0, Y), (14 if abs(e * 2 - round(e * 2)) < .01 else 7, Y)], fill="red"); D.text((16, Y - 5), "%.1f" % e, fill="red")
o.save(V + sys.argv[6], quality=93)
