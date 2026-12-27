# ou se perd la surface du dernier niveau : choix des triangles, carreaux, reduction
import sys; sys.path.insert(0, "refonte/decoupe/travail"); from banc_dernier import *
A = images(REF, CAM); plein = A < 1e5
def note(nom, X):
    B = images(X, CAM); trou = plein & (B > A + .25); g5, g10 = erode(trou, 4), erode(trou, 8); print("%-40s %7d triangles ; manque %.3f %%, plus de 16 cm %.3f %%, plus de 32 cm %.3f %%" % (nom, len(X), 100 * trou.sum() / plein.sum(), 100 * g5.sum() / plein.sum(), 100 * g10.sum() / plein.sum()), flush=True); return trou
d, m0 = dens; choix = []; car = []; gro = []; pas = .06; vit = []
for m in DC.MODELES:
    md = g.modele == m; c = g.X.mean(1) - axe; c[:, 2] = 0; v = (g.atlas == "V") & md & ((g.normale * c).sum(1) > 0) & (g.aire > 1e-7); t = (md & ~np.isin(g.atlas, list("VLEIJUHN"))) | v; o = np.nonzero(t & g.vu & (px > 0))[0]; o = o[np.argsort(d[o])]; c = np.cumsum(px[o]); mm = min(m0, float(d[o[np.searchsorted(c, .5 * c[-1])]]))
    i = np.nonzero(t & g.vu & (((px > 0) & (d >= .25 * mm)) | v))[0]; choix.append(i); Y, s = LO.decoupe(g.X[i].reshape(-1, 3), np.arange(3 * len(i)).reshape(-1, 3), pas); X, T, k = LO.carreaux(Y, pas); F = X[T]; a = np.linalg.norm(np.cross(F[:, 1] - F[:, 0], F[:, 2] - F[:, 0]), axis=1) / 2; c = RD.morceaux(T); gros = (np.bincount(c, a) > 6 * pas ** 2)[c]; car.append(F); gro.append(F[gros]); print("   ", m, "densite du module %.2f, de la peau %.2f ; %d triangles choisis, %d carreaux, %d gardes" % (mm, m0, len(i), len(F), gros.sum()))
note("tout ce qui se voit", g.X[g.vu & OP & (px > 0)]); note("triangles choisis", g.X[np.concatenate(choix)]); note("carreaux de 6 cm", np.concatenate(car)); note("gros morceaux seulement", np.concatenate(gro))
for k, x in enumerate(gro): np.save(D2 + "/carreaux_%s.npy" % DC.MODELES[k], x)
