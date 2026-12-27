# -*- coding: utf-8 -*-
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu/pieces_gpu_caisse.py"; t=open(F,encoding="utf-8").read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:100]); t=t.replace(a,b)
r("DOS0 = [PORTE0[0], PORTE0[1], (_sd, _p[3][1], 14)] + PORTE0[7:] ","DOS0 = [PORTE0[0], PORTE0[1], (_sd, _p[3][1], 14), PORTE0[7], PORTE0[8][:2] + (0,)] + PORTE0[9:] ")
open(F,"w",encoding="utf-8",newline="\n").write(t); print("ok")
