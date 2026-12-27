"""Releve les lignes de la livree dans la photo redressee de F-HAHF : transitions de couleur le long de chaque colonne."""
import sys
sys.argv = [sys.argv[0]] + sys.argv[1:]
from redresse import *
R = 24; o, S, Y = redresse("fhahf554", 1, 4, 74, -21, 12, R); o = ND.gaussian_filter(o, (1.0, 1.0, 0)); r, g, b = o[..., 0], o[..., 1], o[..., 2]
rouge = (r > 1.45 * g) & (r > 70) & (r > 1.25 * b); lum = o.mean(2); noir = lum < 75
def bord(m, s, y0, y1, sens):
    """premiere transition (sens +1 : premier pixel vrai en descendant depuis y1 ; -1 : dernier vrai)"""
    j = int(round((s - 4) * R)); i0, i1 = int((12 - y1) * R), int((12 - y0) * R); c = np.median(m[i0:i1, max(0, j - 2):j + 3], 1) > .5; k = np.nonzero(c)[0]
    if not len(k): return None
    # plus grand segment vrai
    seg = np.split(k, np.nonzero(np.diff(k) > 3)[0] + 1); q = max(seg, key=len); return round(12 - (i0 + (q[0] if sens > 0 else q[-1])) / R, 2)
print("ROUGE_HAUT", [(s, bord(rouge, s, 1.0, 9, 1)) for s in (4.3, 5, 6, 7, 8, 30, 31, 32.5, 34, 36, 38, 40, 42, 44, 46, 48, 50, 52, 54, 55, 56, 57, 58, 59, 60, 60.5, 61)])
print("ROUGE_BAS", [(s, bord(rouge, s, -1.5, 9, -1)) for s in (4.3, 5, 6, 7, 8, 30, 31, 32.5, 34, 36, 38, 40, 42, 44, 46, 48, 50, 51)])
print("COIN_ROUGE", [(s, bord(rouge, s, -14.5, -5.5, 1)) for s in (45, 46, 47, 48, 50, 52, 54, 56, 58, 60, 62, 64, 66, 68, 69, 70, 71, 72, 73)])
print("ROUGE_AR_BAS", [(s, bord(rouge, s, -14.5, -5.5, -1)) for s in (46, 48, 50, 52, 54, 56, 58, 60, 62, 64, 66, 68, 69, 70, 71, 72, 73)])
print("CRETE", [(s, bord(noir, s, -20, -9, 1)) for s in (8, 10, 12, 14, 16, 18, 20, 24, 26, 28, 30, 32, 34, 36, 38, 40, 42, 44, 46, 48, 50, 52, 54, 56, 58, 60, 62, 64, 66, 68, 70, 72, 73)])
# blanc / argent : fort gradient de luminance entre la ligne actuelle -3 et +3
for s in range(27, 53, 2):
    j = int((s - 4) * R); y0 = np.interp(s, [26.7, 30, 35, 40, 45, 50, 52], [-3.5, -6.0, -8.9, -10.6, -11.9, -13.1, -13.5]); i0, i1 = int((12 - y0 - 1.6) * R), int((12 - y0 + 1.6) * R); p = ND.gaussian_filter1d(lum[i0:i1, j - 4:j + 5].mean(1), 2.5); d = np.gradient(p); i = int(np.argmax(d)); print("BA", s, round(12 - (i0 + i) / R, 2), "saut", round(float(d[i]), 2), end=" ; ")
print()
import json; json.dump(dict(), open("r3/x.json", "w"))
