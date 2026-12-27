# -*- coding: utf-8 -*-
"""Pied et arete de la rampe basse plus vifs (la photo montre des lignes nettes), pied de la rampe avant aussi."""
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"
s=open(F,encoding="utf-8").read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
r("s1 = .05 / (r_ - f1); s2 = .05 / (p2 - e2)","s1 = .05 / (r_ - f1); s2, s3 = .03 / (p2 - e2), .025 / (p2 - e2)          # du cote du bord libre, l'arete et le pied sont vifs [P]")
r("e2 - .07, e2 + .05, p2 - .05, p2 + .07, uf - .13, uf]","e2 - .045, e2 + .03, p2 - .025, p2 + .035, uf - .13, uf]")
r("H, H, (1 - s2) * H, s2 * H, 0, 0, 0]","H, H, (1 - s2) * H, s3 * H, 0, 0, 0]")
r("(b(1.08), .21, None, 0, 1), (b(1.20), .21, None, .055, 1)","(b(1.14), .21, None, 0, 1), (b(1.19), .21, None, .040, 1)")
r("f = .05 * r * (.06 - m) / .12","f = .025 * r * (.025 - m) / .06")
r('''        cote, de = ("gauche", "G") if c > 0 else ("droite", "D")
''','''        cote = "gauche" if c > 0 else "droite"
''')
open(F,"w",encoding="utf-8",newline="\n").write(s); print(len(s))
