"""Simule le rangement commun (etiquettes.py) avec les tailles du module et celles des autres auteurs : cote de la feuille et échelle obtenues."""
import sys, os, glob; sys.dont_write_bytecode = True
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "gpu", W + "commun"]
import pieces_gpu_marquages as P
from PIL import Image


def range_(L, cote, marge=6):
    x = y = marge; h = 0; R = {}
    for n, (w, t) in sorted(L.items(), key=lambda q: (-q[1][1], q[0])):
        if x + w + marge > cote: x, y, h = marge, y + h + marge, 0
        if x + w + marge > cote or y + t + marge > cote: return None
        R[n] = (x, y, w, t); x += w + marge; h = max(h, t)
    return R


def essai(T, autres):
    I = {n: (round(l / 25.4 * p), round(h / 25.4 * p)) for n, (l, h, p) in T.items()}; I.update(autres)
    for cote, mini in ((2048, .6), (4096, .02)):
        k = 1.0; R = None
        while k >= mini and R is None:
            R = range_({n: (max(4, round(w * k)), max(4, round(h * k))) for n, (w, h) in I.items()}, cote); k *= .96 if R is None else 1
        if R: break
    bas = max(y + h for x, y, w, h in R.values()); print("%d images, %.2f Mpx, feuille %d, échelle %.3f, remplie jusqu'à %d" % (len(I), sum(w * h for w, h in I.values()) / 1e6, cote, k, bas)); return R


autres = {}
for f in sorted(glob.glob(W + "gpu/decors/*.png")):
    n = os.path.basename(f)[:-4]
    if n not in P.TAILLES: autres[n] = Image.open(f).size; print("autre image :", n, autres[n])
if __name__ == "__main__": essai(P.TAILLES, autres)
