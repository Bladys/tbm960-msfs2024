# -*- coding: utf-8 -*-
"""rend S decoupee en panneaux, vue des memes places que les photos 16, 17, 20 et 21 (cameras de travail/releve_camera.py), a cote des photos ; et les zebres. $PY peau_images.py [scene|vues|zebre]"""
import sys, json, pickle, os; T = "H:/TBM 980/TBM 960/TBM projet tempo/"; W = T + "refonte/porte6/"; sys.path.insert(0, W + "src"); import numpy as np, peau as K
from PIL import Image, ImageDraw
PK = W + "src/travail/scene_peau.pkl"; CAM = json.load(open(W + "src/travail/cameras.json"))


def scene():
    L = []; a = lambda m, c: L.append((m.V * .0254, m.N, m.triangles(), c))
    for n in K.DECOUPES: a(K.panneau(*K.decoupe(n), maille_mm=(30, 50), pas_mm=16, bord_mm=1.5, garde_mm=.8, bord_trous_mm=0, retombee_trous_mm=0, tendre=False), (150, 146, 138) if "bas" in n else (222, 216, 203))
    for n in ("porte_pilote", "porte_cabine", "issue"): a(K.gorge(n), (18, 18, 18))
    for n in ("montant_arriere_g", "montant_arriere_d", "plafond_g", "plafond_d", "ceinture_g", "ceinture_d", "joint_plafond"): a(K.gorge(n, 1.5, 2.5), (40, 38, 36))
    for n in ("vitre_porte", "vitre_droite", "F1", "F2", "F3", "R1", "R2", "R3", "R4", "pare_brise_g", "pare_brise_d"): a(K.ebrasement(n, 12, tendre=False), (206, 200, 188))
    pickle.dump(L, open(PK, "wb")); print("scene", sum(len(l[2]) for l in L), "triangles")


def rend(k, L=1000, zebre=False):
    S, x = CAM[k]; H = int(L * S[1] / S[0]); e = np.array(x[:3]); yw, pi, f, ro = x[3:7]; F = np.array([np.sin(yw) * np.cos(pi), np.sin(pi), np.cos(yw) * np.cos(pi)]); r = K._unit(np.cross(F, [0, 1, 0])); u = np.cross(r, F); r, u = r * np.cos(ro) + u * np.sin(ro), u * np.cos(ro) - r * np.sin(ro); Z = np.full((H, L), np.inf); I = np.zeros((H, L, 3)); I[:] = (150, 185, 220)
    for V, N, t, c in pickle.load(open(PK, "rb")):
        d = V - e; w = d @ F; X = np.stack([L / 2 + f * L * (d @ r) / np.maximum(w, 1e-6), H / 2 - f * L * (d @ u) / np.maximum(w, 1e-6)], 1); p = X[t]; g = (w[t] > .02).all(1); lo, hi = np.floor(p.min(1)), np.ceil(p.max(1)); g &= (hi[:, 0] > 0) & (lo[:, 0] < L) & (hi[:, 1] > 0) & (lo[:, 1] < H); D = (p[:, 1, 0] - p[:, 0, 0]) * (p[:, 2, 1] - p[:, 0, 1]) - (p[:, 1, 1] - p[:, 0, 1]) * (p[:, 2, 0] - p[:, 0, 0]); g &= np.abs(D) > 1e-9
        for i in np.flatnonzero(g):
            x0, y0 = max(int(lo[i, 0]), 0), max(int(lo[i, 1]), 0); x1, y1 = min(int(hi[i, 0]) + 1, L), min(int(hi[i, 1]) + 1, H); px, py = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); a, b, q = p[i]; l1 = ((px - a[0]) * (q[1] - a[1]) - (py - a[1]) * (q[0] - a[0])) / D[i]; l2 = ((b[0] - a[0]) * (py - a[1]) - (b[1] - a[1]) * (px - a[0])) / D[i]; l0 = 1 - l1 - l2; m = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
            if not m.any(): continue
            iw = 1 / w[t[i]]; B = np.stack([l0[m] * iw[0], l1[m] * iw[1], l2[m] * iw[2]], 1); z = 1 / B.sum(1); yy, xx = np.nonzero(m); yy += y0; xx += x0; k_ = z < Z[yy, xx]
            if not k_.any(): continue
            B = B[k_] * z[k_][:, None]; yy, xx = yy[k_], xx[k_]; Z[yy, xx] = z[k_]; n = K._unit(B @ N[t[i]]); P = B @ V[t[i]]; s = K.zebre(P, n, e)[:, None] * 200 + 30 if zebre else np.array(c)[None] * (.52 + .30 * n[:, 1:2] + .30 * np.maximum(0, n @ K._unit(np.array([-.5, .5, .7])))[:, None]); I[yy, xx] = np.clip(s, 0, 255)
    return Image.fromarray(I.astype(np.uint8))


if __name__ == "__main__":
    q = sys.argv[1:] or ["scene", "vues", "zebre"]
    if "scene" in q: scene()
    if "vues" in q:
        o = []
        for k in ("16", "17", "20", "21"): im = rend(k, 800 if k != "21" else 480); ph = Image.open(T + "refonte/retours_copie5/%s.webp" % k).convert("RGB").resize(im.size); w = Image.new("RGB", (im.size[0] * 2 + 6, im.size[1])); w.paste(ph, (0, 0)); w.paste(im, (im.size[0] + 6, 0)); o.append(w)
        A = Image.new("RGB", (1606, sum(w.size[1] for w in o) + 18)); y = 0
        for w in o: A.paste(w, (0, y)); y += w.size[1] + 6
        A.save(W + "img/peau_vues.jpg", quality=88)
    if "zebre" in q:
        a, b = rend("17", 1000, True), rend("20", 1000, True); A = Image.new("RGB", (1000, a.size[1] + b.size[1] + 6)); A.paste(a, (0, 0)); A.paste(b, (0, a.size[1] + 6)); A.save(W + "img/peau_zebre.jpg", quality=88)
