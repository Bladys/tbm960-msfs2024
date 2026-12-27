# multi.py sortie k "cam:x0,y0,x1,y1" ... : planche de zooms gradues
import sys; sys.path.insert(0, 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/arriere/outils')
from cam import *
L = []
for q in sys.argv[3:]:
    p = q.split(':'); n = p[0]; b = tuple(map(float, p[1].split(','))); k = float(p[2]) if len(p) > 2 else float(sys.argv[2]); im = gradue(photo(n, *b, k), b[0], b[1], k); ImageDraw.Draw(im).text((30, 24), n, fill=(255, 0, 0)); L.append(im)
# rangement en lignes de 1900 px
R, li, w = [], [], 0
for im in L:
    if w + im.width > 1900 and li: R.append(cote(li)); li, w = [], 0
    li.append(im); w += im.width + 6
R.append(cote(li)); o = cote(R, vertical=True); o.save(D + '/img/' + sys.argv[1]); print(sys.argv[1], o.size)
