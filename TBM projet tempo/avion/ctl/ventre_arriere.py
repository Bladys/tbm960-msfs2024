"""Silhouette basse du modele entre a -300 et -363 posee sur les photos calees (bande agrandie)."""
import sys, os
os.chdir("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/pointage"); sys.path.insert(0, "."); sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src/fuselage")
import numpy as np, surface_fuselage as S, calque as K; print(S.__file__)
A = np.arange(-300, -363.01, -1.0); th = np.linspace(np.radians(100), np.radians(260), 81)
G = np.stack([np.asarray(S.point(np.where(th > np.pi, th - 2 * np.pi, th), np.full(len(th), a), 0.0)) for a in A])      # (a, th, 3)
print("ventre x=0 :", [(int(a), round(float(G[i, :, 1].min()), 2)) for i, a in enumerate(A) if int(a) % 5 == 0])
for ph in sys.argv[1:]:
    P = np.asarray(K.proj(ph, G.reshape(-1, 3))).reshape(len(A), len(th), 2); j = P[..., 1].argmax(1); L = G[np.arange(len(A)), j]; B = L + [0, -.75, 0]; p = P[np.arange(len(A)), j]
    x0, x1, y0, y1 = p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max(); m = .06 * (x1 - x0); cad = (int(x0 - m), int(y0 - 2.2 * m), int(x1 - x0 + 2 * m), int(y1 - y0 + 4.4 * m))
    print(ph, "cadre", cad, "px/po", round(float(np.linalg.norm(p[0] - p[-1]) / 63), 2)); K.calque(ph, [(L, (0, 255, 0)), (B, (255, 60, 60))], cad, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/ctl/ventre_%s.jpg" % ph, 1900, .6)
