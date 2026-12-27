# -*- coding: utf-8 -*-
"""place.py : etape 1/3 de la coque. Cherche dans l'atlas CKP_COQUE un trou pour la cloison derriere les palonniers a la densite de la moquette, et ecrit les triangles du poste pour le calcul d'ombre.
Lit cockpit_d, n'ecrit que dans src/poste/coque/travail."""
import json, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.signal import fftconvolve
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; Q = T + "refonte/porte6/src/poste/"; W = Q + "coque/travail/"; N = 4096; M = 7
d = np.load(Q + "coque/avant.npz"); I = json.loads(str(d["info"])); im = Image.new("L", (N, N)); dr = ImageDraw.Draw(im)
for k, o in enumerate(I):
    if o["type"] != "MESH" or "%d_uv" % k not in d.files or o["nom"] == "COQ_CLOISON": continue
    uv, ls, lt, mi = (d["%d_%s" % (k, s)] for s in ("uv", "ls", "lt", "mi")); q = uv * [N, -N] + [0, N]
    for a, b, m in zip(ls, lt, mi):
        if o["mats"][m].startswith("CKP_COQUE"): dr.polygon([tuple(p) for p in q[a:a + b]], fill=1, outline=1)
occ = np.asarray(im); alb = np.asarray(Image.open(T + "cockpit_d/zones/coque/sortie/texture/CKP_COQUE_ALBD.png").convert("RGB")); print("occupe %.1f %%" % (100 * occ.mean()))
dens, q = .73, 2; o2 = occ.reshape(N // q, q, N // q, q).max((1, 3)).astype(np.float32)
# aucun trou n'est assez grand pour la cloison entiere : ses 9 carreaux (3 x 3, deja la dans la maille) sont ranges chacun a sa place ; les motifs peints suivent la position en metres, donc pas de couture
k = next(k for k, o in enumerate(I) if o["nom"] == "COQ_CLOISON"); co, vi, ls, lt = (d["%d_%s" % (k, s)] for s in ("co", "vi", "ls", "lt")); F = []
for f, (a, b) in enumerate(zip(ls, lt)): p = co[vi[a:a + b]]; F.append((f, p[:, [0, 2]].min(0), p[:, [0, 2]].max(0)))
for e in (1, .92, .85, .75, .6):
    o3, R = o2.copy(), []
    for f, lo, hi in sorted(F, key=lambda t: -np.prod(t[2] - t[1])):
        for rot in (0, 1):
            w, h = (int(np.ceil(x * 1000 * dens * e)) + 2 * M for x in ((hi - lo) if not rot else (hi - lo)[::-1])); c = fftconvolve(o3, np.ones((h // q + 1, w // q + 1), np.float32), "valid"); y, x = np.where(c < .5)
            if len(y): R.append(dict(face=f, rot=rot, x=int(x[0] * q), y=int(y[0] * q), w=w, h=h, lo=lo.tolist(), hi=hi.tolist())); o3[y[0]:y[0] + h // q + 1, x[0]:x[0] + w // q + 1] = 1; break
        else: break
    print("echelle", e, "carreaux places", len(R), "/", len(F))
    if len(R) == len(F): break
else: raise SystemExit("pas de place")
json.dump(dict(dens=dens * e, marge=M, carreaux=R), open(W + "place.json", "w"), indent=0)
sys.argv = sys.argv[:1]; sys.path.insert(0, T + "refonte/exterieur/travail"); import rendu; rendu.PROJET = T + "cockpit_d/integration/final/projet/"
S = rendu.Scene(["COCKPIT", "CABINE"], {}, livree=None, niveau=0, dossier=rendu.PROJET + "model"); keep = np.zeros(len(S.P), bool)
for p in S.pieces: keep[p["deb"]:p["deb"] + p["n"]] = not p["mat"].startswith(("CKP_GRAV", "TBM960_VERRE"))
c = S.P.mean(1); keep &= (c[:, 2] > -4.6) & (np.abs(c[:, 0]) < .8) & (c[:, 1] < .5); np.savez(W + "scene.npz", P=S.P[keep].astype(np.float32)); print("triangles pour l'ombre", keep.sum())
