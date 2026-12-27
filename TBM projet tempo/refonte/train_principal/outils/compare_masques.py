# compare_masques.py <avant.npz> <apres.npz> : faces vues, piece par piece, avec l'exporteur d'avant et celui d'aujourd'hui
import sys, numpy as np
a, b = np.load(sys.argv[1]), np.load(sys.argv[2]); print("signatures :", str(a["signature"]), "|", str(b["signature"])); N = sorted((set(a.files) | set(b.files)) - {"signature"}); d = 0
for n in N:
    if n not in a.files or n not in b.files: print("absente d'un cote :", n); d += 1; continue
    if len(a[n]) != len(b[n]) or (a[n] != b[n]).any(): d += 1; print("%-30s faces %d ; vues avant %d, aujourd'hui %d ; rendues %d, perdues %d" % (n, len(a[n]), a[n].sum(), b[n].sum(), (~a[n] & b[n]).sum() if len(a[n]) == len(b[n]) else -1, (a[n] & ~b[n]).sum() if len(a[n]) == len(b[n]) else -1))
print(len(N), "pieces comparees,", d, "differentes")
