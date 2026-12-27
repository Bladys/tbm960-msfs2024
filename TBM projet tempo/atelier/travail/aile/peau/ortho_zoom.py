"""zoom redresse (x, a) de la photo RIAT avec, en surimpression, les bords du modele (ouverture du train, joints peints)"""
import sys; sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/peau")
from sup_riat import *
from scipy.ndimage import map_coordinates, gaussian_filter
x0, x1, a0, a1, k = [float(v) for v in sys.argv[1:6]]; X, Y = np.meshgrid(np.arange(x0, x1, 1 / k), np.arange(a0, a1, -1 / k)); yb = G.y_bas(np.clip(X.ravel(), 29.7, 239.5), Y.ravel()); q = proj(np.stack([X.ravel(), yb, Y.ravel()], 1)); im = np.asarray(Image.open(P).convert("L"), float); o = map_coordinates(im, [q[:, 1], q[:, 0]], order=1, mode="constant").reshape(X.shape)
m = gaussian_filter(o, 3.0 * k); d = o - m; sd = np.sqrt(gaussian_filter(np.minimum(d * d, 300), 5 * k)); v = np.clip(128 + 45 * d / np.maximum(sd, 2.0), 0, 255).astype("uint8"); I = Image.fromarray(v).convert("RGB"); J = I.copy(); g = ImageDraw.Draw(J); pt = lambda x, a: ((x - x0) * k, (a0 - a) * k)
o_ = [pt(*c) for c in G.OUVERTURE_TRAIN]; g.line(o_ + [o_[0]], fill=(255, 0, 0)); g.line([pt(50.8, -166.9), pt(33.7, -168.0)], fill=(0, 220, 0)); g.line([pt(37.1, -146.0), pt(30.2, -146.0)], fill=(0, 220, 0)); g.line([pt(108.1, -132.0), pt(109.8, -162.0)], fill=(0, 220, 0))
for g_ in (ImageDraw.Draw(I), g):
    for x in range(int(np.ceil(x0)), int(x1) + 1): g_.line([pt(x, a0), ((x - x0) * k, 14 if x % 5 == 0 else 6)], fill=(255, 0, 0)); (x % 5 == 0) and g_.text((pt(x, a0)[0] + 2, 12), str(x), fill=(255, 0, 0))
    for a in range(int(a1), int(a0) + 1): g_.line([(0, (a0 - a) * k), (14 if a % 5 == 0 else 6, (a0 - a) * k)], fill=(255, 0, 0)); (a % 5 == 0) and g_.text((16, (a0 - a) * k - 5), str(a), fill=(255, 0, 0))
W = Image.new("RGB", (I.width * 2 + 10, I.height)); W.paste(I, (0, 0)); W.paste(J, (I.width + 10, 0)); W.save(M + "ref/" + sys.argv[6], quality=92); print(W.size)
