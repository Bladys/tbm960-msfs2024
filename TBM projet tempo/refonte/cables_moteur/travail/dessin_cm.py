"""dessin_cm.py <vue|libre> <sortie.jpg> x0 y0 x1 y1 zoom [seul=PIECES] : apercu sans Blender (le vrai a gauche, notre forme a droite), toutes les pieces de l'essai.
libre : oeil=x,y,s vise=x,y,s champ=degres taille=LxH ; ou nom d'une vue de vues.txt.  dessin_cm.py cache : refait les pieces."""
import sys, os, pickle, math
import numpy as np
from PIL import Image
O = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); A = [a for a in sys.argv[1:] if "=" not in a]
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; ZO = T + "refonte/cables_moteur/travail/"; C = T + "refonte/essais/cables_moteur/dessin.pkl"
if A[0] == "cache":
    sys.argv = ["atelier.py"] + ([k + "=" + v for k, v in O.items()]); sys.path.insert(0, ZO); import atelier as AT; from finitions import F as FIN
    import pieces_bati as PB; PB.objet = lambda p, *a, **k: p; PB.booleen = PB.jette = PB.nettoie = lambda *a, **k: None; PB.en_piece = lambda o: o
    D, E = AT.tout(); X, K, N = [], [], []; noms = sorted(D)
    for i, m in enumerate(noms):
        t, q = AT.triangles(D[m])
        if not len(t): continue
        t = t.copy(); t[..., 2] = -3.85 - t[..., 2]; X.append(t); K.append(np.array([FIN[D[m].m[j]][0] if D[m].m[j] in FIN else (.8, 0, .8) for j in q])); N.append(np.full(len(t), i))
    pickle.dump((np.concatenate(X), np.concatenate(K), np.concatenate(N), noms), open(C, "wb")); print(sum(map(len, X)), "triangles", E); sys.exit()
X, K, N, noms = pickle.load(open(C, "rb"))
if "seul" in O: g = np.isin(N, [noms.index(m) for m in O["seul"].split(",")]); X, K, N = X[g], K[g], N[g]
if "sans" in O: g = ~np.isin(N, [noms.index(m) for m in O["sans"].split(",")]); X, K, N = X[g], K[g], N[g]
ss = 2
if A[0] in {l.split(";")[0] for l in open(ZO + "vues.txt", encoding="utf8")}:
    l = next(l for l in open(ZO + "vues.txt", encoding="utf8") if l.split(";")[0] == A[0]).split(";"); c = np.array([float(q) for q in l[1].split(",")]); d = np.array([float(q) for q in l[2].split(",")]); d /= np.linalg.norm(d); lg, fo = float(l[3]), float(l[4]); e = c + d * lg * fo / 36
    O.update(vise="%f,%f,%f" % (c[0], c[1], -3.85 - c[2]), oeil="%f,%f,%f" % (e[0], e[1], -3.85 - e[2]), champ=math.degrees(2 * math.atan(18 / fo)), taille=O.get("taille", "1200x900"), pres=O.get("pres", "1.5")); A = ["libre", A[1]]
if A[0] == "libre":
    e, c = (np.array([float(q) for q in O[k].split(",")]) for k in ("oeil", "vise")); W, H = (int(q) for q in O.get("taille", "1200x900").split("x")); d = c - e; d /= np.linalg.norm(d); r = np.cross(d, (0, 1, 0)); r = r / np.linalg.norm(r); r = -r if O.get("miroir") else r; u = np.cross(r, d); f = W / 2 / math.tan(math.radians(float(O.get("champ", 45))) / 2)
    q = X.reshape(-1, 3) - e; z = q @ d; P = np.stack([W / 2 + f * (q @ r) * -1 / z, H / 2 - f * (q @ u) / z], 1); ph = None; oeil = e
