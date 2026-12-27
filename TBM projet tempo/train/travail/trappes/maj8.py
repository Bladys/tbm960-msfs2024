# -*- coding: utf-8 -*-
import io
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"
s=io.open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:140]); s=s.replace(a,b)
ech("U_CRETE, U_BANDE, FOND = 1.18, U_FENTE - .24, .22","U_CRETE, U_BANDE, FOND = 1.16, U_FENTE - .30, .22")
ech("[(-83.66, .975, None, 1, 1)]","[(a, .975, None, 1, 1) for a in (-82.2, -82.8, -83.36, -84.1, -84.9)]")
ech("hh[4] = max(.07 - LEVRE,","hh[4] = max(.06 - LEVRE,")
ech("s2, e2 = max(.03, min(FOND, v4 - .05))","s2, e2 = max(.025, min(FOND, v4 - .05))"); ech("hz = {G[(der, 4)]: (.015, .03)","hz = {G[(der, 4)]: (.015, .025)")
# lame de porte arriere : trapeze evase vers le bas, coins abattus ; bord des encoches clair
ech("else adouci([(.24, .05), (1.05, .05), (1.05, -l - .05), (.24, -l - .05)], [0, .26, .26, 0]), .128, .182","else adouci([(.24, .04), (.82, .15), (1.05, -.08), (1.05, .06 - l), (.80, -l - .20), (.24, -l - .05)], [0, .07, .07, .07, .07, 0]), .128, .182")
ech("lambda x, y, z: z < .14, NOIR), a)","lambda x, y, z: z < .14 and x > .27, NOIR), a)")
io.open(F,"w",encoding="utf-8",newline="\n").write(s); print("ecrit",len(s))
