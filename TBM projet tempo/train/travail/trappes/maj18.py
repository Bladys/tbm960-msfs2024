# -*- coding: utf-8 -*-
"""Charnieres du milieu et de l'arriere relues en grand sur z1ljcq et kg2lec : petites vis sombres sur la lame de porte ; platine fixe arriere au ras des noeuds, plus longue, deux gros domes noirs ; platine du milieu noire (la photo n'y montre rien de clair)."""
import io
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"
s=io.open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:150]); s=s.replace(a,b)
ech("""            if k == 1: A(vis(.15, .06, 8, "acier_phosphate"), a, at=(.66, -x, .182))
            else: A(mastic(.21, .07) + boulon(.31, .15, .085, .07, "acier_phosphate"), a, at=(.66, -x, .182))
""","""            A(vis(.13, .05, 9, "acier_phosphate"), a, at=(.66, -x, .182))                                                                           # petites tetes sombres [V]
""")
ech("l = a - a1; r = R_NOEUD[k]; ht = (1.25, 1.05 if c > 0 else .78, 1.10)[k]; vt = .42 if k == 2 else .27",
    "l = a - a1; r = R_NOEUD[k]; ht = (1.25, 1.05 if c > 0 else .78, 1.10)[k]; vt = .42 if k == 2 else .27; e0, e1 = (.08, .15) if k == 2 else (-.04, .03)          # derriere, la platine est au ras des noeuds et de la lame ouverte [V]")
ech("t0, t1 = math.degrees(math.acos(-.035 / r)), 360 + math.degrees(math.acos(.022 / r)); n = [(-.035, vt)] + cercle(0, 0, r, 11, t0, t1) + [(.022, vt)]",
    "t0, t1 = math.degrees(math.acos((e0 + .005) / r)), 360 + math.degrees(math.acos((e1 - .008) / r)); n = [(e0 + .005, vt)] + cercle(0, 0, r, 11, t0, t1) + [(e1 - .008, vt)]")
ech("else: q = adouci([(.10, .215), (.10, ht), (-l - .06, ht), (-l - .06, .215)], [.43] * 4)","else: q = adouci([(.22, .215), (.22, ht), (-l - .23, ht), (-l - .23, .215)], [.43] * 4)")
ech("A(bloc(q, -.04, .03, c=.018, fin=BLANC), a); A(extrusion(rentre(q, -.045), -.135, -.03, fin=\"mastic_noir\"), a)",
    "A(bloc(q, e0, e1, c=.018, fin=\"interieur_noir\" if k == 1 else BLANC), a); A(extrusion(rentre(q, -.045), -.135, e0 + .01, fin=\"mastic_noir\"), a)")
ech("(.975 - l / 2, -.975 - l / 2))[k]:","(-.26, .26 - l))[k]:")
ech("A(mastic(.34, .10, 10) + boulon(.46, .22, .13, .12, \"acier_phosphate\"), a, at=(x, .66, .03))","A(mastic(.27, .10, 12) + boulon(.36, .17, .10, .08, \"acier_phosphate\"), a, at=(x, .66, e1))")
ech("(CH[1][1] - .09, CH[2][0] + .13)):","(CH[1][1] - .09, CH[2][0] + .28)):")
io.open(F,"w",encoding="utf-8",newline="\n").write(s); print("ecrit",len(s))
