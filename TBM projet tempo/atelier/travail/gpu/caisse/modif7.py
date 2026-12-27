# -*- coding: utf-8 -*-
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu/pieces_gpu_caisse.py"; t=open(F,encoding="utf-8").read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:100]); t=t.replace(a,b)
r("(S_CAV1 - 4.8, _p[3][1], 0), (S_CAV1 - 12, ZN, 5)","(S_CAV1 + .2, _p[3][1], 0), (S_CAV1 - 10.5, ZN, 5)")
r("s0, s1 = S_CAV1 + 26, S_CAR0 - 6; n = 32;","s0, s1 = S_CAV1 + 26, S_CAR0 - 6; n = 33;")
r("    fixe = fixe + tige(-(s1 + 3) * m, -(s0 - 3) * m, 1.7 * m, 8, \"visserie\", .02).T(tra(xa, ya, 0)); zi","    for a, b in ((s0 - 3, s0 + 4), (s1 - 4, s1 + 3)): fixe = fixe + tige(-b * m, -a * m, 1.7 * m, 8, \"visserie\", .02).T(tra(xa, ya, 0))      # bouts de la broche, dans les nœuds fixes des deux extrémités\n    zi")
open(F,"w",encoding="utf-8",newline="\n").write(t); print("ok")
