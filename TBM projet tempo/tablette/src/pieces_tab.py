# -*- coding: utf-8 -*-
"""Pieces allegees de la tablette et du support, dans le repere du fichier de l'utilisateur : pieces(q) -> liste de (nom, groupe, sommets, faces, matieres, normales par coin). Texture unique : palette de couleurs et inscriptions."""
import os, re, sys
import numpy as np
from PIL import Image, ImageDraw
import leger as L, pose as P
O, B = P.O, P.B
MATS = sorted(k for k in B["matieres"] if k in {m for o in O.values() for m in o["matieres"]}); EXTRA = {"LOGEMENT": ((.012, .012, .013), 0, .62), "GLISSIERE": ((.30, .31, .32), .85, .34)}      # deux teintes ajoutees pour le logement de la planche
PAL = {m: (tuple(B["matieres"][m]["couleur"][:3]), B["matieres"][m]["metal"], B["matieres"][m]["rugosite"]) for m in MATS}; PAL["Display | Black glass (off)"] = ((.0006, .0006, .0007), 0, .206); PAL.update(EXTRA); CASE = {m: i for i, m in enumerate(PAL)}
TX, TY, CP = 512, 256, 32
#            place dans la texture (x, y, largeur, hauteur en pixels), matiere du fond
TEXTE = {"M_Beam | mark": ((0, 64, 512, 100), "Mount | Jet black"), "M_Front | brand": ((0, 166, 256, 50), None), "Rear logo • Ray": ((258, 166, 126, 50), "Back • brushed aluminum"), "Rear logo • studio": ((0, 218, 200, 38), "Back • brushed aluminum"), "TBM engraving": ((204, 218, 256, 28), "Back • brushed aluminum")}


def plan_texte(k):
    """rectangle de l'inscription, dans le repere de la piece : axes, bornes, cote visible"""
    V = np.array(O[k]["normal"]["v"]); a, b = V.min(0), V.max(0); n = int(np.argmin(b - a)); return V, a, b, n


