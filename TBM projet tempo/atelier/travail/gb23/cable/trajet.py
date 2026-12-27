# -*- coding: utf-8 -*-
"""Controle du trajet de la fiche : positions, vitesses, depassements."""
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gb23/cable")
from commun_cable import *
import mouv_gb23_cable as C
V = np.linspace(0, 1, 501); F = np.array([C.fiche(v) for v in V]); H = F[:, :3, 3] + C.MAIN * F[:, :3, 2]; q = F[:, :3, 3] + C.LF * F[:, :3, 2]; vi = np.linalg.norm(np.diff(H, axis=0), axis=1) / (V[1] - V[0]); vm = (vi[1:] + vi[:-1]) / 2
d = np.array([np.degrees(np.arccos(np.clip((np.trace(F[i + 1, :3, :3] @ F[i, :3, :3].T) - 1) / 2, -1, 1))) for i in range(500)]) / (V[1] - V[0])
print("   v     main x h a (in)        cul x h a (in)        nez haut(deg)  vitesse  deg/unite")
for v in (0, .02, .05, .075, .1, .12, .14, .2, .3, .42, .5, .6, .65, .7, .72, .77, .82, .9, .95, 1):
    i = min(int(round(v * 500)), 499); print("%.3f  %7.2f %6.2f %8.2f   %7.2f %6.2f %8.2f   %6.1f  %7.1f %7.1f" % (v, *H[int(round(v * 500))], *q[int(round(v * 500))], np.degrees(np.arcsin(-F[int(round(v * 500)), 1, 2])), vi[i], d[i]))
print("vitesse min hors bouts %.1f, saut max de vitesse entre images %.1f ; hauteur min du cul de la fiche %.0f mm" % (vi[10:-25].min(), np.abs(np.diff(vi)).max(), q[:, 1].min() * 25.4))
