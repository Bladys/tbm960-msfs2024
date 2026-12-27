# -*- coding: utf-8 -*-
"""Textures finales MSFS 2024 d'une famille, a partir des cartes cuites par cuire.py.
python peindre.py <dossier de travail> <dossier texture> [lettres]      (numpy, pillow, scipy)

Couleur a la definition de la planche ; COMP et NORM a la moitie quand la famille le demande (FA.MOITIE). Les finitions de FA.PEINTES recoivent la decoration de FA.DECORATION (module offrant
couleur(X, N, pas, lettre) -> couleur lineaire, rugosite, metal), d'apres la position dans l'espace : une bande passe d'une piece a l'autre sans rupture.
FA.VARIANTES : ((suffixe du dossier, peinture unie de peindre_moteur.PEINTURE), ...) ; une livree que la decoration decrit elle-meme est nommee dans DC.variantes et passee en cinquieme argument a couleur. La patine vient de patine_<famille>.py : une fonction ATLAS_<lettre>(F) par planche ; RELIEF_<lettre>(F) facultatif : hauteurs en pouces ajoutees a la carte de normales. NEUF=1 : sans patine."""
import sys, os, json, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chemin, famille as FA, importlib
import numpy as np
from PIL import Image
from scipy import ndimage as ND
from scipy.spatial import cKDTree
import peindre_moteur as PM
from peindre_moteur import srgb, lineaire, lis, comble, ecris, normale, comp, PEINTURE
import patine as PA

PREFIXE = getattr(FA, "PREFIXE", "TBM960_"); JEUX = {l: (n.lower(), PREFIXE + n) for l, n, _ in FA.ATLAS}; PEINTES = tuple(getattr(FA, "PEINTES", ())); LISSES = tuple(getattr(FA, "LISSES", PEINTES)); MOITIE = getattr(FA, "MOITIE", "".join(JEUX)); VARIANTES = tuple(getattr(FA, "VARIANTES", ()))
DC = importlib.import_module(FA.DECORATION) if getattr(FA, "DECORATION", None) else None
try: PF = importlib.import_module("patine_" + FA.NOM)
except ModuleNotFoundError: PF = None


def demi(a, normales=False):
    h = a.shape[0] // 2; b = a.reshape(h, 2, h, 2, -1).mean((1, 3))
    if normales: b = b * 2 - 1; b = b / np.linalg.norm(b, axis=-1, keepdims=True) * .5 + .5
    return b


def demi_comp(a, peint):
    """moitie de la definition ; dans la peinture, le metal garde sa plus grande valeur : la moyenne laisserait un lisere clair au bord du gris metallise."""
    b = demi(a); h = a.shape[0] // 2; m = a[..., 2].reshape(h, 2, h, 2); p = peint.reshape(h, 2, h, 2).all((1, 3)); b[..., 2] = np.where(p, m.max((1, 3)), b[..., 2]); return b


