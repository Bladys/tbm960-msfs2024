import sys, time; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_gauche")
from ras import *
from collections import Counter
S = Scene(); t = time.time()
for nom, d in dict(gauche=(1, 0, 0), gauche_haut=(1, .8, 0), gauche_bas=(1, -.8, 0), dessus=(0, 1, 0), dessous=(0, -1, 0), avant=(.7, .2, 1), arriere=(.7, .2, -1), avant_bas=(.6, -.7, .8), arriere_bas=(.6, -.7, -.8), droite=(-1, 0, 0)).items():
    h = (0, 1, 0) if abs(d[1]) < .9 or abs(d[0]) > .1 else (1, 0, 0)
    r = vue(S, (0, 10, -230), d, 360, 2600, .55, culling=False, haut=h, eclaire=False); D = r["dos"]; C = Counter()
    ti = r["ti"][D]; k = S.pid[ti] * 100 + S.mat[ti]
    print("==", nom, "pixels de dos", int(D.sum()), "sur", int((r["ti"] >= 0).sum()), "%.0f s" % (time.time() - t))
    u, c = np.unique(k, return_counts=True); o = np.argsort(-c)[:14]
    ys, xs = np.nonzero(D); kk = k
    for j in o:
        if c[j] < 12: continue
        m = kk == u[j]; P_ = r["c"] + ((xs[m] - r["W"] / 2) / r["e"])[:, None] * r["x"] + ((r["H"] / 2 - ys[m]) / r["e"])[:, None] * r["y"] + r["z"][D][m][:, None] * r["zc"]
        print("   %5d px  %-34s %-22s x %.1f..%.1f y %.1f..%.1f a %.1f..%.1f" % (c[j], S.noms[u[j] // 100], S.tex[u[j] % 100][6], P_[:, 0].min(), P_[:, 0].max(), P_[:, 1].min(), P_[:, 1].max(), P_[:, 2].min(), P_[:, 2].max()), flush=True)
