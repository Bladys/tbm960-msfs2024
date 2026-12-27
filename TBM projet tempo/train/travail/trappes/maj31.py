F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"; s=open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
ech('A(extrusion([(x, max(y, .235 if k == 2 else .195)) for x, y in rentre(q, -.045)], -.135, e0 + .01, fin="mastic_noir"), a)',
    'A(extrusion(rogne(rentre(q, -.045), .235 if k == 2 else .195), -.135, e0 + .01, fin="mastic_noir"), a)')
ech('def fixes(c):\n','def rogne(P, y0):\n    """Partie d\'un contour au-dessus de la droite y = y0."""\n    R = []\n    for (x, y), (x_, y_) in zip(P, list(P[1:]) + [P[0]]):\n        if y >= y0: R.append((x, y))\n        if (y - y0) * (y_ - y0) < 0: R.append((x + (y0 - y) / (y_ - y) * (x_ - x), y0))\n    return R\n\n\ndef fixes(c):\n')
open(F,"w",encoding="utf-8").write(s); print("ecrit",len(s))
