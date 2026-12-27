# -*- coding: utf-8 -*-
"""Rendu texture des modeles avec une camera quelconque (point principal decentre), par rayons.exe (lu dans allege, jamais modifie).
Tout est en pouces dans le repere H ; les modeles glTF sont en metres."""
import os, subprocess, sys
import numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); T = os.path.dirname(ICI); sys.path.insert(0, os.path.join(T, "allege")); sys.path.insert(0, ICI)
from gltf_np import Modele, trs
import cam
Image.MAX_IMAGE_PIXELS = None
MODELES = os.path.join(T, "avion", "projet", "model"); TEX = os.path.join(T, "avion", "projet", "texture"); TMP = os.path.join(ICI, "travail"); os.makedirs(TMP, exist_ok=True); RAYONS = os.path.join(T, "allege", "rayons.exe")
AXE = trs((-.0057153, -.0019062, -.0001663), (.00872355, -.02617595, .00022843, .99961926))
_T = {}


def texture(nom, taille=4096):
    if nom not in _T:
        x = Image.open(nom); x = x.convert("RGBA") if "A" in x.getbands() else x.convert("RGB")
        if x.size[0] > taille: x = x.resize((taille, taille), Image.BOX, reducing_gap=1.0)
        _T[nom] = np.asarray(x)
    return _T[nom]


