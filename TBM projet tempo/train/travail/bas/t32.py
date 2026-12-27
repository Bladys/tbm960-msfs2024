# trace des lignes 3D proposees pour la tresse sur les photos calees
import sys, json, numpy as np
sys.argv = ["x"]; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas")
from t31 import *
from PIL import Image, ImageDraw
def arc(M, r, a0, a1, x0, x1, n=7, bas=True):
    a = np.radians(np.linspace(a0, a1, n)); return [(x, r * np.cos(t), (-1 if bas else 1) * r * np.sin(t)) for x, t in zip(np.linspace(x0, x1, n), a)]
BAS = arc(MB, 1.018, 15, 51, .03, 0) + [(-.04, .55, -.90), (-.10, .56, -1.04), (-.20, .68, -1.15), (-.32, .85, -1.20), (-.48, 1.1, -1.22), (-.66, 1.35, -1.17), (-.86, 1.6, -1.05), (-1.02, 1.8, -.87), (-1.22, 2.1, -.62), (-1.38, 2.46, -.40), (-1.47, 2.72, -.25), (-1.32, 2.92, -.33), (-.95, 3.08, -.385)]
HAUT = arc(MH, 1.07, -15, 44, .05, .06, bas=False) + [(.06, .78, .86), (.07, .86, .96), (.09, 1.0, 1.0), (.14, 1.3, .98), (.24, 1.65, .82), (.40, 2.0, .58), (.60, 2.3, .44), (.93, 2.95, .36)]
A = [K_ for K_ in ()]; H, L = np.array(K.COMPAS_HAUT_T), np.array(K.COMPAS_BAS_T)
COL = [(0, 13.34, 3.16), (0, 13.25, 3.21)] + [(.05, H[1] + 1.07 * np.sin(np.radians(a)), H[2] + 1.07 * np.cos(np.radians(a))) for a in np.linspace(-6, -44.5, 7)]
FOU = [(.03, 9.30, 3.10), (.03, 9.45, 3.17)] + [(.03, L[1] + np.sin(np.radians(a)), L[2] + np.cos(np.radians(a))) for a in np.linspace(44, 79.5, 7)]
def trace(v, S, k=1.0):
    V = Vue(v); p = Image.open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/" + V.q["fichier"]).convert("RGB").resize((1172, 938), Image.LANCZOS); d = ImageDraw.Draw(p)
    for g, P, M, c in S: q = V.proj(g, P, M); d.line([tuple(a) for a in q], fill=c, width=2)
    return p
S = [("COMPAS_BAS", BAS, MB, (255, 0, 0)), ("COMPAS_HAUT", HAUT, MH, (0, 160, 255)), ("TOURNANT", COL, None, (0, 200, 0)), ("COULISSANT", FOU, None, (255, 160, 0))]
if __name__ == "__main__":
    L_ = [("6prd11_f", (250, 250, 950, 938)), ("a08_f", (250, 100, 950, 788)), ("ndnrym", (150, 250, 850, 938)), ("lksn93", (420, 330, 780, 690)), ("ydy4d3", (250, 170, 610, 530))]; o = []
    for v, b in L_: a = trace(v, S).crop(b); o.append(a.resize((760, int(760 * a.height / a.width)), Image.BICUBIC))
    W = Image.new("RGB", (760 * 3 + 16, max(x.height for x in o[:3]) + max(x.height for x in o[3:]) + 8), "white")
    for i, a in enumerate(o): W.paste(a, ((i % 3) * 768, 0 if i < 3 else max(x.height for x in o[:3]) + 8))
    W.save(B + "vues/c8.jpg", quality=92); print(W.size)
