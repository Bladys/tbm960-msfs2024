# -*- coding: utf-8 -*-
"""Memes cles, controlees avec un champ fin (.08 in) dans le cadre et sous le plafond ; affine les premieres cles."""
import sys, time, numpy as np
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/hublots/"; sys.path.insert(0, D); AR = sys.argv[1:]; sys.argv = sys.argv[:1] + ["0,0,0,0,15,0"]
import chemin as C, plan as L, mouv_fus_vitrage as M
B = [((-28, 4, -198), (-16.5, 14, -166)), ((-26, 14, -198), (-14, 26, -166)), ((-21, 25, -198), (-2, 34, -166)), ((-24, -9, -204), (17, 2, -174))]
t = time.time(); CH = C.Fin(L.E, C.FIXES, B, .08, "fin_int"); print("champ fin %.1f s" % (time.time() - t))
Q = []
for g, P in C.mobiles(.4).items(): l = L.P0 @ L.R1[g]; Q.append(P @ l[:3, :3].T + l[:3, 3])
P = np.concatenate(Q); _, i = np.unique(np.round(P / .3), axis=0, return_index=True); P = P[i]; print("points", len(P))


def jeu(k):
    T = L.panneau(*k); q = P @ T[:3, :3].T + T[:3, 3]; return CH(q), q


if __name__ == "__main__":
    K = np.load(D + AR[0]); L.jeu = jeu; L.montre(K, 41)