class Decor:
    def __init__(self, taille=4096, livree=None): self.P, self.F, self.UV, self.NO, self.M, self.mats, self.T, self.n, self.taille, self.livree = [], [], [], [], [], [], [], 0, taille, livree

    def ajoute(self, module, niv=0, temps=None, sans=(), seulement=None, base=None, filtre=None):
        """base : matrice 4x4 en METRES appliquee apres le modele. filtre(noeud, matiere) -> bool"""
        m = Modele(os.path.join(MODELES, "%s_LOD%d.gltf" % (module, niv))); W = m.mondes(temps); B = np.eye(4) if base is None else np.asarray(base, float)
        if module.startswith("TBM960_HELICE"): B = B @ AXE
        for nom, cle, mat, X, I in m.morceaux(temps, B):
            anc = set(m.ancetres(cle[0]))
            if anc & set(sans) or (seulement and not anc & set(seulement)) or (filtre and not filtre(nom, mat)): continue
            e = mat.get("extensions", {})
            if "ASOBO_material_invisible" in e or mat.get("name", "").startswith("TBM960_COLLISION"): continue
            p = m.j["meshes"][m.N[cle[0]]["mesh"]]["primitives"][cle[1]]; a = p["attributes"]; N = m.lit(a["NORMAL"]).astype(float)
            if "skin" in m.N[cle[0]]:
                s = m.j["skins"][m.N[cle[0]]["skin"]]; BI = m.lit(s["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); J = np.stack([W[q] @ b for q, b in zip(s["joints"], BI)])[:, :3, :3]; N = np.einsum("vj,vjab,vb->va", m.lit(a["WEIGHTS_0"]).astype(float), J[m.lit(a["JOINTS_0"])], N)
            else: N = N @ W[cle[0]][:3, :3].T
            N = N @ B[:3, :3].T; k = len(I); q = mat.get("pbrMetallicRoughness", {})
            def im(t):
                if not t: return None
                u = m.j["images"][m.j["textures"][t["index"]].get("source", 0)]["uri"]; u = os.path.basename(u); f = os.path.join(T, "avion", "projet", self.livree, u) if self.livree else ""; return f if f and os.path.exists(f) else os.path.join(TEX, u)
            em = mat.get("emissiveFactor", [0, 0, 0]); blend = mat.get("alphaMode", "OPAQUE") != "OPAQUE"
            self.P.append(X[I].reshape(-1, 9)); self.F.append(np.full(k, (1 if mat.get("doubleSided") else 0) | (16 if blend else 0), np.uint8)); self.NO.append(N[I].reshape(-1, 9).astype(np.float32)); self.UV.append((m.lit(a["TEXCOORD_0"])[I] if "TEXCOORD_0" in a else np.zeros((k, 3, 2))).reshape(-1, 6).astype(np.float32))
            self.mats.append(dict(alb=im(q.get("baseColorTexture")), comp=im(q.get("metallicRoughnessTexture")), fac=q.get("baseColorFactor", [1, 1, 1, 1]), nom=mat.get("name", ""), em=em, blend=blend, noeud=nom, module=module)); self.M.append(np.full(k, len(self.mats) - 1, np.int32)); self.T.append((self.n, k, module, nom, mat.get("name", ""), cle)); self.n += k
        return m

    def trace(self, p, W, H, etiquettes=False, nom="vue", fils=4):
        """p : camera (cam.py) ; le point principal est arrondi au demi-pixel et la distorsion ignoree : rend aussi la camera exacte du rendu"""
        cx, cy = round(p[7]), round(p[8]); w, h = 2 * max(cx, W - cx), 2 * max(cy, H - cy); ox, oy = w // 2 - cx, h // 2 - cy; q = np.array(list(p[:7]) + [cx, cy], float); R = cam.rodrigues(p[3:6]); g = (h / 2) / p[6]; K = np.r_[p[:3] * .0254, R[2], R[0], g].astype(np.float32)
        P = np.vstack(self.P); F = np.concatenate(self.F); F = np.where((F & 16) != 0, 0 if etiquettes else 2, 2 if etiquettes else F & 1).astype(np.uint8); b = os.path.join(TMP, "%s_%d" % (nom, os.getpid())); t, d, c, s = b + ".tri", b + ".drap", b + ".cam", b + ".im"
        with open(t, "wb") as f: f.write(np.int32(len(P)).tobytes()); f.write(P.astype(np.float32).tobytes())
        F.tofile(d); open(c, "wb").write(np.int32(1).tobytes() + K.tobytes()); r = subprocess.run([RAYONS, "image", t, d, s, c, "%dx%d" % (w, h), str(fils), "0"], capture_output=True, text=True, encoding="cp850"); assert r.returncode == 0, r.stderr
        X = np.fromfile(s, np.float32).reshape(h, w, 4)[oy:oy + H, ox:ox + W].copy()
        for f in (t, d, c, s): os.remove(f)
        return X, q

    def points(self, X, q):
        """point 3D (pouces) de chaque pixel ; nan si rien"""
        H, W = X.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; d = cam.rayon(q, np.stack([xx.ravel() + .5, yy.ravel() + .5], 1)); D = (X[..., 3] / .0254).ravel(); P = q[:3] + d * D[:, None]; P[X[..., 0].ravel() < 0] = np.nan; return P.reshape(H, W, 3)

    def couleur(self, X, q, soleil=(.5, .7, .5), brut=False):
        """rend (couleurs 0..1, alpha, normale) pour l'image de triangles X"""
        UV, NO, M = np.vstack(self.UV), np.vstack(self.NO), np.concatenate(self.M); H, W = X.shape[:2]; t = X[..., 0].astype(int).ravel(); ok = t >= 0; u, v = X[..., 1].ravel()[ok], X[..., 2].ravel()[ok]; T_ = t[ok]; w = np.c_[1 - u - v, u, v]; b = np.einsum("pk,pkc->pc", w, UV[T_].reshape(-1, 3, 2)); n = np.einsum("pk,pkc->pc", w, NO[T_].reshape(-1, 3, 3)); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; m = M[T_]; alb = np.ones((len(T_), 3)); al = np.ones(len(T_)); em = np.zeros(len(T_))
        for k in np.unique(m):
            z = m == k; A = self.mats[k]; alb[z] = A["fac"][:3]; al[z] = A["fac"][3]; em[z] = 0 if A["alb"] else max(A["em"])
            if A["alb"]:
                x = texture(A["alb"], self.taille); f = b[z] % 1.0; fx, fy = f[:, 0] * x.shape[1] - .5, f[:, 1] * x.shape[0] - .5; i0, j0 = np.floor(fy).astype(int), np.floor(fx).astype(int); a1, b1 = (fy - i0)[:, None], (fx - j0)[:, None]; g = lambda i, j: x[i % x.shape[0], j % x.shape[1]].astype(float) / 255; y = g(i0, j0) * (1 - a1) * (1 - b1) + g(i0, j0 + 1) * (1 - a1) * b1 + g(i0 + 1, j0) * a1 * (1 - b1) + g(i0 + 1, j0 + 1) * a1 * b1; alb[z] = y[:, :3] * np.sqrt(np.array(A["fac"][:3])); al[z] = y[:, 3] if y.shape[1] == 4 and A["blend"] else (A["fac"][3] if A["blend"] else 1)
        yy, xx = np.mgrid[0:H, 0:W]; V = cam.rayon(q, np.stack([xx.ravel()[ok] + .5, yy.ravel()[ok] + .5], 1)); n = np.where((n * V).sum(1)[:, None] > 0, -n, n); so = np.array(soleil, float); so /= np.linalg.norm(so); di = np.clip(n @ so, 0, 1); lum = .45 + .25 * n[:, 1] + .55 * di; c = alb if brut else alb * np.sqrt(np.clip(lum, .05, 2))[:, None]; c = np.where(em[:, None] > 0, 1.0, c); C = np.zeros((H * W, 3)); Al = np.zeros(H * W); Nn = np.full((H * W, 3), np.nan); C[ok] = np.clip(c, 0, 1); Al[ok] = al; Nn[ok] = n; return C.reshape(H, W, 3), Al.reshape(H, W), Nn.reshape(H, W, 3)

    def photo(self, p, W, H, fond=(.42, .47, .52), nom="vue", soleil=(.5, .7, .5), tolerance=.25):
        """image complete, etiquettes composees ; rend image, points 3D, triangles, camera du rendu"""
        X, q = self.trace(p, W, H, False, nom); C, A, N = self.couleur(X, q, soleil); I = np.where((X[..., 0] >= 0)[..., None], C, np.array(fond)); E, _ = self.trace(p, W, H, True, nom); Ce, Ae, _ = self.couleur(E, q, soleil); d0 = np.where(X[..., 0] >= 0, X[..., 3], 1e9); vu = (E[..., 0] >= 0) & (E[..., 3] < d0 + tolerance * .0254); a = np.where(vu, Ae, 0)[..., None]; I = I * (1 - a) + Ce * a; return I, self.points(X, q), X, q, N

    def noms(self, X):
        """numero de la piece (indice dans self.T) par pixel"""
        d = np.array([t[0] for t in self.T]); t = X[..., 0].astype(int); return np.where(t >= 0, np.searchsorted(d, np.maximum(t, 0), "right") - 1, -1)


def sauve(I, f): Image.fromarray((np.clip(I, 0, 1) * 255 + .5).astype(np.uint8)).save(f)


def lit(f): return np.asarray(Image.open(f).convert("RGB")).astype(float) / 255
