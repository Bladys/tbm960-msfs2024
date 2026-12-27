# -*- coding: utf-8 -*-
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu/pieces_gpu_caisse.py"; t=open(F,encoding="utf-8").read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:100]); t=t.replace(a,b)
r('MIR = np.diag([-1.0, 1, 1, 1])\n','MIR = np.diag([-1.0, 1, 1, 1]); CACHE = "interieur_noir"                             # dos de tôle que personne ne voit : l\'atlas leur donne moins de pixels\n')
r("contour(flanc(sg), sg), -.98, b=.10)","contour(flanc(sg), sg), -.98, b=.10, fin_dos=CACHE)"); r("contour(P, -1), -.55, b=.10)","contour(P, -1), -.55, b=.10, fin_dos=CACHE)")
r("-.55, -.07, .06, NOIR, FOND)","-.55, -.07, .06, NOIR, CACHE)"); r("contour(NAPPE, sg), -.30, .11, .075, NOIR, trous=","contour(NAPPE, sg), -.30, .11, .075, NOIR, CACHE, trous="); r("contour(rect(*TR, 21), -1), .012, .085, .035)","contour(rect(*TR, 21), -1), .012, .085, .035, fin_dos=CACHE)")
r("Mt.append(FOND if poche and","Mt.append(CACHE if poche and f.normal.y < -.99 else FOND if poche and"); r("les faces situées dans cette poche, sous z, sont noires.","les faces situées dans cette poche, sous z, sont noires, et le dessous du solide, caché, reçoit moins de pixels.")
r('"PORTE", (12, 5, 0), .8)','"PORTE", (12, 5, 0), .65)')
open(F,"w",encoding="utf-8",newline="\n").write(t); print("ok")
