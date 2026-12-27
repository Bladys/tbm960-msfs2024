import numpy as np
from PIL import Image; Image.MAX_IMAGE_PIXELS = None
S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"; T = S + "travail/"
O = open(T + "finitions_ordre.txt", encoding="utf-8").read().split("\n"); num = np.round((np.asarray(Image.open(T + "soute_finition.png").convert("RGB"))[..., 0].astype(np.float32) - .5) / 2).astype(int) - 1
P = np.asarray(np.load(T + "soute_position.npy", mmap_mode="r")[::-1])
for d in ("texture", "texture.BLANC_NEUTRE"):
    for n in ("ALBD", "COMP", "NORM"):
        try: a, b = (np.asarray(Image.open(q + d + "/TBM960_SOUTE_%s.png" % n).convert("RGB")).astype(int) for q in (S + "projet/", S + "corr/train/essai_tex/"))
        except FileNotFoundError: continue
        e = np.abs(a - b).max(2); k = e > 1; ys, xs = np.nonzero(k); print(d, n, "pixels changes", k.sum(), "boite", (ys.min(), ys.max(), xs.min(), xs.max()) if len(ys) else None)
        if k.any():
            import collections; print("   ", collections.Counter(O[i] if i >= 0 else "vide" for i in num[k]).most_common(5)); q = P[k & (num >= 0)]; print("    positions", q.min(0).round(2), q.max(0).round(2))
alb = np.asarray(Image.open(S + "corr/train/essai_tex/texture/TBM960_SOUTE_ALBD.png").convert("RGB")); c = np.asarray(Image.open(S + "corr/train/essai_tex/texture/TBM960_SOUTE_COMP.png").convert("RGB"))
f = (slice(3195, 3315), slice(2512, 2712)); im = Image.new("RGB", (2010, 610), "red"); im.paste(Image.fromarray(alb[f]).resize((1000, 600), Image.NEAREST), (0, 0)); im.paste(Image.fromarray(np.repeat(c[f][..., :1], 3, 2)).resize((1000, 600), Image.NEAREST), (1010, 0)); im.save(S + "corr/train/img/ao_mastic_ap.png")
