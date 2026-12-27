# -*- coding: utf-8 -*-
"""Vues texturees calculees sans la carte graphique : la meme vue avec tous les triangles, puis sans ceux que l'on retire.
python photo.py <niveau> <vue> [vue ...]      ecrit images/<vue>_avant.png, _apres.png, et la part des pixels qui changent."""
import os, subprocess, sys
import numpy as np
from PIL import Image
import scene as S, cameras as C
from gltf_np import Modele

Image.MAX_IMAGE_PIXELS = None; TEX = os.path.join(S.ICI, "..", "..", "avion", "projet", "texture"); LARGE, HAUT = 1280, 860


class Decor(S.Scene):
    """Scene qui garde aussi les UV, les normales et les textures."""

    def __init__(self): super().__init__(); self.UV, self.NO, self.M, self.mats = [], [], [], []

    def ajoute(self, module, niv=0, temps=None, sans=(), seulement=None, base=None, dossier=S.MODELES, cible=None):
        d = len(self.T); m = super().ajoute(module, niv, temps, sans, seulement, base, dossier, cible); W = m.mondes(temps); B = S.AXE @ base if base is not None else S.AXE if module == "TBM960_HELICE" else np.eye(4)
        for deb, k, mod, n, (i, pr), nom, mat in self.T[d:]:
            p = m.j["meshes"][m.N[i]["mesh"]]["primitives"][pr]; a = p["attributes"]; I = m.lit(p["indices"]).astype(np.int64); N = m.lit(a["NORMAL"]).astype(float)
            if "skin" in m.N[i]:
                s = m.j["skins"][m.N[i]["skin"]]; BI = m.lit(s["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); J = np.stack([W[q] @ b for q, b in zip(s["joints"], BI)])[:, :3, :3]; N = np.einsum("vj,vjab,vb->va", m.lit(a["WEIGHTS_0"]).astype(float), J[m.lit(a["JOINTS_0"])], N)
            else: N = N @ W[i][:3, :3].T
            N = N @ B[:3, :3].T; self.NO.append(N[I].reshape(-1, 9).astype(np.float32)); self.UV.append((m.lit(a["TEXCOORD_0"])[I] if "TEXCOORD_0" in a else np.zeros((len(I), 2))).reshape(-1, 6).astype(np.float32)); M = m.j["materials"][p["material"]]; q = M.get("pbrMetallicRoughness", {}); im = lambda t: os.path.basename(m.j["images"][m.j["textures"][t["index"]].get("source", 0)]["uri"]) if t else None
            self.mats.append((im(q.get("baseColorTexture")), im(q.get("metallicRoughnessTexture")), q.get("baseColorFactor", [1, 1, 1, 1]))); self.M.append(np.full(k, len(self.mats) - 1, np.int32))
        return m


_T = {}


def texture(nom, srgb):
    if nom not in _T:
        x = Image.open(os.path.join(TEX, nom)); x = x.convert("RGBA") if "A" in x.getbands() else x.convert("RGB")
        if x.size[0] > 2048: x = x.resize((2048, 2048), Image.BOX, reducing_gap=1.0)
        _T[nom] = np.asarray(x)
    return _T[nom]


def rendu(D, X, K):
    """X : par pixel, triangle, u, v, distance."""
    UV, NO, M = np.vstack(D.UV), np.vstack(D.NO), np.concatenate(D.M); H, W = X.shape[:2]; t = X[..., 0].astype(int).ravel(); u, v, dist = X[..., 1].ravel(), X[..., 2].ravel(), X[..., 3].ravel(); ok = t >= 0
    o, a, r, g = K[:3], K[3:6], K[6:9], K[9]; h = np.cross(r, a); yy, xx = np.mgrid[0:H, 0:W]; sx, sy = ((xx + .5) / W * 2 - 1) * g * W / H, (1 - (yy + .5) / H * 2) * g; V = a + r * sx[..., None] + h * sy[..., None]; V = (V / np.linalg.norm(V, axis=2)[..., None]).reshape(-1, 3)
    ciel = lambda d: np.where(d[:, 1:2] > 0, np.array([.62, .72, .85]) * (1 - .45 * np.clip(d[:, 1:2], 0, 1)), np.array([.24, .23, .22]) * (1 + .3 * np.clip(d[:, 1:2], -1, 0))); I = ciel(V); T, w = t[ok], np.c_[1 - u - v, u, v][ok]; b = np.einsum("pk,pkc->pc", w, UV[T].reshape(-1, 3, 2)); n = np.einsum("pk,pkc->pc", w, NO[T].reshape(-1, 3, 3)); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; Vo = V[ok]; m = M[T]; alb, comp = np.ones((len(T), 3)), np.tile([1., .5, 0], (len(T), 1))
    for k in np.unique(m):
        q = m == k; A, Cc, F = D.mats[k]; alb[q] = F[:3]; f = b[q] % 1.0
        for nom, sortie in ((A, alb), (Cc, comp)):
            if nom:
                x = texture(nom, 1); i, j = (f[:, 1] * x.shape[0]).astype(int) % x.shape[0], (f[:, 0] * x.shape[1]).astype(int) % x.shape[1]; y = x[i, j, :3] / 255.; sortie[q] = np.where(y <= .04045, y / 12.92, ((y + .055) / 1.055) ** 2.4) if sortie is alb else y
    n = np.where((n * Vo).sum(1)[:, None] > 0, -n, n); so = h * .75 - a * .55 + r * -.35; so /= np.linalg.norm(so); ao, ru, me = comp[:, 0:1], np.clip(comp[:, 1:2], .06, 1), comp[:, 2:3]; di = np.clip(n @ so, 0, 1)[:, None]; R = Vo - 2 * (n * Vo).sum(1)[:, None] * n; am = ciel(n) * .75; F0 = .04 * (1 - me) + alb * me; fr = F0 + (1 - F0) * (1 - np.clip(-(n * Vo).sum(1), 0, 1))[:, None] ** 5 * (1 - ru); hv = so - Vo; hv /= np.linalg.norm(hv, axis=1)[:, None]; sp = np.clip((n * hv).sum(1), 0, 1)[:, None] ** (2 / ru ** 3) * (1.2 - ru)
    L = alb * (1 - me) * (am * ao + 1.35 * di) + fr * (ciel(R) * (.35 + .65 * ao) + 1.2 * sp * (di > 0)) + alb * me * am * .25 * ao; I[ok] = L; I = I / (I + .85) * 1.35; return (np.clip(I, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8).reshape(H, W, 3)


VUES = {   # etat, oeil, point vise, tangente du demi-angle vertical, (temps du train, pas, tour de l'helice)
    "gauche": ("ouvert", (1.75, .30, -.95), (0, -.08, -1.0), .42, {}), "droite": ("ouvert", (-1.75, .30, -.95), (0, -.08, -1.0), .42, {}), "gauche_av": ("ouvert", (1.15, .75, .05), (0, -.05, -.95), .42, {}), "droite_ar": ("ouvert", (-1.05, .55, -1.9), (0, -.05, -1.0), .42, {}),
    "gros_plan_g": ("ouvert", (.92, .12, -1.35), (.1, -.02, -1.30), .38, {}), "gros_plan_d": ("ouvert", (-.92, .10, -.85), (-.1, -.05, -.90), .38, {}), "gros_plan_ar": ("ouvert", (.85, .30, -1.75), (.1, 0, -1.55), .38, {}), "bas_g": ("ouvert", (1.0, -.55, -1.1), (0, -.1, -1.05), .42, {}),
    "puits": ("ferme", (.12, -1.18, -1.95), (0, -.35, -1.55), .55, {"train": 4}), "puits_pose": ("ferme", (.35, -1.20, -2.25), (0, -.40, -1.55), .40, {"train": 10}), "puits_av": ("ferme", (-.15, -1.15, -1.15), (0, -.30, -1.6), .55, {"train": 6.67}),
    "echappement": ("ferme", (1.05, -.25, -.95), (.32, -.22, -.62), .22, {}), "entree_air": ("ferme", (.25, -.62, .85), (0, -.42, -.2), .20, {}),
    "pire_h1": ("ferme", (-.20, -.32, -.01), (.32, .51, .18), .21, {"pas": 19.5, "tour": 10}), "pire_h2": ("ferme", (-.11, .28, -.05), (.42, -.52, .24), .52, {"pas": 60, "tour": 20}), "pire_h3": ("ferme", (.30, -.07, 0), (-.61, -.37, .28), .52, {"pas": 35, "tour": 45}),
    "pire_a1": ("ouvert", (.61, -.15, .32), (-.02, .06, -.43), .17, {}), "pire_a2": ("ouvert", (-1.54, -.27, -1.77), (-.55, -.13, -1.67), .10, {}), "pire_a3": ("ouvert", (-.71, -.06, -1.69), (.26, -.27, -1.80), .30, {}),
    "helice": ("ferme", (.62, .28, .85), (0, 0, .10), .30, {}), "helice_ar": ("ferme", (.42, .22, -.32), (0, 0, .02), .45, {}), "helice_pied": ("ferme", (.30, .30, .22), (.12, .12, .02), .35, {"pas": 60}), "helice_petit_pas": ("ferme", (-.34, .22, .20), (-.12, .08, .0), .40, {"pas": -9.3, "tour": 20}), "helice_face": ("ferme", (.05, .05, 1.35), (0, 0, 0), .26, {"pas": 19.5})}


def decor(q, etat, train=10, pas=86.1, tour=0.0):
    k = lambda x: min(x, 4); D = Decor(); po = {"CAPOT_PORTE_G": 3.3334, "CAPOT_PORTE_D": 3.3334} if etat == "ouvert" and q < 4 else None
    D.ajoute("TBM960_MOTEUR", q, sans=("MOTEUR_PUITS",) if etat == "ouvert" else ("COMPARTIMENT_MOTEUR",) + (("MOTEUR_PUITS",) if train == 0 else ())); D.ajoute("TBM960_CAPOT", k(q), po); D.ajoute("TBM960_TRAIN", k(q + 1), {"TRAIN_AVANT": train}); D.ajoute("TBM960_FUSELAGE", k(q + 1)); D.ajoute("TBM960_HELICE", k(q), {"PROPELLER_PITCH": (90 - pas) / 30}, sans=("PROP_ROTATION",), base=S.tour(tour)); return D


if __name__ == "__main__":
    q = int(sys.argv[1]); RET = {m: np.load(f) for m in ("TBM960_MOTEUR", "TBM960_HELICE") for f in [os.path.join(S.TRAVAIL, "retire_%s_L%d.npz" % (m[7:], q))] if os.path.exists(f)}; cache = {}
    for nom in sys.argv[2:]:
        etat, oeil, vise, g, o = VUES[nom]; c = (etat, tuple(sorted(o.items())))
        if c not in cache: cache.clear(); cache[c] = decor(q, etat, **o)
        D = cache[c]; r = np.zeros(D.n, bool)
        for d, k, m, n, cle, nn, mat in D.T:
            if m in RET and "%d_%d" % cle in RET[m].files: r[d:d + k] = RET[m]["%d_%d" % cle]
        t, f = D.ecrit("ph_%d_%s" % (q, nom), r); K = C.camera(np.array([oeil], float), np.array([vise], float), np.array([g])); cam = t + ".cam"; open(cam, "wb").write(np.int32(1).tobytes() + K.tobytes()); X = []
        for sk in ("0", "1"): s = t + ".im" + sk; p = subprocess.run([os.path.join(S.ICI, "rayons.exe"), "image", t, f, s, cam, "%dx%d" % (LARGE, HAUT), "4", sk], capture_output=True, text=True, encoding="cp850"); assert p.returncode == 0, p.stderr; X.append(np.fromfile(s, np.float32).reshape(HAUT, LARGE, 4)); os.remove(s)
        for y in (t, f, cam): os.remove(y)
        A, B = rendu(D, X[0], K[0]), rendu(D, X[1], K[0]); Image.fromarray(A).save(os.path.join(S.ICI, "images", "L%d_%s_avant.png" % (q, nom))); Image.fromarray(B).save(os.path.join(S.ICI, "images", "L%d_%s_apres.png" % (q, nom))); e = np.abs(A.astype(int) - B).max(2); ch = X[0][..., 0] != X[1][..., 0]; fond = ch & (X[1][..., 0] < 0); print("%-18s pixels d'un autre triangle %.3f %%, couleur changee de plus de 12/255 : %.3f %%, fond a decouvert %d px" % (nom, 100 * ch.mean(), 100 * (e > 12).mean(), fond.sum()), flush=True)
