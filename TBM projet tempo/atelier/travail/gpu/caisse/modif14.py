# -*- coding: utf-8 -*-
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu/pieces_gpu_caisse.py"; t=open(F,encoding="utf-8").read()
a='"Fait B39, planche B vue droite", eclate=(-20, 3, 0))\n'; assert t.count(a)==1
t=t.replace(a,a+'    q = [(-u / m, v / m, -D) for u, v in contour(rect(TR[0] - 1.3, TR[1] + 1.3, TR[2] - 1.3, TR[3] + 1.3, 22), -1)]; trait(q + q[:1], .05)      # joint sombre autour de la trappe (planche B, vue droite)\n')
open(F,"w",encoding="utf-8",newline="\n").write(t); print("ok")
