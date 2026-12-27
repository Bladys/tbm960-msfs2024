# -*- coding: utf-8 -*-
"""Charnieres du milieu et de l'arriere ramenees a 3,05 in (video 1820, z1ljcq, piece de TBM 700), dans l'etendue de K ; plaque gauche en biais ; goujon gauche plus fin ; interieur du joint noir."""
import io
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"
s=io.open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:150]); s=s.replace(a,b)
ech("CH = [tuple(A0 - (A0 - A9) * f for f in h) for h in K.CHARNIERES]; CH[0] = (A0, A0 - 2.50)             # bouts avant et arriere des trois charnieres ; celle de l'avant s'arrete avec sa lame, 2,5 in et non 3,1 comme dans les cotes [P] [V]",
    "_f = [tuple(A0 - (A0 - A9) * f for f in h) for h in K.CHARNIERES]; _m = sum(_f[1]) / 2; CH = [(A0, A0 - 2.50), (_m + 1.525, _m - 1.525), (_f[2][1] + 2.97, _f[2][1] - .08)]             # bouts avant et arriere des trois charnieres, dans l'etendue des cotes communes mais plus courtes qu'elle : 2,5 in devant, 3,05 in au milieu et derriere [P] [V] [C]")
ech("H_NOEUD, R_NOEUD = (.32, .30, .30), (.17, .18, .18)","H_NOEUD, R_NOEUD = (.32, .32, .32), (.17, .18, .18)")
ech("for a in (-82.2, -82.8, -83.36, -84.1, -84.9)]","for a in (-82.66, -83.0, -83.45, -84.1, -84.72)]")
ech("for x in (.42, l / 2, l - .42):","for x in (.385, l / 2, l - .385):")
ech("else: q = adouci([(.20, .215), (.20, ht), (-3.60, ht), (-3.60, .215)], [.43] * 4)","else: q = adouci([(.10, .215), (.10, ht), (-l - .06, ht), (-l - .06, .215)], [.43] * 4)")
ech("(-.24, -3.16))[k]:","(.975 - l / 2, -.975 - l / 2))[k]:")
ech("LATTES = [(-47.47, -62.65), (-66.72, -73.40), (-73.50, -81.27)]","LATTES = [(-47.47, CH[1][0] + .15), (CH[1][1] - .12, -73.60), (-73.70, CH[2][0] + .15)]")
ech("VIS_LATTE = [np.linspace(-47.93, -62.36, 15), np.linspace(-67.05, -73.10, 6), np.linspace(-73.80, -80.87, 6)]          # pas de 1,03 devant (mesure 1,02 a 1,07 sur le 960 et 1,05 sur un 900), 1,21 puis 1,41 derriere [P] [V]",
    "VIS_LATTE = [np.linspace(-47.93, LATTES[0][1] + .30, 15), np.linspace(LATTES[1][0] - .36, -73.25, 6), np.linspace(-74.05, LATTES[2][1] + .40, 6)]          # quinze vis au pas de 1,06 devant (mesure 1,02 a 1,07 sur le 960 et 1,05 sur un 900), deux fois six derriere [P] [V]")
ech("for a0, a1 in ((-47.33, -62.68), (-66.69, -81.29)):","for a0, a1 in ((-47.33, CH[1][0] + .12), (CH[1][1] - .09, CH[2][0] + .13)):")
ech("enumerate(((-47.56, -62.65),) + tuple(LATTES[1:]))","enumerate(((-47.56, LATTES[0][1]),) + tuple(LATTES[1:]))")
ech("math.hypot(x - .115, y - .385) < .105","math.hypot(x - .115, y - .385) < .122")
ech("[(-2.98, ht), (-2.30, .60), (-2.18, .50), (-2.18, .205)] if c > 0","[(-3.55, ht), (-3.02, .62), (-2.18, .60), (-2.18, .205)] if c > 0")
a=s.index("    A = lambda p, at=(0, 0, 0): pose(p, c, A0, \"UDV\", at, False); T = (.12, -2.0, 0)"); b=s.index("def equerre():")
s=s[:a]+'''    A = lambda p, at=(0, 0, 0): pose(p, c, A0, "UDV", at, False); g = c > 0; T = (.09 if g else .12, -2.0, 0); f = (BRUNI, "acier_phosphate") if g else ("cadmium_jaune", BRUNI); r = .052 if g else .088          # plus fin a gauche
    return A(bloc([(.01, -1.72), (.01, -1.94), (.06, -2.11), (.15, -2.13), (.205, -2.06), (.205, -1.90)], 1.0, 1.05, c=.015, fin=BLANC)) + A(hexa(1.93 * r, .23, 0, f[0]).T(rot("X", 180)), (*T[:2], .56)) + A(revolution([(.55, 0), (.55, r), (.77, r), (.77, .57 * r), (1.06, .57 * r), (1.06, 0)], 9, f[1]), T)


'''+s[b:]
io.open(F,"w",encoding="utf-8",newline="\n").write(s); print("ecrit",len(s))
