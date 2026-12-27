"""compare.py : planches et rendus côte à côte, avec les contours du rendu tracés sur la planche"""
import sys
from PIL import Image, ImageFilter, ImageChops, ImageDraw
import numpy as np
R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gpu/chassis/"; V = "H:/TBM 980/TBM 960/TBM projet tempo/gpu/archive/GPU-Raystudio/01_Vues_4K/"
def contours(im, seuil=26):
    g = im.convert("L").filter(ImageFilter.GaussianBlur(.6)); a = np.asarray(g, float); d = np.hypot(np.gradient(a, axis=0), np.gradient(a, axis=1)); return d > seuil / 4
def paire(ref, ren, boite, z, sortie, clair=1.0):
    a, b = ref.crop(boite), ren.crop(boite); w, h = int((boite[2] - boite[0]) * z), int((boite[3] - boite[1]) * z); a, b = a.resize((w, h), Image.LANCZOS), b.resize((w, h), Image.LANCZOS)
    if clair != 1: a, b = (Image.fromarray((np.clip(np.asarray(q, float) / 255, 0, 1) ** (1 / clair) * 255).astype("uint8")) for q in (a, b))
    m = contours(b); c = np.asarray(a).copy(); c[m] = (0, 255, 90); haut = h * 3 + 20 > w * 1.2 and w < h
    T = Image.new("RGB", (w, h * 3 + 20), (255, 0, 255)); [T.paste(q, (0, i * (h + 10))) for i, q in enumerate((a, b, Image.fromarray(c)))]; T.save(sortie); print(sortie, T.size)
if __name__ == "__main__":
    quoi = sys.argv[1]
    if quoi == "A":
        ref, ren = Image.open(R + "ref/A_entier.png").convert("RGB"), Image.open(R + "vues/planche_A.png").convert("RGB"); print(ref.size, ren.size)
        paire(ref, ren, (130, 620, 700, 960), 2.6, R + "vues/cmp_A_avant.png", 1.5); paire(ref, ren, (560, 560, 1110, 960), 2.6, R + "vues/cmp_A_flanc.png", 1.5)
    V4 = {"G": ("02_Gauche.png", lambda s, h: (2688 + (s - 1703) / .903, 2020 - h / .903)), "AV": ("01_Avant.png", lambda l, h: (1915 + l / .944, 2005 - (h - 0) / .944)), "AR": ("04_Arriere.png", lambda l, h: (1937 + l / .944, 2032 - h / .944))}
    if quoi in V4:                                                               # vues droites : rendu orthographique à 1 mm par pixel, planche ramenée à la même échelle
        nom, f = V4[quoi]; ref = Image.open(V + nom).convert("RGB"); ren = Image.open(R + "ens/o_%s.png" % quoi).convert("RGB"); L, Hh = ren.size; x0, dh = float(sys.argv[2]), float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
        a, b = f(x0, Hh - dh), f(x0 + L, -dh); r = ref.crop((int(a[0]), int(a[1]), int(b[0]), int(b[1]))).resize((L, Hh), Image.LANCZOS); z = float(sys.argv[4]) if len(sys.argv) > 4 else .8; paire(r, ren, (0, 0, L, Hh), z, R + "vues/cmp_%s.png" % quoi, 1.6)
