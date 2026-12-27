# -*- coding: utf-8 -*-
"""Preuve de matiere (copie de sieges_cabine/src/controle_corrige.py, pour le siege passager) : meme cadrage, meme decor et meme mesure que sur la photo cible du joueur. Contraste local du grain sur le flanc et le dessus, en noir et en beige.
python preuve.py <releve.npz> <dossier des textures> <image de preuve>"""
import sys, json, os
sys.dont_write_bytecode = True; MOI_ = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src"; sys.path.insert(0, MOI_)
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
import lumiere
from lumiere import rend, regarde, T
Image.MAX_IMAGE_PIXELS = None; NPZ, TEX, SORTIE = sys.argv[1:4]; Z = np.load(NPZ); I = json.loads(str(Z["index"])); ppi = json.loads(str(Z["ppi"]))["ppi_S"]


def env2(d, flou=.35):
    az = np.degrees(np.arctan2(d[..., 0], d[..., 2])); el = np.degrees(np.arcsin(np.clip(d[..., 1], -1, 1))); so = 4 + 42 * flou; f = lambda v, h: 1 / (1 + np.exp((np.abs(v) - h) / (so / 3))); w = f((az + 200) % 62 - 31, 17) * f(el - 20, 15); return (np.array((.10, .10, .11)) + .10 * np.clip(d[..., 1:2], 0, 1) + w[..., None] * np.array((1.5, 1.8, 2.3)))


lumiere.env = env2
def reduit(A, n):
    q = A.astype(float) / 255 * 2 - 1
    for _ in range(n): q = (q[::2, ::2] + q[1::2, ::2] + q[::2, 1::2] + q[1::2, 1::2]) / 4
    return np.clip((q + 1) * 127.5, 0, 255)


def contraste(im, b): G = (np.asarray(im).astype(float) / 255) @ [.2126, .7152, .0722]; H = G - nd.gaussian_filter(G, 6); x0, y0, x1, y1 = b; return 100 * H[y0:y1, x0:x1].std() / G[y0:y1, x0:x1].mean()


for q in ("ALBD", "COMP", "NORM"): lumiere._C["S_" + q] = np.asarray(Image.open(os.path.join(TEX, "TBM960_SIEGES_%s.png" % q)).convert("RGB"))
S = []
for k, o in enumerate(I):
    if o["atlas"] != "S" or not o["nom"].startswith("CABINE_"): continue
    V, t, l, N, U = (Z["o%d%s" % (k, c)] for c in "VTLNU"); m = V[t].mean(1); g = m[:, 0] > 0 if "ARRIERE" not in o["nom"] else np.zeros(len(t), bool)
    if not g.any(): continue
    S.append(dict(module="S", noeud=o["nom"], mat="S_" + o["detail"], V=(V[t[g]] * .0254).astype(float), UV=np.stack([U[l[g]][..., 0], 1 - U[l[g]][..., 1]], -1).astype(float), N=N[l[g]].astype(float), alb="S_ALBD", comp="S_COMP", norm="S_NORM", dx={}, fac=np.ones(3), ru=1., me=1., deux=False, detail=o["detail"]))
IN = .0254; cz = -183.4; K = regarde((3.5 * IN - .85, -3.4 * IN + .29, (cz - 1.0) * IN), (3.5 * IN, -3.4 * IN - .02, cz * IN), .235); D = T + "refonte/commun/details/"; P = {n: [reduit(np.asarray(Image.open(D + "TBM960_DETAIL_%s_%s.png" % (n, q)).convert("RGB")), 3) for q in ("NORM", "COMP")] for n in ("CUIR", "CUIR_PERFORE")}
print("moyenne des tuiles (COMP, 0 a 255) :", {n: np.round(np.asarray(Image.open(D + "TBM960_DETAIL_%s_COMP.png" % n).convert("RGB")).reshape(-1, 3).mean(0), 1).tolist() for n in P}); cote_px = ppi * 128 / 25.4 / 4096      # part de la planche couverte par un carreau de 128 mm
det = lambda s: dict(norm=P[s["detail"]][0], comp=P[s["detail"]][1], uvscale=1 / cote_px, scale=1.0) if s["detail"] else None
noir = lambda s, c: np.where(((c @ np.array((.2126, .7152, .0722)) > .25) & (c.max(1) - c.min(1) < .45))[:, None], c / .54 * np.array((.013, .0155, .020)), c)
R = {}; ZO = dict(flanc=(470, 430, 860, 500), dessus=(430, 250, 760, 300)); W = []; cib = Image.open(T + "pause_2412/retour_2512/cible_10_qualite_des_sieges.png").convert("RGB"); gam = lambda v: min(255, int(255 * (v / 255) ** .6))
for f, t in (("noir", noir), ("beige", None)):
    im, Q, X = rend(S, K, 1247, 871, None, x2=2, teinte=t, force=.12, detail=det); R[f] = {k: round(float(contraste(im, z)), 1) for k, z in ZO.items()}; im.save(SORTIE[:-4] + "_%s.png" % f); W.append((im, f))
print("contraste local, siege passager :", R); print("cible, memes mesures : flanc", round(float(contraste(cib, (450, 430, 850, 490))), 1), "clair", round(float(contraste(cib, (540, 385, 720, 440))), 1), "dessus", round(float(contraste(cib, (330, 280, 600, 330))), 1))
O = Image.new("RGB", (1247 * 2 + 10, 871 * 2 + 10), "white"); L = [("photo cible du joueur (930)", cib.point(gam)), ("notre siege passager, teinte en noir, meme decor : flanc %.1f %%" % R["noir"]["flanc"], W[0][0].point(gam)), ("notre siege passager, LIGHT SAND : flanc %.1f %%" % R["beige"]["flanc"], W[1][0])]; d = ImageDraw.Draw(O)
for i, (n, im) in enumerate(L): x, y = (i % 2) * 1257, (i // 2) * 881; O.paste(im.resize((1247, 871)), (x, y)); d.rectangle((x, y, x + 7 * len(n) + 8, y + 18), fill="black"); d.text((x + 4, y + 3), n, fill="yellow")
O.save(SORTIE); print(SORTIE)
