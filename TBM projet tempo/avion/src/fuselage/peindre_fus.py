# -*- coding: utf-8 -*-
"""Textures finales MSFS 2024 du fuselage, a partir des cartes cuites par cuire_fus.py.
python peindre_fus.py <dossier de travail> <dossier texture> [lettres ABQDC]      (numpy, pillow, scipy)

Jeux : TBM960_FUSELAGE_AV, TBM960_FUSELAGE_AR, TBM960_EMPENNAGE, TBM960_OUVRANTS, TBM960_CABINE. Couleur en 4096 ; COMP et NORM en 2048 (peinture lisse : rien ne se perd, et la memoire est divisee par deux).
Les surfaces peintes recoivent la decoration d'apres leur position (decoration.py) : une bande passe d'une tole a une porte sans rupture. Les joints de tole et les rivets affleurants (lignes.json, tire du
fichier maitre) sont peints tres legers : sur les photos la peau est lisse comme un miroir, on ne les devine qu'en lumiere rasante. La variante texture.BLANC_NEUTRE est toute blanche, texture.NOIR_INTEGRAL toute en noir satine. NEUF=1 : sans patine."""
import sys, os, json, time, shutil
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from scipy import ndimage as ND
from scipy.spatial import cKDTree
import peindre_moteur as PM
from peindre_moteur import srgb, lineaire, lis, comble, ecris, normale, comp, PEINTURE
import patine as PA, patine_fus as PF, decoration as DC

JEUX = dict(A=("fuselage_av", "TBM960_FUSELAGE_AV"), B=("fuselage_ar", "TBM960_FUSELAGE_AR"), Q=("empennage", "TBM960_EMPENNAGE"), D=("ouvrants", "TBM960_OUVRANTS"), C=("cabine", "TBM960_CABINE"))
PEINTES = ("fuselage_ext", "ventre_ext", "vis_peinte")      # finitions qui prennent la decoration


def demi(a, normales=False):
    """moitie de la definition ; les normales moyennees sont remises a la norme 1."""
    h = a.shape[0] // 2; b = a.reshape(h, 2, h, 2, -1).mean((1, 3))
    if normales:
        b = b * 2 - 1; b = b / np.linalg.norm(b, axis=-1, keepdims=True) * .5 + .5
    return b


def demi_comp(a, peint):
    """moitie de la definition pour occlusion, rugosite, metal. Dans la peinture, le metal garde sa plus grande valeur : la moyenne laisserait un lisere clair au bord du gris metallise."""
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
        """(distance au joint, distance au centre du rivet) ; 9 au-dela d'un tiers de pouce."""
        f = lambda t: np.full(len(P), 9.0, np.float32) if t is None else np.minimum(t.query(P, distance_upper_bound=.34, workers=-1)[0], 9.0).astype(np.float32); return f(self.J), f(self.R)


def pas_reel(P, m, px):
    """taille dans l'espace, en pouces, de chaque pixel de m : le plus grand des deux pas de la feuille. Un depliage etire ou penche elargit les pixels : un filet garde alors un bord doux au lieu de marches."""
    I, J = np.nonzero(m); n = m.shape[0] - 1; Q = P[I, J]; g = np.zeros(len(I), np.float32)
    for di, dj in ((0, 1), (1, 0)):
        d = np.minimum(*(np.linalg.norm(P[np.clip(I + s * di, 0, n), np.clip(J + s * dj, 0, n)] - Q, axis=1) for s in (1, -1))); g = np.maximum(g, np.where(d < 4 * px, d, px))      # le plus petit des deux voisins : l'autre peut etre hors de l'ilot
    return np.clip(1.5 * g, .9 * px, 5 * px).astype(np.float32)


def bosse(nor, h, px):
    """ajoute a une carte de normales (DirectX, 0..1) le relief h, en pouces, trace dans la texture."""
    sy, sx = np.gradient(h, px); m = (np.abs(sx) + np.abs(sy)) > 1e-4; n = nor[m] * 2 - 1; q = n[:, :2] / np.maximum(n[:, 2:], .2) - np.stack([sx[m], sy[m]], 1); n = np.c_[q, np.ones(len(q))]; nor[m] = (n / np.linalg.norm(n, axis=1, keepdims=True) * .5 + .5).astype(np.float32)


