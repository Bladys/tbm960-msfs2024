"""Surfaces vraiment confondues (moins de .0015 po = .04 mm) entre triangles non voisins, visibles de l'exterieur : position, pieces, couleurs des deux."""
import sys, time; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_gauche")
from ras import *
S = Scene(); t = time.time(); EPS = .0015
fn0 = np.cross(S.V[S.F[:, 1]] - S.V[S.F[:, 0]], S.V[S.F[:, 2]] - S.V[S.F[:, 0]]); nn0 = fn0 / np.maximum(np.linalg.norm(fn0, axis=1, keepdims=True), 1e-12)
op = np.array([S.tex[m][4] in ("OPAQUE", "MASK") and S.tex[m][6] not in ("TBM960_ETIQUETTES", "Registration_Number") for m in range(len(S.mats))])[S.mat]
def coul(tri, b):
    u = (S.U[S.F[tri]] * b[..., None]).sum(1); r = np.zeros((len(tri), 3)); mt = S.mat[tri]
    for k in np.unique(mt):
        q = mt == k; f = S.tex[k]
        r[q] = lit(S.image(f[0]), u[q, 0], u[q, 1])[:, :3] if f[0] else np.array(f[3][:3]) * 255
    return r
def go(nom, c, d, large, px, ratio, h=(0, 1, 0)):
    z = np.array(d, float); z /= np.linalg.norm(z); x = np.cross(h, z); x /= np.linalg.norm(x); y = np.cross(z, x); W, H = px, int(px * ratio); e = W / large; c = np.array(c, float); Q = S.V - c; X = Q @ x * e + W / 2; Y = H / 2 - Q @ y * e; Z = Q @ z
    g0 = op & (nn0 @ z > .15); ZB, TI, b1, b2 = raster(X, Y, Z, S.F, W, H, g0); vis = np.zeros(len(S.F), bool); vis[np.unique(TI[TI >= 0])] = True; res = []
    tours = [g0 & ~vis] + [g0 & vis & (np.random.default_rng(i).random(len(S.F)) < .5) for i in range(2)]
    for g in tours:
        Zb, Tb, c1, c2 = raster(X, Y, Z, S.F, W, H, g); q = np.nonzero((TI >= 0) & (Tb >= 0) & (Tb != TI) & (ZB - Zb < EPS))[0]
        if not len(q): continue
        a, b = TI[q], Tb[q]; k = (nn0[a] * nn0[b]).sum(1) > .999; k &= ~(np.abs(S.V[S.F[a]][:, :, None] - S.V[S.F[b]][:, None, :]).max(-1) < 2e-3).any((1, 2)); q, a, b = q[k], a[k], b[k]
        if len(q): res.append((q, a, b, ZB[q] - Zb[q], coul(a, np.stack([1 - b1[q] - b2[q], b1[q], b2[q]], 1)), coul(b, np.stack([1 - c1[q] - c2[q], c1[q], c2[q]], 1))))
    if not res: print("==", nom, "rien, %.0f s" % (time.time() - t), flush=True); return
    q, a, b, dz, ca, cb = (np.concatenate(v) for v in zip(*res)); _, i = np.unique(q, return_index=True); q, a, b, dz, ca, cb = q[i], a[i], b[i], dz[i], ca[i], cb[i]; dc = np.abs(ca - cb).max(1); print("==", nom, len(q), "px confondus, dont", int((dc > 25).sum()), "de couleur differente, %.0f s" % (time.time() - t), flush=True)
    ys, xs = q // W, q % W; P_ = c + ((xs + .5 - W / 2) / e)[:, None] * x + ((H / 2 - ys - .5) / e)[:, None] * y + ZB[q][:, None] * z; m = dc > 25; cell = np.round(P_[m] / 3).astype(int); u, inv, n = np.unique(cell, axis=0, return_inverse=True, return_counts=True); inv = inv.ravel()
    for j in np.argsort(-n)[:9]:
        if n[j] < 4: continue
        s = np.nonzero(m)[0][inv == j]; print("   %5d px  milieu %.2f %.2f %.2f  %s|%s  %s|%s  %s / %s  ecart %.4f" % (n[j], *np.median(P_[s], 0), S.noms[S.pid[a[s[0]]]].split(":")[1], S.noms[S.pid[b[s[0]]]].split(":")[1], S.tex[S.mat[a[s[0]]]][6][7:], S.tex[S.mat[b[s[0]]]][6][7:], np.median(ca[s], 0).astype(int), np.median(cb[s], 0).astype(int), np.median(dz[s])), flush=True)
for a in (-100, -155, -215, -275, -335): go("gauche a %d" % a, (0, 3, a), (1, 0, 0), 62, 1300, 1.05)
for a in (-100, -190, -280): go("dessus a %d" % a, (0, 0, a), (0, 1, 0), 60, 1200, 1.5, (1, 0, 0)); go("ventre a %d" % a, (0, 0, a), (0, -1, 0), 60, 1200, 1.5, (1, 0, 0))
