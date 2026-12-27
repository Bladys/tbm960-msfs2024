"""intrados de l'aile gauche vu de dessous, redresse en vrai plan (x, a) avec la camera cam_riat (plaques) ; contraste local"""
import sys; sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/peau")
from sup_riat import *
from scipy.ndimage import map_coordinates, gaussian_filter
x0, x1, k = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]); xs = np.arange(x0, x1, 1 / k); as_ = np.arange(-128, -178, -1 / k); X, Y = np.meshgrid(xs, as_); yb = G.y_bas(np.clip(X.ravel(), 29.7, 239.5), Y.ravel()); q = proj(np.stack([X.ravel(), yb, Y.ravel()], 1)); im = np.asarray(Image.open(P).convert("L"), float); o = map_coordinates(im, [q[:, 1], q[:, 0]], order=1, mode="constant").reshape(X.shape)
s = 3.5 * k; m = gaussian_filter(o, s); d = o - m; sd = np.sqrt(gaussian_filter(np.minimum(d * d, 200), 2 * s)); v = np.clip(128 + 45 * d / np.maximum(sd, 2.0), 0, 255).astype("uint8"); I = Image.fromarray(v).convert("RGB"); g = ImageDraw.Draw(I)
for x in range(int(np.ceil(x0 / 5)) * 5, int(x1), 5): g.line([((x - x0) * k, 0), ((x - x0) * k, 8 if x % 10 else 16)], fill=(255, 0, 0)); (x % 10 == 0) and g.text(((x - x0) * k + 2, 4), str(x), fill=(255, 0, 0))
for a in range(-175, -128, 5): g.line([(0, (-128 - a) * k), (10, (-128 - a) * k)], fill=(255, 0, 0)); g.text((12, (-128 - a) * k - 5), str(a), fill=(255, 0, 0))
I.save(M + "ref/" + sys.argv[4], quality=92); print(I.size)
# profil moyen le long de la corde : lignes droites dans le sens de la corde
b = (as_ < -141) & (as_ > -158); pr = np.median(d[b], 0); pr = pr - gaussian_filter(pr, 2.0 * k); i = np.argsort(pr)[:400]; c = sorted({round(float(xs[j]), 0) for j in i[:120]}); print("colonnes sombres (x) :", c)
