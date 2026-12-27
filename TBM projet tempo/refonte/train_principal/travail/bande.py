import sys, re, numpy as np
sys.path[:0] = [r"H:/TBM 980/TBM 960/TBM projet tempo/refonte/atelier/commun", r"H:/TBM 980/TBM 960/TBM projet tempo/refonte/atelier/aile"]
import cotes_aile as G
s = open(r"H:/TBM 980/TBM 960/TBM projet tempo/refonte/atelier/commun/geo.py", encoding="utf-8").read(); i = s.index("def courbe("); j = s.find("return out", i); exec(s[i:j + 10])
_CP = np.array(courbe([(w, r) for r, w in G.PNEU[::-1]], 14, ferme=False)); _KP = int(np.argmin(np.abs(_CP[:, 1] - 8.1)))
rb = lambda w: float(np.interp(w, _CP[:_KP, 0], _CP[:_KP, 1])); wf = lambda r: float(np.interp(r, _CP[_KP - 14:, 1][::-1], _CP[_KP - 14:, 0][::-1]))
for w in (0, .395, .665, .8, 1.08, 1.3, 1.505, 1.755, 2.05, 2.2, 2.32, 2.4, 2.45): print(w, round(rb(w), 4), end=" | ")
def fleche(a, b): t = np.linspace(a, b, 41); return round(float(max(abs(rb(x) - np.interp(x, [a, b], [rb(a), rb(b)])) for x in t)), 4)
print("\nfleche .665-1.505", fleche(.665, 1.505), " 1.755-2.32", fleche(1.755, 2.32), "1.755-2.05", fleche(1.755, 2.05), "2.05-2.32", fleche(2.05, 2.32), " 1.755-2.15", fleche(1.755, 2.15), fleche(2.15, 2.4))
print([(r, round(wf(r), 3)) for r in (8.3, 8.1, 7.82, 7.6, 7.5, 7.4, 6.9, 6.3, 5.6, 5.05, 4.72)])
