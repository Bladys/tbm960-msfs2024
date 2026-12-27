"""superpose les contours a plat aux gabarits"""
import sys; sys.dont_write_bytecode = True; sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile")
import numpy as np, cotes_aile as G, mouv_aile_mecavolet as V
from PIL import Image, ImageDraw
D = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/mecavolet/ref/"
A = np.linalg.inv(np.array([[.46943, -.061716], [-.061804, -.46877]]))
red = lambda P: [tuple(A @ (np.array([s, h]) - [-309 + .46943 * -147 + .061716 * 269, 558 + .061804 * 147 + .46877 * 269])) for s, h, *_ in P]
gi = lambda P: [(696 + 1.738 * s, 1165 - 1.738 * h) for s, h, *_ in P]
ge = lambda P: [(850 + 3 * s, 1160 - 3 * h) for s, h, *_ in P]
def cal(f, T, L, sortie, boite=None, k=1):
    im = Image.open(D + f + ".png").convert("RGB"); d = ImageDraw.Draw(im)
    for C, c in L: q = T(C); d.line(q + [q[0]], fill=c, width=2)
    if boite: im = im.crop(boite)
    if k != 1: im = im.resize((int(im.width * k), int(im.height * k)))
    im.save(D + sortie + ".png")
def lot(R): return [(R["contour"], (255, 0, 0)), (R["glissiere"], (255, 0, 255)), (R["bande"], (255, 140, 0))] + [(c, (0, 140, 255)) for c in R["poches"].values()] + [(V.rond(s, h, r, 24), (0, 190, 0)) for _, s, h, r in R["trous"]]
g = lambda k: [(V.rond(*c, V.RG, 24), (0, 200, 200)) for c in V.GAL[k]]
cal("red_C", red, lot(V.RI) + g("I") + [(V.CHARIOT_I["contour"], (150, 60, 0))], "c_red", (60, 200, 1580, 760))
cal("g_int", gi, lot(V.RI) + g("I") + [(V.CHARIOT_I["contour"], (150, 60, 0))], "c_int")
cal("g_ext", ge, lot(V.RE) + g("E") + [(V.CHARIOT_E["contour"], (255, 255, 0))], "c_ext", (150, 80, 1560, 760))
print("aire", V.aire(V.RI["contour"]), V.aire(V.RE["contour"]), len(V.RI["contour"]), len(V.RE["contour"]), "chariot I", np.round(V.CHARIOT_I["boulons"], 1).tolist(), np.round(V.CHARIOT_I["bloc"], 1).tolist(), "E", np.round(V.CHARIOT_E["boulons"], 1).tolist(), np.round(V.CHARIOT_E["bloc"], 1).tolist(), "ecrous", V.ECR)
