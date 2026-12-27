# -*- coding: utf-8 -*-
import re, io
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"
s=io.open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
ech("pas_u, pas_s = .325, .375; rh = pas_u / 1.5; pts, num, aretes = [], {}, set(); nt = len(tour)","pas_s = .375; pas_u = pas_s * math.sqrt(3) / 2; rh = pas_u / 1.5; pts, aretes, nt = [], set(), len(tour)          # maille hexagonale de 3/8 de pouce")
ech('''        cle = (round(x, 3), round(y, 3)); e = marge(x, y)
        if e <= .045: return None
        if cle not in num: num[cle] = nt + len(pts); pts.append((x, y, d * min(1.0, (e - .02) / .10)))
        return num[cle]
''','''        e = marge(x, y); deja = [k for k, q in enumerate(pts) if math.dist(q[:2], (x, y)) < .01]
        if e <= .045: return None
        if not deja: deja = [len(pts)]; pts.append((x, y, d * min(1.0, (e - .02) / .10)))
        return nt + deja[0]
''')
ech("rangs de cuvettes espaces de 0,325 le long du bord","rangs de cuvettes espaces de 0,325 le long du bord")
io.open(F,"w",encoding="utf-8",newline="\n").write(s); print("ok",len(s))