else:
    sys.path.insert(0, T + "refonte/tuyaux/essais"); import mire
    b = [int(v) for v in A[2:6]]; k = float(A[6]); P, z = mire.pix(A[0], X.reshape(-1, 3)); P = (P - b[:2]) * k; W, H = int((b[2] - b[0]) * k), int((b[3] - b[1]) * k); ph = Image.open(mire.VD + "v%s.png" % A[0]).convert("RGB").crop(b).resize((W, H), Image.LANCZOS); oeil = mire.oeil(A[0])
W2, H2 = W * ss, H * ss; P = P.reshape(-1, 3, 2) * ss; z = z.reshape(-1, 3); n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; v = oeil - X.mean(1); v /= np.linalg.norm(v, axis=1)[:, None]; n = np.where((n * v).sum(1)[:, None] < 0, -n, n)
L = np.array([.45, .75, -.35]); L /= np.linalg.norm(L); hv = v + L; hv /= np.linalg.norm(hv, axis=1)[:, None]; col = np.clip(K, 0, 1) * (.30 + .75 * np.clip(n @ L, 0, 1) + .25 * np.clip((n * v).sum(1), 0, 1))[:, None] + .22 * np.clip((n * hv).sum(1), 0, 1)[:, None] ** 24; col = np.clip(col, 0, 1) ** (1 / 2.2) * 255
idt = np.full((H2, W2), -1, np.int32); zb = np.full((H2, W2), 1e9, np.float32); im = np.full((H2, W2, 3), 45, np.uint8)
a, bb, c = P[:, 0], P[:, 1], P[:, 2]; ar = (bb[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (bb[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); x0, x1 = np.floor(P[..., 0].min(1)), np.ceil(P[..., 0].max(1)); y0, y1 = np.floor(P[..., 1].min(1)), np.ceil(P[..., 1].max(1)); w = 1 / z
ok = (z.min(1) > float(O.get("pres", 1))) & (x1 >= 0) & (y1 >= 0) & (x0 < W2) & (y0 < H2) & (np.abs(ar) > 1e-9)
for i in np.nonzero(ok)[0]:
    u0, u1, v0, v1 = int(max(x0[i], 0)), int(min(x1[i] + 1, W2)), int(max(y0[i], 0)), int(min(y1[i] + 1, H2))
    if u0 >= u1 or v0 >= v1: continue
    x = np.arange(u0, u1) + .5; y = (np.arange(v0, v1) + .5)[:, None]; l1 = ((x - a[i, 0]) * (c[i, 1] - a[i, 1]) - (y - a[i, 1]) * (c[i, 0] - a[i, 0])) / ar[i]; l2 = ((bb[i, 0] - a[i, 0]) * (y - a[i, 1]) - (bb[i, 1] - a[i, 1]) * (x - a[i, 0])) / ar[i]; l0 = 1 - l1 - l2; m = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
    if not m.any(): continue
    dd = 1 / (l0 * w[i, 0] + l1 * w[i, 1] + l2 * w[i, 2]); s = zb[v0:v1, u0:u1]; m &= dd < s; s[m] = dd[m]; im[v0:v1, u0:u1][m] = col[i]; idt[v0:v1, u0:u1][m] = N[i]
r_ = Image.fromarray(im).resize((W, H), Image.LANCZOS)
if ph is not None: q = Image.new("RGB", (2 * W + 8, H), "white"); q.paste(ph, (0, 0)); q.paste(r_, (W + 8, 0)); r_ = q
r_.save(A[1], quality=92); print(A[1], r_.size)
if "pix" in O:
    for q in O["pix"].split(";"): x, y = (int(float(v)) * ss for v in q.split(",")); print(q, noms[idt[y, x]] if idt[y, x] >= 0 else "-", zb[y, x], *((np.round(e + zb[y, x] * (d - (x - W2 / 2) / (f * ss) * r - (y - H2 / 2) / (f * ss) * u), 2)) if A[0] == "libre" else ()))
