# -*- coding: utf-8 -*-
"""Photo de la personne (user_1.png), notre niveau 0 et notre niveau 1 vus par la meme camera : quel niveau voit-elle ?"""
import sys, time; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/pause_2412/retour_2512")
from scene import *
MOI = T + "refonte/budget/"; p = np.load(ICI + "cam1.npy")
def base(p):
    cy, cp, cr = p[3:6]; a = np.array([np.sin(cy) * np.cos(cp), np.sin(cp), np.cos(cy) * np.cos(cp)]); r = np.cross(a, (0, 1., 0)); r /= np.linalg.norm(r); h = np.cross(r, a); return a, r * np.cos(cr) + h * np.sin(cr), h * np.cos(cr) - r * np.sin(cr)
def cadre(S, r, f):
    a, d, h = base(p); W2 = max(p[7] - r[0], r[2] - p[7]); H2 = max(p[8] - r[1], r[3] - p[8]); LL, HH = int(round(2 * W2 * f)), int(round(2 * H2 * f)); K = camera(p[:3], a, d, H2 / p[6])
    im, Q, X = rend(S, K, LL, HH, None, soleil=(.62, .70, .36)); x0, y0 = int(round((r[0] - p[7] + W2) * f)), int(round((r[1] - p[8] + H2) * f)); return im.crop((x0, y0, x0 + int((r[2] - r[0]) * f), y0 + int((r[3] - r[1]) * f)))
if __name__ == "__main__":
    mods = ["FUSELAGE", "CAPOT", "HELICE", "AILE_GAUCHE", "TRAIN", "TRAIN_GAUCHE"]; S = {}
    for n in (0, 1): S[n] = [s for s in charge(mods, OUVERT, niveau=n) if not s["noeud"].startswith(("IMMAT", "GPU_CABLE", "CABLE_PP"))]; print(n, sum(len(s["V"]) for s in S[n]))
    a = Image.open(ICI + "user_1.png").convert("RGB")
    for nom, r, f in (("porte_cabine", (900, 230, 1130, 665), 2.), ("porte_pilote", (500, 340, 750, 560), 2.)):
        t0 = time.time(); w, h = int((r[2] - r[0]) * f), int((r[3] - r[1]) * f); o = Image.new("RGB", (3 * w + 20, h), "white"); o.paste(a.crop(r).resize((w, h), Image.LANCZOS), (0, 0))
        for k in (0, 1): o.paste(cadre(S[k], r, f), ((k + 1) * (w + 10), 0))
        o.save(MOI + "niveaux_" + nom + ".png"); print(nom, o.size, round(time.time() - t0, 1), "s")
