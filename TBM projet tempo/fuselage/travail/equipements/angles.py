# angle (degres) a chaque sommet des contours de semelles du module : au-dela de 15 degres une facette se voit de pres
import sys; sys.path[:0] = ["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src"]
import numpy as np, pieces_fus_equipements as E
for n in ("semelle_xpdr", "contour_gps", "contour_tas", "contour_com", "contour_elt", "contour_com3", "contour_marker"):
    Q = np.asarray(getattr(E, n)())[:, :2]; d = np.roll(Q, -1, 0) - Q; a = np.arctan2(d[:, 1], d[:, 0]); t = np.degrees((a - np.roll(a, 1) + np.pi) % (2 * np.pi) - np.pi); L = np.hypot(*d.T)
    print("%-15s %3d points, angle max %.0f, concaves %d, segments %.2f a %.2f po : " % (n, len(Q), np.abs(t).max(), (t < -.5).sum(), L.min(), L.max()), t.round(0).astype(int).tolist())
