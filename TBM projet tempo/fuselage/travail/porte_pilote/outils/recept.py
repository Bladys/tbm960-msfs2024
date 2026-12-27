"""photo ouverte (ho|dh) : abscisses portees sur l'habillage fixe, a la profondeur d ; python recept.py z s0 s1 d k sortie"""
import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()): from pts2 import *; import commun as CO
import pieces_fus_porte_pilote as Q
from PIL import Image, ImageDraw
z, s0, s1, d, k, nom = sys.argv[1], *map(float, sys.argv[2:6]), sys.argv[6]; I = Image.open(CO.ZOOM[z][1]).convert("RGB")
def pt(s, d): h = habit(np.array([s]))[0]; q, w, _ = au([s]); return CO.projz(z, K.point(q + np.interp(-d, -h[:7, 1], h[:7, 0]) * w, d))[0]
S = np.arange(s0, s1 + .01, .5); P = np.array([pt(s, d) for s in S]); lo, hi = P.min(0) - 60, P.max(0) + 60; I = I.crop(tuple(int(v) for v in (*lo, *hi))).resize((int((hi[0] - lo[0]) * k), int((hi[1] - lo[1]) * k)), 3); I = I.point(lambda v: int(255 * (v / 255) ** .7)); D = ImageDraw.Draw(I)
for s in S:
    a, b = [(pt(s, x) - lo) * k for x in (d + .5, d - .5)]; D.line([tuple(a), tuple(b)], fill="red" if s == int(s) else "yellow", width=1)
    if s == int(s): D.text(tuple(b), "%d" % s, fill="red")
for x in (d, ): D.line([tuple((pt(s, x) - lo) * k) for s in S], fill="lime")
I.save("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/porte_pilote/vues/" + nom, quality=92); print(I.size, lo)
