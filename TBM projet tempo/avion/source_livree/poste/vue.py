# -*- coding: utf-8 -*-
"""Rendus du poste sans carte graphique : pieces opaques, puis etiquettes, puis verres. Yeux et points vises en pouces, repere H."""
import os, subprocess, sys
import numpy as np
from PIL import Image
import scene as S, photo as F, cameras as C
from gltf_np import Modele

IMG = os.path.join(S.ICI, "..", "images"); ORIG = S.MODELES; SORTIE_F = os.path.join(S.ICI, "..", "sortie", "fuselage"); SORTIE_M = os.path.join(S.ICI, "..", "sortie", "model")
OEIL = np.array([11.4, 25.2, -135.2])      # oeil actuel (cameras.cfg)


class Poste(F.Decor):
    """Comme Decor, mais garde aussi les matieres completes et les drapeaux de couche."""
    def __init__(self): super().__init__(); self.mj = []

    def ajoute(self, module, niv=0, temps=None, sans=(), seulement=None, base=None, dossier=S.MODELES, cible=None):
        d = len(self.T); m = super().ajoute(module, niv, temps, sans, seulement, base, dossier, cible)
        for deb, k, mod, n, (i, pr), nom, mat in self.T[d:]: self.mj.append(m.j["materials"][m.j["meshes"][m.N[i]["mesh"]]["primitives"][pr]["material"]])
        return m


def lance(D, choix, K, L, H, nom):
    """choix : booleen par triangle. Image des seuls triangles choisis."""
    P = np.vstack(D.P)[choix]; f = (np.concatenate(D.F)[choix] & 1).astype(np.uint8); ids = np.flatnonzero(choix)
    if not len(P): return np.full((H, L, 4), -1, np.float32)
    t = os.path.join(S.TRAVAIL, "vue_%s_%d" % (nom, os.getpid())); open(t + ".tri", "wb").write(np.int32(len(P)).tobytes() + P.astype(np.float32).tobytes()); f.tofile(t + ".drap"); open(t + ".cam", "wb").write(np.int32(1).tobytes() + K.astype(np.float32).tobytes())
    p = subprocess.run([os.path.join(S.ICI, "rayons.exe"), "image", t + ".tri", t + ".drap", t + ".im", t + ".cam", "%dx%d" % (L, H), "4", "0"], capture_output=True, text=True, encoding="cp850"); assert p.returncode == 0, p.stderr
    X = np.fromfile(t + ".im", np.float32).reshape(H, L, 4).copy(); q = X[..., 0] >= 0; X[..., 0][q] = ids[X[..., 0][q].astype(int)]
    for e in (".tri", ".drap", ".cam", ".im"): os.remove(t + e)
    return X


