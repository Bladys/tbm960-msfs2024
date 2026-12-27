# demi-sections du capot aux stations 28 a 73.5 : sert aux calculs hors de Blender
import sys, os
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
sys.path.append("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/chaine/src")
import file_attente
import numpy as np, pieces_capot as C
s = np.round(np.arange(28.0, 73.51, .25), 3); D = np.array([C.demi(float(x)) for x in s]); np.savez("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/coffre/capot.npz", s=s, D=D); print(D.shape)
import surface_fuselage as S
q = C.demi(69.3); L = np.abs(S.flanc(q[20:-8, 1], np.full(len(q[20:-8]), -73.15), 1)[:, 0] - q[20:-8, 0]); print("ecart capot / S a -73.15 :", L.max(), L.mean())
for y in (-15, -18, -20, -22, -23.5):
    p = C.ny(68.0, y); m = C.ny(69.3, y); print(y, p, m)
