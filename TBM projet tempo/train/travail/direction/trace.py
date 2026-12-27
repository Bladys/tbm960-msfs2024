"""Trace logiciel des maillages du banc d'essai, dans la camera d'une photo : photo | modele | aretes du modele sur la photo."""
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/direction"); sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"); sys.dont_write_bytecode = True
import numpy as np, io, contextlib
from PIL import Image, ImageDraw
from pose import *
with contextlib.redirect_stdout(io.StringIO()):
    import cotes_train as K
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/direction/"
H2T = np.linalg.inv(np.asarray(K.T2H, float))
COUL = {"train_blanc": (232, 230, 220), "soute_blanc": (226, 218, 196), "acier_chaud": (120, 96, 72), "acier_nu": (150, 146, 140), "acier_usine": (185, 185, 185), "acier_poli": (215, 215, 220), "acier_phosphate": (84, 80, 78), "cadmium_jaune": (190, 160, 80), "or_verin": (205, 165, 70), "visserie": (165, 160, 150), "inox": (200, 200, 200), "rouge_vif": (200, 30, 30), "gris_boitier": (110, 114, 120), "joint_brun": (90, 60, 40), "chrome": (225, 228, 235), "alu_brut": (190, 192, 196), "mastic_creme": (215, 200, 160), "bronze": (170, 130, 80), "anodise_gris": (120, 122, 128)}
def charge(f, noms, repere="T"):
    Z = np.load(D + f); L = []
    for n in sorted({k.split("|")[0] for k in Z.files}):
        if noms is None or n in noms:
            V = Z[n + "|V"]; N = Z[n + "|N"]
            if repere == "T": V = V @ H2T[:3, :3].T + H2T[:3, 3]; N = N @ H2T[:3, :3].T
            c = np.array([COUL.get(x, (200, 0, 200)) for x in Z[n + "|noms"]], float)[Z[n + "|m"]]; L.append((n, V, Z[n + "|F"], N, c))
    return L
def cale(P3, P2, q0s, f=F):
    P3, P2 = np.asarray(P3, float), np.asarray(P2, float); b = None
    for q0 in q0s:
        try: s = least_squares(lambda q: (proj(P3, q, f) - P2).ravel(), q0, loss="soft_l1", f_scale=3.0, max_nfev=500)
        except Exception: continue
        z = Ro.from_rotvec(s.x[:3]).apply(P3)[:, 2] + s.x[5]
        if (z > .5).all() and (b is None or s.cost < b.cost): b = s
    e = np.linalg.norm(proj(P3, b.x, f) - P2, axis=1); return b.x, e
