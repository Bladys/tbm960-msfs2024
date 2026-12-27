import numpy as np, sys, time
from PIL import Image; Image.MAX_IMAGE_PIXELS = None
S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"; T = S + "travail/"
O = open(T + "finitions_ordre.txt", encoding="utf-8").read().split("\n")
num = np.round((np.asarray(Image.open(T + "soute_finition.png").convert("RGB"))[..., 0].astype(np.float32) - .5) / 2).astype(int) - 1
ao = np.asarray(Image.open(T + "soute_ao.png").convert("L")); print(ao.shape)
p = np.load(T + "soute_position.npy", mmap_mode="r"); print(p.shape, p.dtype)
P = np.asarray(p[::-1]); m = num == O.index("mastic_porte"); q = P[m & (P[..., 2] > -99)]; print("mastic : texels", m.sum(), "bornes", q.min(0), q.max(0))
b0, b1 = q.min(0) - .3, q.max(0) + .3; pres = ((P > b0) & (P < b1)).all(2) & ~m; print("autour :", pres.sum())
import collections
print(collections.Counter(O[i] for i in num[pres]).most_common(8))
ys, xs = np.nonzero(pres & (num == O.index("train_blanc"))) if (pres & (num == O.index("train_blanc"))).any() else np.nonzero(pres)
print("boite", ys.min(), ys.max(), xs.min(), xs.max())
np.save(S + "corr/train/essai/boite.npy", np.array([ys.min(), ys.max(), xs.min(), xs.max()]))
h = np.histogram(ao[pres], bins=[0, 3, 10, 30, 60, 100, 150, 200, 256])[0]; print("histo ao autour", h)
