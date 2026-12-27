# -*- coding: utf-8 -*-
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu/pieces_gpu_caisse.py"
t=open(F,encoding="utf-8").read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]); t=t.replace(a,b)
r("plan3((dos(z1) + e3, z1, 0), (dos(z0) + e3, z0, 0), (dos(z1) + e3, z1, 50), I), plan3((0, z0, 352)","plan3((dos(z1) + e3, z1, 0), (dos(z0) + e3, z0, 0), (dos(z1) + e3, z1, 50), I), plan3((dos(z0) - 21, z0, l1), (dos(z1) - 21, z1, l1), (dos(z0) + e3, z0, l1 - 25), I), plan3((0, z0, 352)")
r("pat = [dalle(CG, contour([(so - 12, zo - 21, 3), (so + 12, zo - 21, 3), (so + 12, zo + 12, 11.5), (so - 12, zo + 12, 11.5)]), .012, .085, .03, \"inox\")]","pat = [dalle(CG, contour([(so - 17, VZ[1] - 6, 3), (so + 17, VZ[1] - 6, 3), (so + 17, zo + 17, 16), (so - 17, zo + 17, 16)]), .012, .085, .03, \"inox\")]")
r("revolution([(-.05, 0), (-.05, .16), (.02, .17), (.07, .15), (.10, .09), (.10, 0)], 16, \"inox_poli\", seuil=50)","revolution([(-.05, 0), (-.05, .31), (.02, .31), (.05, .28), (.05, .21), (.11, .20), (.14, .14), (.14, 0)], 18, \"inox_poli\", seuil=40)")
open(F,"w",encoding="utf-8",newline="\n").write(t); print("ok")
