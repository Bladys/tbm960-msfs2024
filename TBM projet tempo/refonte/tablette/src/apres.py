# -*- coding: utf-8 -*-
"""Images APRES : tablette sur la glace ou rangee, fuselage perce, page de l'ecran collee sur la vitre.
python apres.py <scene> [camera,...]   scenes : pose, rangee, ou un nombre (TAB_POS)"""
import json, os, sys
import numpy as np
from PIL import Image
import geo as G, rend as R, vue as V
FUS = os.path.join(G.TRAV, "copie", "avion", "projet", "model"); SOR = os.path.join(G.ICI, "..", "sortie", "model"); CAP = os.path.join(G.ICI, "..", "ecran", "captures"); g = json.load(open(os.path.join(SOR, "..", "config", "logement.json")))
R.CAM["TABLETTE"] = (tuple(g["camera"]), (g["tangage"], g["cap"]), .30); c = np.array([-10.93, 19.50, -113.95]) * .0254
LIBRE = {"PLAQUETTE": (c + [.02, .06, -.42], c, .33), "PLAQUETTE_HAUT": (c + [0, .16, -.30], c + [0, 0, .08], .55), "LOGEMENT_PRES": (np.array([-.20, .53, -3.05]), np.array([-.275, .474, -2.87]), .40), "LOGEMENT_DU_PILOTE": (G.OEIL, np.array([-.268, .475, -2.88]), .16), "COTE": (np.array([.10, .62, -3.75]), np.array([.50, .38, -3.33]), .42), "DEHORS": (np.array([1.35, .62, -3.05]), np.array([.55, .38, -3.32]), .36), "ENSEMBLE": (np.array([-.15, .72, -3.95]), np.array([.10, .42, -3.05]), .62)}


def etat(p):
    """temps des animations et pieces cachees pour TAB_POS = p, comme dans le comportement"""
    t = p / 30.; sans = () if p >= 50 else ("TAB_SUPPORT", "TAB_GRIFFES", "TBM960_ECRAN_T"); return {"TAB_CORPS": t, "TAB_GRIFFES": t, "TAB_PORTE": 0.}, sans + (() if p >= 50 or p < 47 else ("TAB_CORPS",))


def scene(p, fus=FUS):
    D = R.avion(dossier_fus=fus); t, s = etat(p); R.ajoute_tablette(D, SOR, t, 0, sans=s); return D


def colle(D, P, X, page):
    """page de l'ecran sur la vitre, lue par les coordonnees de texture du modele"""
    k = [i for i, (deb, n, *r) in enumerate(D.T) if "TBM960_ECRAN_T" in [str(v) for v in r] or any(isinstance(v, dict) and v.get("name") == "TBM960_ECRAN_T" for v in r)]
    if not k or not os.path.exists(page): return P
    deb, n = D.T[k[0]][:2]; t = X[..., 0].astype(int); q = (t >= deb) & (t < deb + n)
    if not q.any(): return P
    UV = np.vstack(D.UV)[t[q]].reshape(-1, 3, 2); w = np.c_[1 - X[..., 1][q] - X[..., 2][q], X[..., 1][q], X[..., 2][q]]; uv = np.einsum("pk,pkc->pc", w, UV)
    im = Image.open(page).convert("RGB"); f = max(1, int(round(im.size[0] / max(1, np.ptp(np.nonzero(q)[1]) + 1)))); im = im.resize((im.size[0] // f, im.size[1] // f), Image.BOX); A = np.asarray(im).astype(float); h, l = A.shape[:2]; x, y = np.clip(uv[:, 0] * l - .5, 0, l - 1.001), np.clip(uv[:, 1] * h - .5, 0, h - 1.001); i, j = y.astype(int), x.astype(int); a, b = (y - i)[:, None], (x - j)[:, None]
    P = P.copy(); P[q] = np.clip(A[i, j] * (1 - a) * (1 - b) + A[i, j + 1] * (1 - a) * b + A[i + 1, j] * a * (1 - b) + A[i + 1, j + 1] * a * b, 0, 255).astype(np.uint8); return P


def tire(D, cam, fichier, page=None, L=1600, H=900):
    if cam in LIBRE: o, v, t = LIBRE[cam]; P, X = V.rend(D, o / .0254, v / .0254, t, L, H, "ap%d" % os.getpid())
    else: P, X = R.image(D, cam, None, L, H)
    if page: P = colle(D, P, X, page)
    Image.fromarray(P).save(os.path.join(R.IMG, fichier), quality=90); print(fichier, flush=True)


if __name__ == "__main__":
    s = sys.argv[1]; p = {"pose": 100., "rangee": 0.}.get(s); p = float(s) if p is None else p; nom = {100.: "apres", 0.: "rangee"}.get(p, "mouvement_%02d" % p); D = scene(p); page = os.environ.get("PAGE") or (sorted(os.path.join(CAP, f) for f in os.listdir(CAP) if f.endswith(".png")) or [None])[0] if os.path.isdir(CAP) else None
    for k in sys.argv[2].split(","): tire(D, k, "%s_%s.jpg" % (nom, k.lower()), page)