def textures(dossier=None):
    sr = lambda c: np.where(np.asarray(c) <= .0031308, np.asarray(c) * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055); A = np.zeros((TY, TX, 3)); K = np.zeros((TY, TX, 3)); K[..., 0] = 1
    def pose(z, m, M=None):
        x, y, l, h = z; c, me, ru = PAL[m]; w = np.ones((h, l)) if M is None else M; A[y:y + h, x:x + l] = A[y:y + h, x:x + l] * (1 - w[..., None]) + np.array(c) * w[..., None]; K[y:y + h, x:x + l, 1] = K[y:y + h, x:x + l, 1] * (1 - w) + ru * w; K[y:y + h, x:x + l, 2] = K[y:y + h, x:x + l, 2] * (1 - w) + me * w
    for m, i in CASE.items(): pose((i % 16 * CP, i // 16 * CP, CP, CP), m)
    for k, (z, fond) in TEXTE.items():
        V, a, b, n = plan_texte(k); e = [i for i in range(3) if i != n]; pose(z, fond or FOND_AVANT); l, h = z[2], z[3]; mg = 3; s = 6; im = Image.new("L", (l * s, h * s), 0); d = ImageDraw.Draw(im); U = np.c_[(V[:, e[0]] - a[e[0]]) / (b[e[0]] - a[e[0]]) * (l - 2 * mg) + mg, (b[e[1]] - V[:, e[1]]) / (b[e[1]] - a[e[1]]) * (h - 2 * mg) + mg] * s
        for f in O[k]["normal"]["f"]:
            q = U[list(f)]
            if len(f) > 4 or abs(sum(q[i][0] * q[i - 1][1] - q[i - 1][0] * q[i][1] for i in range(len(q)))) > 1:
                for t in L.triangule(np.c_[q, np.zeros(len(q))], range(len(q))): d.polygon([tuple(q[i]) for i in t], fill=255)
        pose(z, O[k]["matieres"][0], np.asarray(im.resize((l, h), Image.BOX), float) / 255)
    A = Image.fromarray((sr(A) * 255).round().clip(0, 255).astype(np.uint8)); K = Image.fromarray((K * 255).round().clip(0, 255).astype(np.uint8))
    if dossier: os.makedirs(dossier, exist_ok=True); A.save(os.path.join(dossier, "TBM960_TABLETTE_ALBD.png"), optimize=True); K.save(os.path.join(dossier, "TBM960_TABLETTE_COMP.png"), optimize=True)
    return A, K


FOND_AVANT = next((O[k]["matieres"][0] for k in O if k.startswith("M_Front") and "plate" in k), "Mount | Jet black")
DIRU, DIRV = np.array([.61, .37, -.70]), np.array([-.29, .83, .47])


def uv_palette(X, m):
    """UV dans la case de la matiere ; un petit etalement (quelques pixels) garde des tangentes calculables"""
    i = CASE[m]; c = np.array([(i % 16 + .5) * CP, (i // 16 + .5) * CP]); return (c + np.c_[np.tanh(X @ DIRU * 6), np.tanh(X @ DIRV * 6)] * 7) / [TX, TY]


def quad_texte(k, leve=.00006):
    """deux triangles portant l'inscription, tournes vers l'exterieur"""
    V, a, b, n = plan_texte(k); e = [i for i in range(3) if i != n]; M = np.array(O[k]["monde"]); (x, y, l, h), _ = TEXTE[k]; mg = 3; f = O[k]["normal"]; z = b[n] + leve / np.linalg.norm(M[:3, n]); px = (b[e[0]] - a[e[0]]) / (l - 2 * mg), (b[e[1]] - a[e[1]]) / (h - 2 * mg)
    c = []
    for u, v in ((0, h), (l, h), (l, 0), (0, 0)): p = np.zeros(3); p[n] = z; p[e[0]] = a[e[0]] + (u - mg) * px[0]; p[e[1]] = b[e[1]] - (v - mg) * px[1]; c.append(M[:3, :3] @ p + M[:3, 3])
    q = [((x + u) / TX, (y + v) / TY) for u, v in ((.5, h - .5), (l - .5, h - .5), (l - .5, .5), (.5, .5))]; N = np.cross(c[1] - c[0], c[2] - c[0]); return np.array(c), np.array(q), N / np.linalg.norm(N)


def tolerance(k, g, q):
    """tolerance en metres, ou None si la piece n'existe plus a ce niveau"""
    V = P.sommets(k); t = np.sort(V.max(0) - V.min(0)) * 1000
    if q == 0:
        if g == "T": return 1.0e-4 if "Frame" in k else 2e-4 if "Power" in k or "Volume" in k else 3e-4
        if g in "CG": return 5e-4 if t[2] < 9 or "ball" in k else 3.3e-4
        if g == "V": return 4.5e-4 if t[2] < 12 or "ball" in k else 3.6e-4 if "Shell" in k or "skirt" in k else 3e-4
        return 4e-4 if "shell" in k else 2.6e-4
    if q == 1: return None if t[2] < 12 or t[1] < 4 else 1.4e-3
    return None


def pieces(q, tol=tolerance):
    """garde le resultat sur disque : il ne depend que des tolerances"""
    import hashlib, inspect, pickle
    f = os.path.join(P.ICI, "..", "travail", "allege_L%d_%s.pkl" % (q, hashlib.md5((inspect.getsource(tol) + open(L.__file__, encoding="utf-8").read()).encode()).hexdigest()[:8]))
    if os.path.exists(f): return pickle.load(open(f, "rb"))
    R = calcule(q, tol); pickle.dump(R, open(f, "wb")); return R


def calcule(q, tol):
    R = []
    for k, o in O.items():
        if k in L.TEXTES or k == "Display | Black glass (off)": continue
        e = tol(k, P.GR[k], q)
        if e is None: continue
        Q, F, M, _ = L.piece(k, o, e); Q, F, M = L.soude(Q, F, M, 1e-6); T = np.array(o["monde"]); X = Q @ T[:3, :3].T + T[:3, 3]
        if np.linalg.det(T[:3, :3]) < 0: F = [f[::-1] for f in F]
        N, _, _ = L.normales(X, F); R.append((k, P.GR[k], X, F, [o["matieres"][m] for m in M], N))
    return R


if __name__ == "__main__":
    from collections import Counter
    A, K = textures(os.path.join(P.ICI, "..", "sortie", "texture")); print("fond du repere avant :", FOND_AVANT, "| palette", len(PAL), "teintes"); c = Counter(); R = pieces(0)
    for k, g, X, F, M, N in R: c[g] += sum(len(f) - 2 for f in F)
    print("LOD0 avant retrait des faces cachees :", sum(c.values()), dict(c)); big = sorted(((sum(len(f) - 2 for f in F), k) for k, g, X, F, M, N in R), reverse=True)[:30]; print(big)
    for k in TEXTE: c_, u, n = quad_texte(k); print(k, "normale", n.round(2), "largeur %.1f hauteur %.1f mm" % (np.linalg.norm(c_[1] - c_[0]) * 1000, np.linalg.norm(c_[2] - c_[1]) * 1000), "centre", (c_.mean(0) * 1000).round(1))