def eclaire(D, X, K, poste=True):
    """Couleur lineaire et opacite de chaque pixel touche. Lumiere douce du haut et de l'avant, plus une lampe a l'oeil : pour voir la forme, pas pour imiter le jeu."""
    UV, NO, M = np.vstack(D.UV), np.vstack(D.NO), np.concatenate(D.M); H, W = X.shape[:2]; t = X[..., 0].astype(np.int64).ravel(); ok = t >= 0; u, v = X[..., 1].ravel(), X[..., 2].ravel()
    o, a, r, g = K[:3], K[3:6], K[6:9], K[9]; h = np.cross(r, a); yy, xx = np.mgrid[0:H, 0:W]; V = a + r * (((xx + .5) / W * 2 - 1) * g * W / H)[..., None] + h * ((1 - (yy + .5) / H * 2) * g)[..., None]; V = (V / np.linalg.norm(V, axis=2)[..., None]).reshape(-1, 3)
    I = np.zeros((H * W, 3)); al = np.zeros(H * W); T = t[ok]; w = np.c_[1 - u - v, u, v][ok]; b = np.einsum("pk,pkc->pc", w, UV[T].reshape(-1, 3, 2)); n = np.einsum("pk,pkc->pc", w, NO[T].reshape(-1, 3, 3)); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; Vo = V[ok]; m = M[T]
    alb, comp, opa, emi = np.ones((len(T), 3)), np.tile([1., .5, 0], (len(T), 1)), np.ones(len(T)), np.zeros((len(T), 3))
    for k in np.unique(m):
        q = m == k; A, Cc, Fa = D.mats[k]; alb[q] = Fa[:3]; opa[q] = Fa[3] if D.mj[k].get("alphaMode", "OPAQUE") != "OPAQUE" else 1; f = b[q] % 1.0
        for nom, quoi in ((A, 0), (Cc, 1)):
            if nom:
                try: x = F.texture(nom, 1)
                except FileNotFoundError: continue
                i, j = (f[:, 1] * x.shape[0]).astype(int) % x.shape[0], (f[:, 0] * x.shape[1]).astype(int) % x.shape[1]; y = x[i, j] / 255.
                if quoi == 0:
                    alb[q] = np.where(y[:, :3] <= .04045, y[:, :3] / 12.92, ((y[:, :3] + .055) / 1.055) ** 2.4) * np.array(Fa[:3])
                    if x.shape[2] == 4 and D.mj[k].get("alphaMode", "OPAQUE") != "OPAQUE": opa[q] = y[:, 3] * Fa[3]
                else: comp[q] = y[:, :3]
        e = np.array(D.mj[k].get("emissiveFactor", [0, 0, 0]), float)
        if e.max() > 0: emi[q] = e / e.max() * D.__dict__.get("lueur", {}).get(D.mj[k]["name"], 1.0)
    n = np.where((n * Vo).sum(1)[:, None] > 0, -n, n); ao, ru, me = comp[:, 0:1], np.clip(comp[:, 1:2], .06, 1), comp[:, 2:3]; haut = .55 + .45 * n[:, 1:2]; av = np.clip(n[:, 2:3], 0, 1) * .5; tete = np.clip(-(n * Vo).sum(1), 0, 1)[:, None]
    R = Vo - 2 * (n * Vo).sum(1)[:, None] * n; F0 = .04 * (1 - me) + alb * me; am = (.55 * haut + av) * (.35 + .65 * ao); ref = np.clip(.15 + .8 * R[:, 1:2] + .5 * np.clip(R[:, 2:3], 0, 1), .03, 1.6) * (.3 + .7 * ao)
    c = alb * (1 - me) * (am + .9 * tete ** 1.5) + F0 * ref * (1.3 - ru) + F0 * me * .5 * am + F0 * 2 * tete ** (4 / ru ** 2) * (1.1 - ru) + emi; I[ok] = c; al[ok] = opa; return I.reshape(H, W, 3), al.reshape(H, W)


def verre(mat): return mat.get("alphaMode", "OPAQUE") != "OPAQUE"
def etiquette(mat): return "ASOBO_material_geometry_decal" in mat.get("extensions", {})


def rend(D, oeil, vise, g=.55, L=1280, H=800, nom="v", ciel=(.62, .72, .85), fichier=None, gain=1.0, verres=True):
    """g : tangente du demi-angle vertical. Rend l'image et la carte des triangles."""
    K = C.camera(np.array([oeil], float) * .0254, np.array([vise], float) * .0254, np.array([g])); K0 = K[0].astype(float); M = np.concatenate(D.M); dec = np.array([etiquette(m) for m in D.mj])[M]; ver = np.array([verre(m) and not etiquette(m) for m in D.mj])[M]
    X = lance(D, ~dec & ~ver, K, L, H, nom + "o"); c, a = eclaire(D, X, K0); fond = np.array(ciel)[None, None] * np.ones((H, L, 1)); I = np.where(a[..., None] > 0, c, fond); prof = np.where(X[..., 0] >= 0, X[..., 3], 1e9)
    X2 = lance(D, dec, K, L, H, nom + "d")
    if (X2[..., 0] >= 0).any():
        c, a = eclaire(D, X2, K0); vu = (X2[..., 0] >= 0) & (X2[..., 3] < prof + 2e-4); a = np.where(vu, a, 0)[..., None]; I = I * (1 - a) + c * a
    if verres:
        X3 = lance(D, ver, K, L, H, nom + "v")
        if (X3[..., 0] >= 0).any(): c, a = eclaire(D, X3, K0); vu = (X3[..., 0] >= 0) & (X3[..., 3] < prof); a = np.where(vu, a, 0)[..., None]; I = I * (1 - a) + c * a
    I = I * gain; I = I / (I + .55) * 1.35; P = (np.clip(I, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)
    if fichier: Image.fromarray(P).save(os.path.join(IMG, fichier), quality=88)
    return P, X


def direction(oeil, lacet=0, tangage=0):
    """lacet positif vers la droite de l'avion, tangage positif vers le haut, en degres : point vise a 100 pouces."""
    l, t = np.radians(lacet), np.radians(tangage); return np.asarray(oeil, float) + 100 * np.array([-np.sin(l) * np.cos(t), np.sin(t), np.cos(l) * np.cos(t)])
