import sys, os
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.normpath(os.path.join(ICI, "..", "..")); SF = os.path.join(R, "avion", "src", "fuselage"); os.environ.setdefault("PP_CACHE", "1")
for p in (os.path.join(R, "avion", "src"), SF): sys.path.insert(0, p)
import numpy as np, pieces_fus_porte_pilote as M
s = np.arange(0, M.TOUR, .25); q, w, t = M.au(s); a = np.degrees(np.unwrap(np.arctan2(t[:, 1], t[:, 0]))); d = np.gradient(a, s)
print("tour %.1f" % M.TOUR, "angle total %.0f" % (a[-1] - a[0]))
i = 0
while i < len(s):
    if abs(d[i]) > 2.0:
        j = i
        while j + 1 < len(s) and abs(d[j + 1]) > 2.0: j += 1
        print("coude s %.1f a %.1f : %.0f degres, rayon mini %.2f po" % (s[i], s[j], a[min(j + 1, len(a) - 1)] - a[max(i - 1, 0)], 57.3 / np.abs(d[i:j + 1]).max())); i = j + 1
    else: i += 1
import inspect; S = np.array(M.pas_s(pas=3.1, tol=.015, fin=.58)); q, w, t = M.au(S); A = np.degrees(np.arctan2(t[:, 1], t[:, 0])); D = np.abs((np.diff(np.r_[A, A[:1]]) + 180) % 360 - 180); print(len(S), "sections ; pas d'angle maxi %.1f a s=%.1f ; plus de 8 degres : %s" % (D.max(), S[D.argmax()], np.round(S[D > 8], 1)))
