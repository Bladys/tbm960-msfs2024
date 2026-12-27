# -*- coding: utf-8 -*-
import io
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"
s=io.open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:140]); s=s.replace(a,b)
# languette de bielle : la bielle bascule de 28 degres dans la chape quand la porte se ferme
ech("A(bloc(rect(.46, .42, .05, .04, 0, 90), -.36, .36, c=.02, fin=BLANC, bas=.02)","A(bloc(rect(.46, .42, .05, .04, 0, 90), -.33, .33, c=.02, fin=BLANC, bas=.02)")
ech("A(bloc([(-.39, .14), (.39, .14), (.39, .90), (.25, 1.04), (-.25, 1.04), (-.39, .90)], .10, .28","A(bloc([(-.33, .14), (.33, .14), (.33, .90), (.20, 1.04), (-.20, 1.04), (-.33, .90)], .10, .28")
# noeuds fixes : noir du cote qui se voit dehors, blanc du cote du puits
ech("A(peint(extrusion(n, -b1, -b0, fin=BLANC), lambda x, y, z: x + y < .06, NOIR), a, \"UVD\")","A(peint(extrusion(n, -b1, -b0, fin=BLANC), lambda x, y, z: (x < .04 and x + y < .06) or y < -.12, NOIR), a, \"UVD\")")
# pied de la lame fixe avant aminci au droit du joint, qu'il touchait portes fermees ; centre du tube a sa cote mesuree
ech("[(-2.62, ht), (-2.16, .50), (-2.24, .38)] if c > 0 else [(-2.24, ht), (-2.36, .52), (-2.48, .38)]) + [(-2.95, .38), (-2.95, .205)]","[(-2.62, ht), (-2.16, .50), (-2.24, .205)] if c > 0 else [(-2.24, ht), (-2.36, .52), (-2.40, .205)])")
ech('''        A(bloc(q, -.04, .03, c=.018, fin=BLANC), a); A(extrusion(rentre(q, -.045), -.135, -.03, fin="mastic_noir"), a)
''','''        A(bloc(q, -.04, .03, c=.018, fin=BLANC), a); A(extrusion(rentre(q, -.045), -.135, -.03, fin="mastic_noir"), a)
        if k == 0: A(bloc([(-2.10, .205), (-2.10, .36), (-2.95, .36), (-2.95, .205)], -.06, -.012, c=.012, fin=BLANC), a)
''')
ech("R_ = lambda r, z: [(.085 + r * math.cos(2 * math.pi * i / n)","R_ = lambda r, z: [(.115 + r * math.cos(2 * math.pi * i / n)"); ech("math.hypot(x - .085, y - .385) < .13","math.hypot(x - .115, y - .385) < .13")
io.open(F,"w",encoding="utf-8",newline="\n").write(s); print("ecrit",len(s))
