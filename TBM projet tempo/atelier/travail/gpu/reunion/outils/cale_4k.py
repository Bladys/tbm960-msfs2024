"""retrouve la boite de la planche B (pixels 1536 x 1024) couverte par chaque vue 4K : on ne garde que la partie dessinee (le reste est du blanc ajoute)"""
import numpy as np, json
from PIL import Image
from scipy.signal import fftconvolve
D = "H:/TBM 980/TBM 960/TBM projet tempo/gpu/archive/GPU-Raystudio/01_Vues_4K/"
B = np.asarray(Image.open("H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/groupe_de_parc/planche_B_blanche_2060.png").convert("L")).astype(float); R = {}
for n in "01_Avant 02_Gauche 03_Droite 04_Arriere 05_Dessus".split():
    I0 = Image.open(D + n + ".png").convert("L"); q = np.asarray(I0).astype(float); m = np.abs(q - 255) > .5; ys, xs = np.where(m); bx = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1); J = I0.crop(bx); best = None
    for k in np.arange(4.0, 9.0, .05):
        w, h = int(round(J.width / k)), int(round(J.height / k)); a = np.asarray(J.resize((w, h), Image.BOX)).astype(float)
        if h > B.shape[0] or w > B.shape[1]: continue
        t = a - a.mean(); num = fftconvolve(B, t[::-1, ::-1], "valid"); u = np.ones_like(t); mu = fftconvolve(B, u, "valid") / t.size; v = fftconvolve(B * B, u, "valid") / t.size - mu * mu; c = num / np.sqrt(np.maximum(v, 1) * t.size * (t * t).sum()); i = np.unravel_index(c.argmax(), c.shape)
        if best is None or c[i] > best[0]: best = (float(c[i]), float(k), int(i[1]), int(i[0]))
    print(n, "boite dessinee", bx, "correlation %.3f, %.3f px par px, origine planche x %.1f y %.1f" % best, flush=True); R[n] = dict(boite=[int(v) for v in bx], k=best[1], x=best[2], y=best[3])
json.dump(R, open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gpu/reunion/ref/cale_4k.json", "w"), indent=1)
