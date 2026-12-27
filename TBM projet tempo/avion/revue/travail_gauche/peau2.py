"""Surfaces confondues : deux faces visibles, vues de face, a moins de EPS l'une de l'autre au meme pixel et de couleur differente => scintillement possible dans le simulateur."""
import sys, time; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_gauche")
from ras import *
from collections import Counter
S = Scene(); t = time.time(); EPS = .012
def couche(X, Y, Z, garde, W, H, ZB, TI):
    """deuxieme surface sous la premiere : on eloigne tout ce qui est la premiere couche, en ne gardant que les triangles d'une autre piece/materiau ou non voisins"""
    return None
def go(nom, c, d, large, px, ratio, h=(0, 1, 0)):
    z = np.array(d, float); z /= np.linalg.norm(z); x = np.cross(h, z); x /= np.linalg.norm(x); y = np.cross(z, x); W, H = px, int(px * ratio); e = W / large; c = np.array(c, float); Q = S.V - c; X = Q @ x * e + W / 2; Y = H / 2 - Q @ y * e; Z = Q @ z
    fn = np.cross(S.V[S.F[:, 1]] - S.V[S.F[:, 0]], S.V[S.F[:, 2]] - S.V[S.F[:, 0]]); face = fn @ z > .05 * np.linalg.norm(fn, axis=1); op = np.array([S.tex[m][4] in ("OPAQUE", "MASK") and S.tex[m][6] not in ("TBM960_ETIQUETTES", "Registration_Number") for m in range(len(S.mats))]); g0 = op[S.mat] & face
    ZB, TI, _, _ = raster(X, Y, Z, S.F, W, H, g0); vis = np.zeros(len(S.F), bool); vis[np.unique(TI[TI >= 0])] = True
    # deuxieme passage : les triangles gagnants sont retires un pixel sur deux classes (pairs / impairs) : on refait le rendu sans eux
    r = []
    ZB2, TI2, _, _ = raster(X, Y, Z, S.F, W, H, g0 & ~vis); m = (TI >= 0) & (TI2 >= 0) & (ZB - ZB2 < EPS)          # triangles jamais gagnants mais presque a fleur
    # et entre gagnants : on retire une moitie au hasard
    rng = np.random.default_rng(1); ec = m.copy(); T2 = TI2.copy()
    for _ in range(3):
        moit = rng.random(len(S.F)) < .5; Zb, Tb, _, _ = raster(X, Y, Z, S.F, W, H, g0 & vis & moit); q = (TI >= 0) & (Tb >= 0) & (Tb != TI) & (ZB - Zb < EPS); T2[q & ~ec] = Tb[q & ~ec]; ec |= q
    i = np.nonzero(ec)[0]; a, b = TI[i], T2[i]; n1 = fn[a] / np.linalg.norm(fn[a], axis=1, keepdims=True); n2 = fn[b] / np.linalg.norm(fn[b], axis=1, keepdims=True); k = (n1 * n2).sum(1) > .995; part = (S.F[a][:, :, None] == S.F[b][:, None, :]).any((1, 2)); part |= (np.abs(S.V[S.F[a]][:, :, None] - S.V[S.F[b]][:, None, :]).max(-1) < 1e-4).any((1, 2)); k &= ~part; i, a, b = i[k], a[k], b[k]
    print("==", nom, len(i), "pixels confondus de triangles non voisins, %.0f s" % (time.time() - t), flush=True)
    if not len(i): return
    dz = np.maximum(ZB[i] - ZB2[i], 0); k = S.mat[a] * 10000000 + S.mat[b] * 100000 + S.pid[a] * 100 + S.pid[b]; u, n = np.unique(k, return_counts=True)
    for j in np.argsort(-n)[:14]:
        if n[j] < 6: continue
        q = i[k == u[j]]; ys, xs = q // W, q % W; P_ = c + ((xs + .5 - W / 2) / e)[:, None] * x + ((H / 2 - ys - .5) / e)[:, None] * y + ZB[q][:, None] * z; md = np.median(P_, 0)
        print("   %6d px %s / %s   %s / %s  milieu %.1f %.1f %.1f  x %.1f..%.1f y %.1f..%.1f a %.1f..%.1f" % (n[j], S.noms[S.pid[a[k == u[j]][0]]], S.noms[S.pid[b[k == u[j]][0]]], S.tex[S.mat[a[k == u[j]][0]]][6], S.tex[S.mat[b[k == u[j]][0]]][6], *md, P_[:, 0].min(), P_[:, 0].max(), P_[:, 1].min(), P_[:, 1].max(), P_[:, 2].min(), P_[:, 2].max()), flush=True)
for a in (-100, -160, -220, -280, -340): go("gauche a %d" % a, (0, 3, a), (1, 0, 0), 62, 1500, 1.05)
for a in (-100, -160, -220, -280, -340): go("dessus a %d" % a, (0, 0, a), (0, 1, 0), 62, 1500, .9, (1, 0, 0))
for a in (-100, -160, -220, -280, -340): go("ventre a %d" % a, (0, 0, a), (0, -1, 0), 62, 1500, .9, (1, 0, 0))
