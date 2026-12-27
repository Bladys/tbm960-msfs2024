"""avap.py <dossier de rendus> <sortie> <largeur> cam:x0,y0,x1,y1 ... : photo | rendu, cote a cote"""
import sys; sys.path.insert(0, 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/arriere/outils')
from cam import *
import os
o = []; dos = sys.argv[1].split(','); L = float(sys.argv[3])
for q in sys.argv[4:]:
    n, b = q.split(':'); b = [float(v) for v in b.split(',')]; g = L / (b[2] - b[0]); p = photo(n, *b, g); r = [p]
    for d in dos:
        f = D + '/%s/m_%s.png' % (d, n)
        if not os.path.exists(f): continue
        im = Image.open(f).convert('RGB'); k = im.width / CAM[n]['taille'][0]; r.append(im.crop([int(v * k) for v in b]).resize(p.size, 3))
    o.append(cote(r))
W_ = max(i.width for i in o); H_ = sum(i.height + 6 for i in o); s = Image.new('RGB', (W_, H_), 'white'); y = 0
for i in o: s.paste(i, (0, y)); y += i.height + 6
s.save(D + '/img/' + sys.argv[2]); print(sys.argv[2], s.size)