class Traits:
    """Joints de tole et rivets : distance de chaque pixel au trait le plus proche, dans l'espace."""

    def __init__(self, L):
        J, R = [], []
        for d in L:
            P = np.asarray(d["P"], float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
            if l[-1] < .1: continue
            if d["genre"] == "joint": t = np.linspace(0, l[-1], int(l[-1] / .04) + 2); J.append(np.stack([np.interp(t, l, P[:, i]) for i in range(3)], 1))
            else: n = max(1, int(round(l[-1] / d["pas"]))); t = np.linspace(0, l[-1], n + 1); R.append(np.stack([np.interp(t, l, P[:, i]) for i in range(3)], 1))
        self.J = cKDTree(np.vstack(J)) if J else None; self.R = cKDTree(np.vstack(R)) if R else None; self.n = (0 if self.J is None else self.J.n, 0 if self.R is None else self.R.n)

    def lit(self, P):
        f = lambda t: np.full(len(P), 9.0, np.float32) if t is None else np.minimum(t.query(P, distance_upper_bound=.34, workers=-1)[0], 9.0).astype(np.float32); return f(self.J), f(self.R)


def pas_reel(P, m, px):
    """taille dans l'espace, en pouces, de chaque pixel de m : un depliage etire ou penche elargit les pixels ; un filet garde alors un bord doux au lieu de marches."""
    I, J = np.nonzero(m); n = m.shape[0] - 1; Q = P[I, J]; g = np.zeros(len(I), np.float32)
    for di, dj in ((0, 1), (1, 0)):
        d = np.minimum(*(np.linalg.norm(P[np.clip(I + s * di, 0, n), np.clip(J + s * dj, 0, n)] - Q, axis=1) for s in (1, -1))); g = np.maximum(g, np.where(d < 4 * px, d, px))
    return np.clip(1.5 * g, .9 * px, 5 * px).astype(np.float32)


def bosse(nor, h, px):
    """ajoute a une carte de normales (DirectX, 0..1) le relief h, en pouces, trace dans la texture."""
    sy, sx = np.gradient(h, px); m = (np.abs(sx) + np.abs(sy)) > 1e-4; n = nor[m] * 2 - 1; q = n[:, :2] / np.maximum(n[:, 2:], .2) - np.stack([sx[m], sy[m]], 1); n = np.c_[q, np.ones(len(q))]; nor[m] = (n / np.linalg.norm(n, axis=1, keepdims=True) * .5 + .5).astype(np.float32)


def borde(ao, m):
    """peau aux gros pixels : au bord de deux toles qui se touchent, l'ombre cuite fait un pointille ; ces deux pixels reprennent l'ombre de l'interieur."""
    dedans = ND.binary_erosion(m, iterations=2); i = ND.distance_transform_edt(~dedans, return_distances=False, return_indices=True); b = m & ~dedans; I, J = np.nonzero(b); u, v = i[0][b], i[1][b]; k = np.hypot(I - u, J - v) < 5; ao = ao.copy(); ao[I[k], J[k]] = np.maximum(ao[I[k], J[k]], ao[u[k], v[k]]); return ao


def principal(T, SORTIE, LETTRES=None):
    PM.T, PM.SORTIE = T, SORTIE; LETTRES = LETTRES or "".join(JEUX); BASE = os.path.join(os.path.dirname(os.path.abspath(SORTIE)), os.path.basename(os.path.normpath(SORTIE))); ORDRE = open(os.path.join(T, "finitions_ordre.txt"), encoding="utf-8").read().split("\n"); ix = lambda L: [ORDRE.index(q) for q in L if q in ORDRE]
    f = os.path.join(T, "lignes.json"); TR = Traits(json.load(open(f, encoding="utf-8")) if os.path.exists(f) else []); print("traits : %d points de joint, %d rivets" % TR.n)
    for L in LETTRES:
        nom, sortie = JEUX[L]; t0 = time.time(); print("jeu", L, flush=True)
        if not os.path.exists(os.path.join(T, nom + "_couleur.png")): print("   absent"); continue
        num = (np.round((np.asarray(Image.open(os.path.join(T, nom + "_finition.png")).convert("RGB"))[..., 0].astype(np.float32) - .5) / 2) - 1).astype(np.int16); fond = comble(nom); c0, orm0, ao, nor = lineaire(lis(nom + "_couleur")), lis(nom + "_orm"), lis(nom + "_ao", "L"), normale(nom).astype(np.float32)
        pe = np.isin(num, ix(PEINTES)); lisse = np.isin(num, ix(LISSES)); X = None; F0 = PA.Feuille(T, nom, c0, orm0, ao, num, ORDRE); px = F0.px; print("   %.1f px/in" % (1 / px))
        if pe.any():
            X, N = F0.P[pe].astype(np.float32), F0.N[pe].astype(np.float32); vis = np.isin(num, ix(("vis_peinte",)))[pe]; pr = pas_reel(F0.P, pe, px); print("   %.1f millions de pixels peints ; pas reel : mediane %.3f, 95 %% %.3f po" % (len(X) / 1e6, np.median(pr), np.percentile(pr, 95))); dj, dr = TR.lit(X); dj[vis] = dr[vis] = 9
            if lisse.any() and getattr(FA, "PEAU_LISSE", False): nor[lisse] = (.5, .5, 1); ao[lisse] = np.minimum(ao[lisse] / .92, 1); ao = borde(ao, lisse) if px >= .05 else ao      # grandes toles : les arrondis d'arete, plus fins qu'un pixel, feraient des crans le long des fentes
            fin = px < .07; w = np.full(len(X), .045, np.float32) if fin else np.maximum(.045, 2.4 * pr); h = np.zeros(num.shape, np.float32); h[pe] = -.0060 * np.sqrt(.045 / w) * np.exp(-(dj / w) ** 2) - (.0030 * np.exp(-(dr / .070) ** 2) if fin else 0); bosse(nor, h, px); del h
            trace = .34 * np.clip(np.minimum(dj + pr / 2, .030) - np.maximum(dj - pr / 2, -.030), 0, None) / pr + (.085 * np.exp(-((dr - .082) / .030) ** 2) if fin else .045 * np.exp(-(dr / .13) ** 2))

        if PF and hasattr(PF, "RELIEF_" + L): bosse(nor, getattr(PF, "RELIEF_" + L)(F0), px)      # relief fin calcule par la famille, en pouces (fils d'une corde, grain...)

        def compose(variante):
            c, orm = c0.copy(), orm0.copy()
            if pe.any() and (DC or variante):
                if variante and variante not in getattr(DC, "variantes", ()): q = PEINTURE[variante]; C = np.tile(np.array(q[0], np.float32), (len(X), 1)); R, M = np.full(len(X), q[1], np.float32), np.full(len(X), q[2], np.float32)
                else: C, R, M = (np.concatenate(v) for v in zip(*[DC.couleur(X[i:i + 2000000], N[i:i + 2000000], pr[i:i + 2000000], L, *((variante,) if variante else ())) for i in range(0, len(X), 2000000)]))
                b = PA.bruit3(X, (14, 14, 14), 3, 71); C = C * (1 + .004 * b)[:, None]; usee = np.where(vis, np.clip((c0[pe].sum(1) / 2.39 - 1), -.6, .2), 0); C = C * (1 + .6 * usee)[:, None]; c[pe] = C; orm[..., 1][pe] = np.clip(R + .0035 * b + .05 * vis, .05, .9); orm[..., 2][pe] = M
            if pe.any(): c[pe] *= (1 - trace)[:, None]; orm[..., 1][pe] = np.clip(orm[..., 1][pe] + .10 * trace, .05, .95); orm[..., 2][pe] *= 1 - trace
            if DC and hasattr(DC, "autres"): DC.autres(F0, c, orm, num, ORDRE, variante, PEINTURE)      # finitions qui changent avec la livree sans etre de la peinture decoree
            if not os.environ.get("NEUF") and PF and hasattr(PF, "ATLAS_" + L):
                net = (c[pe].copy(), orm[..., 1][pe].copy()) if variante == "satin" and pe.any() else None
                getattr(PF, "ATLAS_" + L)(PA.Feuille.partage(F0, c, orm))
                if net: c[pe] = net[0] + .30 * (c[pe] - net[0]); orm[..., 1][pe] = net[1] + .45 * (orm[..., 1][pe] - net[1])      # sur le noir, la poussiere ressort bien plus que sur le blanc
            return c, orm
        red = L in MOITIE; seule = os.environ.get("TEINTE")
        for suf, teinte in (("", None),) + (VARIANTES if pe.any() else ()):
            if seule not in (None, "") and teinte != seule: continue
            c, orm = compose(teinte); d = BASE + suf; ecris(srgb(c), sortie, "ALBD", d, fond); q = comp(ao, orm)[fond]; ecris(demi_comp(q, pe[fond]) if red else q, sortie, "COMP", d)
        if not seule: ecris(demi(nor[fond], True) if red else nor[fond], sortie, "NORM", SORTIE)
        print("   %.0f s" % (time.time() - t0), flush=True)
    for suf, _ in VARIANTES:
        os.makedirs(BASE + suf, exist_ok=True); f = os.path.join(BASE + suf, "texture.cfg")
        if not os.path.exists(f): open(f, "w", encoding="utf-8", newline="\n").write("[fltsim]\nfallback.1=..\\%s\n" % os.path.basename(BASE))
    print("peinture terminee")


if __name__ == "__main__": principal(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
