# -*- coding: utf-8 -*-
import io
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"
s=io.open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:140]); s=s.replace(a,b)
# avancee du plateau vers la charniere au droit de la ferrure : bords en S
ech('''    X = [66.68, 67.5, 71.0, 71.8]; f1 = np.interp(-a, X, [1.15, .90, .90, 1.15]); r1 = np.interp(-a, X, [1.56, 1.12, 1.12, 1.56])      # le plateau avance vers la charniere au droit de la ferrure [V]
''','''    t = min(max((-a - 66.68) / .82, 0.0), max((71.8 + a) / .82, 0.0), 1.0); s = t * t * (3 - 2 * t); f1, r1 = 1.15 - .25 * s, 1.56 - .44 * s      # le plateau avance vers la charniere au droit de la ferrure, par un bord en S [V]
''')
ech('return f1, r1, float(h), float(np.interp(-a, X, [h, 1.08, 1.08, h]))','return f1, r1, float(h), float(h + (1.08 - h) * s)')
ech("for a in (-67.5, -71.0, -71.8) + (","for a in (-67.10, -67.32, -67.5, -71.0, -71.25, -71.5, -71.8) + (")
# noeuds : jour etroit dedans, fenetre claire dehors
ech("q = [(.30, .02), (.30, .145)] + cercle(0, 0, r, 10,","q = [(.40, .02), (.40, .14)] + cercle(0, 0, r, 10,"); ech("math.degrees(math.asin(.145 / r)), 360 + math.degrees(math.asin(.02 / r)))\n        for b0","math.degrees(math.asin(.14 / r)), 360 + math.degrees(math.asin(.02 / r)))\n        for b0")
ech("extrusion([(.26, .005), (.79, .005), (.955, -.16), (.955, .16 - l), (.79, -l - .005), (.26, -l - .005)], .012, .15, fin=BLANC), lambda x, y, z: z < .14 and x > .27, NOIR)","extrusion([(.36, .005), (.79, .005), (.955, -.16), (.955, .16 - l), (.79, -l - .005), (.36, -l - .005)], .012, .15, fin=BLANC), lambda x, y, z: z < .14 and x > .37, NOIR)")
ech("bloc([(.24, .05), (.86, .05), (1.05, -.14), (1.05, .14 - l), (.86, -l - .05), (.24, -l - .05)] if k == 1 else adouci([(.24, .04), (.82, .15), (1.05, -.08), (1.05, .06 - l), (.80, -l - .20), (.24, -l - .05)], [0, .07, .07, .07, .07, 0]), .128, .182","bloc([(.21, .05), (.86, .05), (1.05, -.14), (1.05, .14 - l), (.86, -l - .05), (.21, -l - .05)] if k == 1 else adouci([(.21, .03), (.70, .11), (1.05, -.09), (1.05, .22 - l), (.86, -l - .18), (.21, -l - .03)], [0, .06, .06, .06, .06, 0]), .128, .182")
io.open(F,"w",encoding="utf-8",newline="\n").write(s); print("ecrit",len(s))