def rend(L, q, t=(950, 712), f=F, lum=(-.35, -.75, -.55), k=1.0):
    w, h = round(t[0] * k), round(t[1] * k); Z = np.full((h, w), 1e9); I = np.zeros((h, w, 3)); R = Ro.from_rotvec(q[:3]); lum = np.array(lum) / np.linalg.norm(lum); A = []
    for n, V, T, N, c in L:
        C = R.apply(V) + q[3:6]; p = np.stack([(CX + f * C[:, 0] / C[:, 2]) * k, (CY + f * C[:, 1] / C[:, 2]) * k], 1); NC = R.apply(N.reshape(-1, 3)).reshape(-1, 3, 3); a, b, d = p[T[:, 0]], p[T[:, 1]], p[T[:, 2]]; ar = (b[:, 0] - a[:, 0]) * (d[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (d[:, 0] - a[:, 0])
        for i in np.nonzero(ar < -1e-6)[0]:                                    # faces tournees vers la camera (y vers le bas)
            q_ = np.stack([a[i], b[i], d[i]]); x0, y0 = np.floor(q_.min(0)).astype(int); x1, y1 = np.ceil(q_.max(0)).astype(int); x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, w - 1), min(y1, h - 1)
            if x1 < x0 or y1 < y0: continue
            X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); u = ((X - a[i, 0]) * (d[i, 1] - a[i, 1]) - (Y - a[i, 1]) * (d[i, 0] - a[i, 0])) / ar[i]; v = ((b[i, 0] - a[i, 0]) * (Y - a[i, 1]) - (b[i, 1] - a[i, 1]) * (X - a[i, 0])) / ar[i]; m = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
            if not m.any(): continue
            z = 1 / ((1 - u - v) / C[T[i, 0], 2] + u / C[T[i, 1], 2] + v / C[T[i, 2], 2]); g = Z[y0:y1 + 1, x0:x1 + 1]; m &= z < g
            if not m.any(): continue
            nn = (1 - u - v)[..., None] * NC[i, 0] + u[..., None] * NC[i, 1] + v[..., None] * NC[i, 2]; nn /= np.maximum(np.linalg.norm(nn, axis=2, keepdims=True), 1e-9); s = .30 + .55 * np.maximum(nn @ lum, 0) + .25 * np.maximum(-nn[..., 2], 0); g[m] = z[m]; I[y0:y1 + 1, x0:x1 + 1][m] = (c[i] * np.minimum(s, 1.08)[..., None])[m]
        # aretes vives et contours
        G = np.cross(C[T[:, 1]] - C[T[:, 0]], C[T[:, 2]] - C[T[:, 0]]); G /= np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-12); key = {}; W = np.round(V, 4); _, idx = np.unique(W, axis=0, return_inverse=True); idx = idx.ravel()
        for t_ in range(len(T)):
            for r in range(3):
                e = tuple(sorted((idx[T[t_, r]], idx[T[t_, (r + 1) % 3]]))); key.setdefault(e, []).append((t_, T[t_, r], T[t_, (r + 1) % 3]))
        for v in key.values():
            if len(v) == 2:
                f1, f2 = v[0][0], v[1][0]; s1, s2 = ar[f1] < 0, ar[f2] < 0
                if (s1 or s2) and ((s1 != s2) or G[f1] @ G[f2] < .80): A.append((p[v[0][1]], p[v[0][2]], C[v[0][1], 2], C[v[0][2], 2], s1 != s2))
    return np.clip(I, 0, 255).astype(np.uint8), Z, A
def aretes(im, A, Z, k, eps=.03):
    g = ImageDraw.Draw(im)
    for a, b, za, zb, sil in A:
        n = max(2, int(np.hypot(*(b - a)) / 3)); ok = []
        for t in np.linspace(0, 1, n):
            p = a + (b - a) * t; z = 1 / ((1 - t) / za + t / zb); x, y = int(round(p[0])), int(round(p[1])); y0, y1, x0, x1 = max(y - 1, 0), y + 2, max(x - 1, 0), x + 2
            ok.append(0 <= x < Z.shape[1] and 0 <= y < Z.shape[0] and z < np.max(Z[y0:y1, x0:x1]) + eps)
        P = [a + (b - a) * t for t in np.linspace(0, 1, n)]
        for i in range(n - 1):
            if ok[i] and ok[i + 1]: g.line([tuple(P[i]), tuple(P[i + 1])], fill=(255, 40, 40) if sil else (0, 170, 255), width=max(1, round(k)))
    return im
def planche(photo, L, q, sortie, k=1.0, cadre=None, f=F):
    I, Z, A = rend(L, q, k=k, f=f); ph = Image.open(D + "photo/" + photo + ".png").convert("RGB"); ph = ph.resize((round(ph.width * k), round(ph.height * k)), Image.LANCZOS); mo = Image.fromarray(np.where((Z < 1e8)[..., None], I, 60).astype(np.uint8)); su = aretes(ph.copy(), A, Z, k)
    c = tuple(round(v * k) for v in cadre) if cadre else (0, 0, ph.width, ph.height); T = [i.crop(c) for i in (ph, mo, su)]; W = Image.new("RGB", (sum(i.width for i in T) + 20, T[0].height), "white"); x = 0
    for i in T: W.paste(i, (x, 0)); x += i.width + 10
    W.save(D + "photo/" + sortie, quality=88); return W.size
