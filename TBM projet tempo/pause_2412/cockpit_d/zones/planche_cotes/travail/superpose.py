# -*- coding: utf-8 -*-
"""superpose.py : dessine les aretes de ma forme haute par-dessus une photo calee, vue de la meme camera : hauteurs et places se verifient d'un coup d'oeil.
superpose.py photo nom u0 u1 v0 v1 plan [largeur=1800] [gamma=1.4] [marge=0]   (cadre donne par un rectangle de la tole)"""
import sys, os, time
a = sys.argv[1:]; sys.argv = ["apercu.py"]
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src"); sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/travail"); sys.dont_write_bytecode = True
import pickle, numpy as np
Z = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/"; CA = Z + "travail/scene.pkl"; src = max(os.path.getmtime(Z + "src/" + f) for f in os.listdir(Z + "src") if f.endswith(".py"))
if not os.path.exists(CA) or os.path.getmtime(CA) < src:
    import apercu as AP, construit as K; K.objet = AP.objet; K.tourne = AP.tourne; import geo, gtc; gtc.mot = lambda *x, **k: geo.Piece(); K.monte(); pickle.dump([(n, ou, np.asarray(V, float), T) for n, ou, V, T, F in AP.SCENE], open(CA, "wb"))
SC = pickle.load(open(CA, "rb")); hauts = {x[0].split("__")[0] for x in SC if x[1] == "HAUT"}; SC = [x for x in SC if "LUM" not in x[0] and "VERRE" not in x[0] and (x[1] == "HAUT" or x[0] not in hauts)]
import ortho as O
from lobe import inv
from PIL import Image
opt = dict(x.split("=", 1) for x in a if "=" in x); a = [x for x in a if "=" not in x]; k, nom = a[:2]; u0, u1, v0, v1 = map(float, a[2:6]); plan = a[6]; W = int(opt.get("largeur", 1800)); gam = float(opt.get("gamma", 1.4)); cache = set(opt.get("sans", "").split(",")) - {""}
q = O.proj(O.C[k], O.Pinv(O.H_de(plan, np.array([u0, u1, u1, u0]), np.array([v0, v0, v1, v1]), 0.0))); x0, y0 = q.min(0); x1, y1 = q.max(0); e = W / (x1 - x0); H = int((y1 - y0) * e); print("cadre photo", np.round([x0, y0, x1, y1]), "echelle %.2f" % e, "image", W, H)
from scipy.ndimage import map_coordinates
X, Y = np.meshgrid(x0 + (np.arange(W) + .5) / e, y0 + (np.arange(H) + .5) / e); PH = O.photo(k); im = np.stack([map_coordinates(PH[..., i], [Y - .5, X - .5], order=1, mode="nearest") for i in range(3)], 2) / 255; im = im ** (1 / gam); c0 = inv(O.C[k][:3]); ZB = np.full((H, W), np.inf); ID = np.zeros((H, W), np.int32); NO = np.zeros((H, W, 3)); t0 = time.time()
for no, (n, ou, V, T) in enumerate(SC, 1):
    if not len(T) or any(n.startswith(z) for z in cache): continue
    V = np.asarray(V, float); p = (O.proj(O.C[k], O.Pinv(V)) - (x0, y0)) * e; d = np.linalg.norm(V - c0, axis=1); A, B, C = p[T[:, 0]], p[T[:, 1]], p[T[:, 2]]; mn, mx = np.minimum(np.minimum(A, B), C), np.maximum(np.maximum(A, B), C); vis = (mx[:, 0] > 0) & (mx[:, 1] > 0) & (mn[:, 0] < W) & (mn[:, 1] < H); N = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
    for i in np.nonzero(vis)[0]:
        a0, b0 = np.maximum(np.floor(mn[i]).astype(int), 0); a1, b1 = np.minimum(np.ceil(mx[i]).astype(int) + 1, (W, H))
        if a1 <= a0 or b1 <= b0: continue
        D = (B[i, 0] - A[i, 0]) * (C[i, 1] - A[i, 1]) - (B[i, 1] - A[i, 1]) * (C[i, 0] - A[i, 0])
        if abs(D) < 1e-9: continue
        XX, YY = np.meshgrid(np.arange(a0, a1) + .5, np.arange(b0, b1) + .5); w1 = ((XX - A[i, 0]) * (C[i, 1] - A[i, 1]) - (YY - A[i, 1]) * (C[i, 0] - A[i, 0])) / D; w2 = ((B[i, 0] - A[i, 0]) * (YY - A[i, 1]) - (B[i, 1] - A[i, 1]) * (XX - A[i, 0])) / D; g = (w1 >= -1e-6) & (w2 >= -1e-6) & (w1 + w2 <= 1 + 1e-6)
        if not g.any(): continue
        dz = d[T[i, 0]] * (1 - w1 - w2) + d[T[i, 1]] * w1 + d[T[i, 2]] * w2; s = np.s_[b0:b1, a0:a1]; r = g & (dz < ZB[s]); ZB[s][r] = dz[r]; ID[s][r] = no; NO[s][r] = N[i]
Zp = np.where(np.isfinite(ZB), ZB, 0); ar = np.zeros((H, W), bool); pl = np.zeros((H, W), bool)
for ax in (0, 1):
    i1 = np.take(ID, range(1, ID.shape[ax]), ax); i0 = np.take(ID, range(0, ID.shape[ax] - 1), ax); m = i1 != i0; n1 = np.take(NO, range(1, ID.shape[ax]), ax); n0 = np.take(NO, range(0, ID.shape[ax] - 1), ax); m2 = ((n1 * n0).sum(2) < .82) & (i1 > 0) & (i0 > 0); z1 = np.take(Zp, range(1, ID.shape[ax]), ax); z0 = np.take(Zp, range(0, ID.shape[ax] - 1), ax); m3 = np.abs(z1 - z0) > .12
    s = (slice(0, H - 1), slice(None)) if ax == 0 else (slice(None), slice(0, W - 1)); ar[s] |= m | m3; pl[s] |= m2
out = im.copy(); out[pl] = out[pl] * .45 + np.array([1, .75, 0]) * .55; out[ar] = [0, 1, .35]
Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(Z + "travail/rendus/sup_%s.png" % nom); Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).save(Z + "travail/rendus/sup_%s_nu.png" % nom); print("fait en %.0f s" % (time.time() - t0))
