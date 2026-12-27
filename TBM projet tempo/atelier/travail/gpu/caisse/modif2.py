# -*- coding: utf-8 -*-
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu/pieces_gpu_caisse.py"
t=open(F,encoding="utf-8").read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]); t=t.replace(a,b)
r('def contour(P, sg=1):','def contour(P, sg=1, pas=.26):'); r('return T.arrondi(C, R, pas=.17) * np.array([sg, 1.0])','return T.arrondi(C, R, pas=pas) * np.array([sg, 1.0])')
r("contour(flanc(sg), sg), -.98, b=.10)","contour(flanc(sg), sg), -.98, b=.08)"); r("contour(Pg), -.55, b=.10)","contour(Pg), -.55, b=.08)"); r("contour(P, -1), -.55, b=.10)","contour(P, -1), -.55, b=.08)")
r("zb * m - .07, c[2] - R - .34]","zb * m - .17, c[2] - R - .34]"); r("y0 - .12)] +","y0 - .30)] +"); r("+ [(-R, y0 - .12)]","+ [(-R, y0 - .30)]")
r("for q_ in mo]","for q_ in mo]"); r("dalle(CG, contour(q_), -.955","dalle(CG, contour(q_, pas=.6), -.955")
r("(1, 2, 3), (6, 7, 4)","(1, 2, 2), (6, 7, 3)"); r("((0, 1, 5)","((0, 1, 4)"); r('"six", "vis_peinte", 10)','"six", "vis_peinte", 8)')
r("np.linspace(0, PI / 2, 7)] + [(1.95, 0)], 28,","np.linspace(0, PI / 2, 6)] + [(1.95, 0)], 24,")
open(F,"w",encoding="utf-8",newline="\n").write(t); print("ok")