def borde(ao, m):
    """peau aux gros pixels : au bord de deux toles qui se touchent, l'ombre cuite fait un pointille ; ces deux pixels reprennent l'ombre de l'interieur."""
    from scipy import ndimage as ND
    dedans = ND.binary_erosion(m, iterations=2); i = ND.distance_transform_edt(~dedans, return_distances=False, return_indices=True); b = m & ~dedans; I, J = np.nonzero(b); u, v = i[0][b], i[1][b]; k = np.hypot(I - u, J - v) < 5; ao = ao.copy(); ao[I[k], J[k]] = np.maximum(ao[I[k], J[k]], ao[u[k], v[k]])
    return ao


def principal(T, SORTIE, LETTRES="ABQDC"):
    PM.T, PM.SORTIE = T, SORTIE; BLANC = os.path.join(os.path.dirname(os.path.abspath(SORTIE)), os.path.basename(os.path.normpath(SORTIE)) + ".BLANC_NEUTRE"); NOIR = BLANC.replace(".BLANC_NEUTRE", ".NOIR_INTEGRAL"); ORDRE = open(os.path.join(T, "finitions_ordre.txt"), encoding="utf-8").read().split("\n")
    f = os.path.join(T, "lignes.json"); TR = Traits(json.load(open(f, encoding="utf-8")) if os.path.exists(f) else []); print("traits : %d points de joint, %d rivets" % TR.n)
    for L in LETTRES:
        nom, sortie = JEUX[L]; t0 = time.time(); print("jeu", L, flush=True)
        if not os.path.exists(os.path.join(T, nom + "_couleur.png")):
            print("   absent"); continue
        num = (np.round((np.asarray(Image.open(os.path.join(T, nom + "_finition.png")).convert("RGB"))[..., 0].astype(np.float32) - .5) / 2) - 1).astype(np.int16); fond = comble(nom); c0, orm0, ao, nor = lineaire(lis(nom + "_couleur")), lis(nom + "_orm"), lis(nom + "_ao", "L"), normale(nom).astype(np.float32)
        pe = np.isin(num, [ORDRE.index(q) for q in PEINTES]); lisse = np.isin(num, [ORDRE.index(q) for q in PEINTES[:2]]); X = None; bord = num == ORDRE.index("degivreur") if "degivreur" in ORDRE else np.zeros(num.shape, bool)
        if pe.any():
            F0 = PA.Feuille(T, nom, c0, orm0, ao, num, ORDRE); X = F0.P[pe].astype(np.float32); vis = (num == ORDRE.index("vis_peinte"))[pe]; px = F0.px; pr = pas_reel(F0.P, pe, px); print("   %.1f px/in, %.1f millions de pixels peints ; pas reel : mediane %.3f, 95 %% %.3f po" % (1 / px, len(X) / 1e6, np.median(pr), np.percentile(pr, 95))); dj, dr = TR.lit(X); dj[vis] = dr[vis] = 9
            nor[lisse | bord] = (.5, .5, 1); ao[lisse] = np.minimum(ao[lisse] / .92, 1)      # peau : les arrondis d'arete, plus fins qu'un pixel, feraient des crans le long des fentes
            if px >= .07: ao = borde(ao, lisse)
            fin = px < .07; w = np.full(len(X), .045, np.float32) if fin else np.maximum(.045, 2.4 * pr)      # peau arriere : ses pixels sont trop gros pour une rainure de 2 mm, elle est alors plus large et plus douce
            h = np.zeros(num.shape, np.float32); h[pe] = -.0060 * np.sqrt(.045 / w) * np.exp(-(dj / w) ** 2) - (.0030 * np.exp(-(dr / .070) ** 2) if fin else 0); bosse(nor, h, px); del h
            trace = .34 * np.clip(np.minimum(dj + pr / 2, .030) - np.maximum(dj - pr / 2, -.030), 0, None) / pr + (.085 * np.exp(-((dr - .082) / .030) ** 2) if fin else .045 * np.exp(-(dr / .13) ** 2))      # joint : trait sombre de .060 po, part exacte du pixel couverte ; rivet : cerne a peine marque, ou point doux si les pixels sont gros
            del F0

        def compose(variante):
            c, orm = c0.copy(), orm0.copy()
            if pe.any():
                if variante != "deco":
                    q = PEINTURE[variante]; C = np.tile(np.array(q[0], np.float32), (len(X), 1)); R, M = np.full(len(X), q[1], np.float32), np.full(len(X), q[2], np.float32)
                else: C, R, M = (np.concatenate(v) for v in zip(*[DC.couleur(X[i:i + 2000000], pr[i:i + 2000000], L != "B") for i in range(0, len(X), 2000000)]))
                b = PA.bruit3(X, (14, 14, 14), 3, 71); C = C * (1 + .004 * b)[:, None] * (1 - trace)[:, None]; usee = np.where(vis, np.clip((c0[pe].sum(1) / 2.39 - 1), -.6, .2), 0); C = C * (1 + .6 * usee)[:, None]
                c[pe] = C; orm[..., 1][pe] = np.clip(R + .0035 * b + .05 * vis + .10 * trace, .05, .9); orm[..., 2][pe] = M * (1 - trace)
            if variante == "satin" and L == "Q":                                           # avion noir : nez et bouts des gouvernes, blancs sur les autres livrees, peints comme la peau
                b_ = num == ORDRE.index("peinture_blanche"); q = PEINTURE[variante]; c[b_] = np.array(q[0], np.float32) * (c0[b_].mean(1) / max(float(c0[b_].mean()), 1e-3))[:, None]; orm[..., 1][b_] = q[1]
            if not os.environ.get("NEUF"):
                net = (c[pe].copy(), orm[..., 1][pe].copy()) if variante == "satin" and pe.any() else None
                getattr(PF, dict(A="peau", B="peau", Q="empennage", D="ouvrants", C="cabine")[L])(PA.Feuille(T, nom, c, orm, ao, num, ORDRE))
                if net: c[pe] = net[0] + .30 * (c[pe] - net[0]); orm[..., 1][pe] = net[1] + .45 * (orm[..., 1][pe] - net[1])      # sur le noir, la poussiere ressort bien plus que sur le blanc : l'avion de la photo est propre [M]
            return c, orm
        seule = os.environ.get("TEINTE")                                                    # TEINTE=blanc ou satin : cette variante seulement
        if not seule: c, orm = compose("deco"); ecris(srgb(c), sortie, "ALBD", SORTIE, fond); ecris(demi_comp(comp(ao, orm)[fond], pe[fond]), sortie, "COMP", SORTIE); ecris(demi(nor[fond], True), sortie, "NORM", SORTIE)
        if pe.any():
            for teinte, dossier in [(t, d) for t, d in (("blanc", BLANC), ("satin", NOIR)) if seule in (None, "", t)]: c, orm = compose(teinte); ecris(srgb(c), sortie, "ALBD", dossier, fond); ecris(demi_comp(comp(ao, orm)[fond], pe[fond]), sortie, "COMP", dossier)
        print("   %.0f s" % (time.time() - t0), flush=True)
    for d in (BLANC, NOIR): os.makedirs(d, exist_ok=True); open(os.path.join(d, "texture.cfg"), "w", encoding="utf-8", newline="\n").write("[fltsim]\nfallback.1=..\\%s\n" % os.path.basename(os.path.normpath(SORTIE)))
    for j in ("CONE", "HELICE"):                                                    # cone noir et pales : les memes images que la variante du cone noir
        for q in ("ALBD", "COMP"):
            f = os.path.join(BLANC.replace(".BLANC_NEUTRE", ".CONE_NOIR"), "TBM960_%s_%s.png" % (j, q))
            for g in (f, f + ".xml"): shutil.copy2(g, NOIR) if os.path.exists(g) else print("   manque", g)
    print("peinture terminee")


if __name__ == "__main__":
    principal(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "ABQDC")
