import numpy as np
from PIL import Image; Image.MAX_IMAGE_PIXELS = None
S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"; T = S + "travail/"
O = open(T + "finitions_ordre.txt", encoding="utf-8").read().split("\n")
num = np.round((np.asarray(Image.open(T + "soute_finition.png").convert("RGB"))[..., 0].astype(np.float32) - .5) / 2).astype(int) - 1
ao = np.asarray(Image.open(T + "soute_ao.png").convert("L")); P = np.asarray(np.load(T + "soute_position.npy", mmap_mode="r")[::-1])
alb = np.asarray(Image.open(S + "projet/texture/TBM960_SOUTE_ALBD.png").convert("RGB")); cmp_ = np.asarray(Image.open(S + "projet/texture/TBM960_SOUTE_COMP.png").convert("RGB"))
m = num == O.index("mastic_porte"); s = num == O.index("soute_blanc")
z = (P[..., 1] > 58.6) & (P[..., 1] < 60.6) & (P[..., 0] > 5.6) & (P[..., 0] < 7.2) & (P[..., 2] > -31.0) & (P[..., 2] < -28.4)
for nom, k in (("peau", z & s), ("mastic", z & m)):
    ys, xs = np.nonzero(k); print(nom, k.sum(), ys.min(), ys.max(), xs.min(), xs.max())
ys, xs = np.nonzero(z & s); cy, cx = int(np.median(ys)), int(np.median(xs)); y0, x0 = max(cy - 60, 0), max(cx - 100, 0); f = (slice(y0, y0 + 120), slice(x0, x0 + 200))
A = [np.repeat(ao[f][..., None], 3, 2), alb[f], np.repeat(cmp_[f][..., :1], 3, 2)]
im = Image.new("RGB", (1000, 3 * 610), "red")
for i, a in enumerate(A): im.paste(Image.fromarray(a.astype(np.uint8)).resize((1000, 600), Image.NEAREST), (0, i * 610))
im.save(S + "corr/train/img/ao_mastic.png"); print("boite", y0, x0, "px", )
