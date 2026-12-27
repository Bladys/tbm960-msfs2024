# -*- coding: utf-8 -*-
"""maj22 : le cordon couvre le pan coupe du pied de rampe sans s'y noyer."""
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"; s=open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
ech('''m, w1 = .012 * (-1) ** n * (w > .1), w * .45; P += [[pt(c, u, v, -a) for u, v in ((u0 - w1, LEVRE + r * w1 + .008), (u0 + .05 * w + m, LEVRE + .10 * w + .024), (u0 + w * .8 + m, LEVRE + .005), (u0, LEVRE - .03))]]''',
'''m, w1 = .012 * (-1) ** n * (w > .1), max(w * .45, .052); f = .05 * r * (.06 - m) / .12; P += [[pt(c, u, v, -a) for u, v in ((u0 - w1, LEVRE + r * w1 + .003), (u0 + .01 + m, LEVRE + f + .012 + .07 * w), (u0 + max(w * .8, .072) + m, LEVRE + .002), (u0, LEVRE - .03))]]''')
ech('[.03, .08, .10, .08, .11, .08, .10, .07, .09, .07, .08, .06, .07, .03]','[.03, .09, .14, .08, .15, .08, .13, .07, .12, .07, .10, .06, .09, .03]')
open(F,"w",encoding="utf-8").write(s); print("ecrit",len(s))
