import numpy as np
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"; O = R + "revue/travail_nez/"
pos = np.load(R + "travail_m/capot_position.npy")[::-1]; A = np.asarray(Image.open(R + "revue/projet/texture/TBM960_CAPOT_ALBD.png").convert("RGB"))
Z = {"1": (10, 64, 1530, 1794), "5": (2604, 2632, 3729, 3814), "9": (3368, 3408, 2172, 2302), "11": (3849, 4072, 2072, 2108), "12": (3856, 3961, 2763, 2799), "13": (3895, 3931, 3872, 3938), "14": (3948, 4096, 2647, 2674), "15": (3959, 4020, 2660, 2791), "16": (4024, 4096, 2075, 2277)}
I = []
for k, (a, b, c, d) in Z.items():
    i = Image.fromarray(A[a:b, c:d]); 
    if i.height > i.width: i = i.rotate(90, expand=True)
    f = 6; i = i.resize((i.width * f, i.height * f), 0); ImageDraw.Draw(i).text((4, 4), k, fill=(0, 0, 255)); I.append(i)
W = Image.new("RGB", (max(i.width for i in I), sum(i.height + 8 for i in I)), "white"); y = 0
for i in I: W.paste(i, (0, y)); y += i.height + 8
W.save(O + "bord_ilots.png"); print(W.size)
# bande rouge attendue contre bande peinte dans les bandes etroites : hauteur y des changements de couleur
rouge = (A[..., 0] > 120) & (A[..., 1] < 60)
for k, (a, b, c, d) in Z.items():
    p = pos[a:b, c:d]; r = rouge[a:b, c:d]; m = (p[..., 0] > 5)
    if (m & r).any(): print(k, "rouge : y %.2f a %.2f" % (p[..., 2][m & r].min(), p[..., 2][m & r].max()), "s %.2f a %.2f" % ((p[..., 1][m & r] - 3.85).min(), (p[..., 1][m & r] - 3.85).max()), "| dans cette plage, pixels non rouges", int((m & ~r & (p[..., 2] > p[..., 2][m & r].min()) & (p[..., 2] < p[..., 2][m & r].max())).sum()), "sur", int((m & (p[..., 2] > p[..., 2][m & r].min()) & (p[..., 2] < p[..., 2][m & r].max())).sum()))
