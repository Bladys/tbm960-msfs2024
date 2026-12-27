# largeur visible de l'aile noire du caisson, entre la gorge du joint (e -.64) et la garniture, au droit de chaque fixation
import sys, os
sys.dont_write_bytecode = True
SF = sys.argv[sys.argv.index("--") + 1]; sys.path[:0] = [SF, os.path.dirname(SF)]
import numpy as np, pieces_fus_porte_pilote as M
M.trous_()
for s, e in M.VIS_DOREES + [(105.30, -.90), (116.0, -.93)]:
    q, w, _ = M.au([s]); d = float(M.d_bride(s)); E = np.arange(-.40, -2.2, -.01); r = []
    for f in (M.f_haut, M.f_bas):
        g = f(M.K.point(q + E[:, None] * w, d - .06)); k = np.nonzero(g <= 0)[0]; r.append(E[k[0]] if len(k) else np.nan)
    print("s %.2f  e actuel %.2f  aile d %.2f  garniture claire commence a e %.2f, foncee a %.2f" % (s, e, d, *r))
