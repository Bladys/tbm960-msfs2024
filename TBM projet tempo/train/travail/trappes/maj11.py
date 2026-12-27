# -*- coding: utf-8 -*-
import io
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"
s=io.open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:140]); s=s.replace(a,b)
# ferrure : un peu moins large, tete plate de l'axe a l'arriere (la bielle de direction y passe, train rentre), ecrou et goupille a l'avant
ech("adouci([(-1.15, 1.10), (-.395, 1.10), (-.395, 2.23), (.395, 2.23), (.395, 1.10), (1.15, 1.10), (1.15, 2.85), (-1.15, 2.85)], [.36, .36, 0, 0, .36, .36, .30, .30], 30)","adouci([(-1.02, 1.10), (-.345, 1.10), (-.345, 2.23), (.345, 2.23), (.345, 1.10), (1.02, 1.10), (1.02, 2.85), (-1.02, 2.85)], [.33, .33, 0, 0, .33, .33, .28, .28], 30)")
ech("for x0, x1 in ((.41, 1.25), (-1.25, -.41)):","for x0, x1 in ((.36, .96), (-.96, -.36)):")
ech("for x in (.785, -.785):","for x in (.68, -.68):")
ech('''A(revolution([(-1.62, 0), (-1.62, .10), (-1.30, .10), (-1.30, .135), (1.24, .135), (1.24, 0)], 10, "acier_nu") + tige(1.235, 1.36, .195, 12, "acier_nu") + revolution([(-1.32, 0), (-1.32, .215), (-1.24, .215), (-1.24, 0)], 12, "visserie") + hexa(.34, .16, -1.475, "acier_nu"), X)
    A(goupille((-1.52, 1.78, 1.80), (0, 1, 0), .44, "acier_nu"))''','''A(revolution([(-1.03, 0), (-1.03, .13), (-1.01, .17), (-.955, .17), (-.955, .135), (.99, .135), (.99, .10), (1.33, .10), (1.33, 0)], 12, "acier_nu") + revolution([(.95, 0), (.95, .215), (1.03, .215), (1.03, 0)], 12, "visserie") + hexa(.34, .16, 1.02, "acier_nu"), X)
    A(goupille((1.23, 1.78, 1.80), (0, 1, 0), .44, "acier_nu"))''')
ech("A(bloc(rect(.46, .42, .05, .04, 0, 90), -.33, .33,","A(bloc(rect(.46, .42, .05, .04, 0, 90), -.30, .30,")
ech("A(bloc([(-.33, .14), (.33, .14), (.33, .90), (.20, 1.04), (-.20, 1.04), (-.33, .90)], .10, .28","A(bloc([(-.30, .14), (.30, .14), (.30, .90), (.18, 1.04), (-.18, 1.04), (-.30, .90)], .10, .28")
# equerre : retour abaisse derriere, la bielle de liaison de la direction passe juste au-dessus
ech("(-3.90, .42), (-4.06, .58), (-4.06, 1.76), (-3.92, 1.90), (-3.385, 1.90)]","(-3.90, .42), (-4.06, .58), (-4.06, 1.32), (-3.90, 1.54), (-3.385, 1.84)]")
io.open(F,"w",encoding="utf-8",newline="\n").write(s); print("ecrit",len(s))
