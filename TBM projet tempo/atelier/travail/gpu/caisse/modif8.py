# -*- coding: utf-8 -*-
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu/pieces_gpu_caisse.py"; t=open(F,encoding="utf-8").read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:100]); t=t.replace(a,b)
r("contour(ouvert(porte(J - 9, 13)))","contour(ouvert(porte(J - 9, 13)), pas=.55)")
r("contour(ext + int_[::-1])","contour(ext + int_[::-1], pas=.55)"); r("T.moulure(CG, contour(int_), [(0, -.83)","T.moulure(CG, contour(int_, pas=.55), [(0, -.83)")
r("contour(rect(VS[0], VS[1], VZ[0], VZ[1], 11)), .012, .22, .085, NOIR, trous=[contour(rect(*VC, 7))])","contour(rect(VS[0], VS[1], VZ[0], VZ[1], 11), pas=.11), .012, .22, .085, NOIR, trous=[contour(rect(*VC, 7), pas=.11)])")
r("T.moulure(CG, contour(rect(*VC, 7)), [(-.014, .10)","T.moulure(CG, contour(rect(*VC, 7), pas=.11), [(-.014, .10)")
r("contour(rect(*fs, *fz, 11), sg)]","contour(rect(*fs, *fz, 11), sg, .12)]"); r("contour(rect(fs[0] + 7, fs[1] - 7, zc - 14, zc + 14, 13.5))","contour(rect(fs[0] + 7, fs[1] - 7, zc - 14, zc + 14, 13.5), pas=.14)")
r("contour(rect(sf - 17, sf + 17, zc - 10.5, zc + 10.5, 7))","contour(rect(sf - 17, sf + 17, zc - 10.5, zc + 10.5, 7), pas=.11)"); r("(so + 17, zo + 17, 16), (so - 17, zo + 17, 16)])","(so + 17, zo + 17, 16), (so - 17, zo + 17, 16)], pas=.14)")
open(F,"w",encoding="utf-8",newline="\n").write(t); print("ok")
