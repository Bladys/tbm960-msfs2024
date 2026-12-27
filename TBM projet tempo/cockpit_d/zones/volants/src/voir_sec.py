# -*- coding: utf-8 -*-
"""Image immediate de l'essai a sec (tampon de profondeur en numpy) : faces vues de dos en rouge. voir_sec.py BAS|HAUT vue..."""
import sys, pickle, math; import numpy as np; from PIL import Image
V = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/"; T = pickle.load(open(V + "travail/sec.pkl", "rb"))
COL = dict(corps_volant=(.55, .56, .6), cuir_poignee=(.42, .4, .4), alu_anodise_noir=(.35, .37, .42), rouge_vif=(.9, .1, .1), noir_brillant=(.25, .25, .3), noir_satin=(.4, .4, .43), noir_mat=(.3, .3, .32), fond_joint=(.12, .12, .13), sigle=(.95, .95, .97), couture_noire=(.2, .2, .2), acier=(.8, .8, .82), palonnier=(.5, .52, .53), chrome=(.9, .9, .92), caoutchouc=(.25, .25, .25), peinture_satinee=(.42, .43, .46), acier_zingue=(.8, .78, .7), alu_satine=(.85, .85, .88), laiton=(.85, .7, .35))
def tris(ou, garde=None):
    A, C, K = [], [], []
    for (q, n), (v, F, M, m) in T.items():
        if q != ou or n.startswith("outil") or (garde and not any(n.startswith(g) for g in garde)): continue
        P = v @ M[:3, :3].T + M[:3, 3]
        if isinstance(F, np.ndarray): t = np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); c = np.tile((.5, .51, .55) if "CUIR" not in n else (.42, .4, .4), (len(t), 1))
        else: t = np.array([(f[0], f[i], f[i + 1]) for f in F for i in range(1, len(f) - 1)]); c = np.array([COL.get(k, (.6, .3, .6)) for f, k in zip(F, m) for _ in range(len(f) - 2)])
        A.append(P[t]); C.append(c); K += [n] * len(t)
    return np.concatenate(A), np.concatenate(C), np.array(K)
def rend(A, C, oeil, vise, champ, W=1000, H=640, miroir=True):
    if miroir: A = np.concatenate([A, A[:, ::-1] * [-1, 1, 1]]); C = np.concatenate([C, C])
    o = np.asarray(oeil, float); d = np.asarray(vise, float) - o; d /= np.linalg.norm(d); r = np.cross(d, [0, 1., 0]) * 1; r = -np.cross([0, 1., 0], d) if False else r; r /= np.linalg.norm(r); u = np.cross(r, d); f = W / 2 / math.tan(math.radians(champ / 2)); X = A - o; z = X @ d; x = W / 2 + f * (X @ r) / z; y = H / 2 - f * (X @ u) / z; n = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; dos = (n * (A.mean(1) - o)).sum(1) > 0; L = np.array([.45, .75, -.5]); L /= np.linalg.norm(L); nn = np.where(dos[:, None], -n, n); sh = .22 + .6 * np.clip(nn @ L, 0, 1) + .18 * np.clip(-(nn @ d), 0, 1); c = np.where(dos[:, None], np.array([1., .05, .05]) * sh[:, None], C * sh[:, None]); I = np.full((H, W, 3), .07); Z = np.full((H, W), 1e9); ok = (z > .5).all(1) & (x.max(1) > 0) & (x.min(1) < W) & (y.max(1) > 0) & (y.min(1) < H)
    for i in np.nonzero(ok)[0]:
        x0, x1, y0, y1 = max(int(x[i].min()), 0), min(int(x[i].max()) + 1, W - 1), max(int(y[i].min()), 0), min(int(y[i].max()) + 1, H - 1)
        if x1 < x0 or y1 < y0: continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5); a, b, cc = (np.array([x[i, k], y[i, k]]) for k in range(3)); D = (b[0] - a[0]) * (cc[1] - a[1]) - (cc[0] - a[0]) * (b[1] - a[1])
        if abs(D) < 1e-9: continue
        w1 = ((gx - a[0]) * (cc[1] - a[1]) - (cc[0] - a[0]) * (gy - a[1])) / D; w2 = ((b[0] - a[0]) * (gy - a[1]) - (gx - a[0]) * (b[1] - a[1])) / D; m = (w1 >= -1e-6) & (w2 >= -1e-6) & (w1 + w2 <= 1 + 1e-6)
        if not m.any(): continue
        iz = (1 - w1 - w2) / z[i, 0] + w1 / z[i, 1] + w2 / z[i, 2]; zz = 1 / np.maximum(iz, 1e-9); s = np.s_[y0:y1 + 1, x0:x1 + 1]; q = m & (zz < Z[s]); Z[s][q] = zz[q]; I[s][q] = c[i]
    return Image.fromarray((np.clip(I, 0, 1) ** .75 * 255).astype(np.uint8))
def cam(p, d, cap, site): c, s = math.radians(cap), math.radians(site); q = np.array([0, 0, -1.]) * math.cos(c) * math.cos(s) + np.cross([0, 1., 0], [0, 0, -1.]) * math.sin(c) * math.cos(s) + np.array([0, 1., 0]) * math.sin(s); return np.asarray(p, float) + q * d / 25.4, p
VUES = dict(oeil=((11.4, 25.2, -135), (12.0, 7.5, -117), 62), volant=(*cam((12.55, 9.7, -119.6), 640, -26, 20), 34), dos=(*cam((13.7, 8.9, -118.4), 520, -125, 12), 36), bas=(*cam((12.55, 8, -118), 520, -30, -35), 36), ped=(*cam((11.35, -9.5, -105.5), 760, 8, 42), 32), pedale=(*cam((11.35, -9, -105.5), 520, 40, 30), 34), pdos=(*cam((11.35, -9, -105.5), 700, 150, 30), 34), poi=(*cam((22.6, -.4, -112.4), 330, 90, 6), 28), poi2=(*cam((22.6, -.4, -112.4), 330, 55, 20), 28), ext=(*cam((12.55 + 112 / 25.4, 8.152 + 92 / 25.4, -119.6), 330, -38, 24), 30), int=(*cam((12.55 - 112 / 25.4, 8.152 + 92 / 25.4, -119.6), 330, -30, 22), 30), moyeu=(*cam((12.55, 8.4, -120), 330, -20, 20), 30))
if __name__ == "__main__":
    ou = sys.argv[1]; A, C, K = tris(ou); print(len(A)); L = [rend(A, C, *VUES[v], W=900, H=560, miroir=ou == "BAS") for v in sys.argv[2:]]; W = Image.new("RGB", (900 * min(2, len(L)), 560 * ((len(L) + 1) // 2)))
    for i, im in enumerate(L): W.paste(im, (900 * (i % 2), 560 * (i // 2)))
    W.save(V + "crops/sec.png"); print(W.size)
