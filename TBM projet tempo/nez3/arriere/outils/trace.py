"""trace.py sortie.png k cam:x0,y0,x1,y1 cx cy R1/a1 R2/a2 ... : cercles d'axe parallele a l'avion sur la photo"""
import sys; sys.path.insert(0, 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/arriere/outils')
from cam import *
from PIL import Image, ImageDraw
th = np.linspace(0, 2 * np.pi, 181); COL = ['yellow', 'cyan', 'lime', 'magenta', 'red', 'orange', 'white']
n, b = sys.argv[3].split(':'); box = tuple(int(v) for v in b.split(',')); k = float(sys.argv[2]); c = float(sys.argv[4]), float(sys.argv[5])
im = photo(n, *box, k); im = (im if isinstance(im, Image.Image) else Image.fromarray(im)).convert('RGB'); d = ImageDraw.Draw(im)
for j, q in enumerate(sys.argv[6:]):
    R, a = (float(v) for v in q.split('/')); P = np.stack([c[0] + R * np.sin(th), c[1] + R * np.cos(th), np.full(181, a)], 1); U = proj(n, P)[:, :2]
    d.line([((u - box[0]) * k, (v - box[1]) * k) for u, v in U], fill=COL[j % 7], width=1); d.text(((U[20 + 6 * j, 0] - box[0]) * k, (U[20 + 6 * j, 1] - box[1]) * k), q, fill=COL[j % 7])
im.save('C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/arriere/img/' + sys.argv[1])
