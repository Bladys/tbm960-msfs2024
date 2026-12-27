"""t980 : lignes (e, d) le long du pan oblique, tracees sur la photo ; python obl1.py x0 y0 x1 y1 k sortie e,d ..."""
import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()): from pts25 import *
from PIL import Image, ImageDraw
x0, y0, x1, y1, k = map(float, sys.argv[1:6]); I = Image.open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/recherche/portes/t980_pilote_z.jpg").convert("RGB").crop((int(x0), int(y0), int(x1), int(y1))); I = I.resize((int(I.width * k), int(I.height * k)), 3).point(lambda v: int(255 * (v / 255) ** .8)); D = ImageDraw.Draw(I)
S = np.arange(72, 100.1, .25); q, w, _ = au(S)
for j, a in enumerate(sys.argv[7:]):
    e, d = map(float, a.split(",")); P = (p980(K.point(q + e * w, d)) - [x0, y0]) * k; c = ["red", "yellow", "lime", "cyan", "magenta", "white"][j % 6]; D.line([tuple(p) for p in P], fill=c)
    for s, p in zip(S, P):
        if s == int(s) and int(s) % 2 == 0: D.ellipse((p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3), outline=c); D.text((p[0] + 4, p[1] - 10), "%d" % s, fill=c)
I.save("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/porte_pilote/vues/" + sys.argv[6], quality=92); print(I.size)
