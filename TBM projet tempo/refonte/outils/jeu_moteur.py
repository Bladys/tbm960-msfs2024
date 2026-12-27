# -*- coding: utf-8 -*-
"""Le moteur exporte, dessine a peu pres comme le jeu, depuis les cameras de la video du vrai 960 : memes triangles, memes normales, memes textures (couleur, ombre, rugosite, metal, relief), lumiere d'ambiance multipliee par l'ombre cuite. Ni Blender ni carte graphique, vingt secondes.
    python jeu_moteur.py <projet> <dossier des images> vues=874,865d [nom=jeu] [large=1200] [carte=d3] [portes=1] [niveau=0] [gain=1.6] [montre=ombre|couleur] [gamma=.5 : essai d'une autre courbe d'ombre]
                         [libre="nom;x,y,station;x,y,station;champ|nom2;..." : vues libres, de l'oeil vers un point, en pouces (x a gauche, y en haut), champ horizontal en degres]
projet : dossier qui contient model/ et texture/ (ou modele=<dossier> textures=<dossier>, pour la 0.7.0 par exemple). carte : nom d'une image de matieres_video.py deja faite des memes vues ; sa carte des pieces sert a compare_matieres.py.
Ciel couvert, le meme que matieres_video.py. Ce n'est pas le jeu : pas de soleil, pas d'ombre portee, pas de reflet des pieces entre elles. Bon pour juger l'ombre cuite, la rugosite, les coutures et les faces manquantes (fond bleu a travers une piece)."""
import sys, os, json, math, subprocess, shutil
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(os.path.dirname(ICI), "avion", "src"); sys.path.insert(0, S)
import numpy as np
from PIL import Image
from gltf_np import Modele
Image.MAX_IMAGE_PIXELS = None; IN = .0254; A = sys.argv[1:]; O = dict(a.split("=", 1) for a in A[2:] if "=" in a); PROJET, D = A[0], A[1]; NOM = O.get("nom", "jeu"); os.makedirs(D, exist_ok=True); MODELE, TEXTURES = O.get("modele", os.path.join(PROJET, "model")), O.get("textures", os.path.join(PROJET, "texture"))
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, 12.92 * c, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)


def acc(d, i):
    a = d.j["accessors"][i]; v = d.j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); ct = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5120: np.int8, 5122: np.int16, 5131: np.float16, 5121: np.uint8}[a["componentType"]]; k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]; t = np.dtype(ct).itemsize * k; s = v.get("byteStride", 0) or t
    r = np.lib.stride_tricks.as_strided(np.frombuffer(d.b, np.uint8, s * (a["count"] - 1) + t, o), (a["count"], t), (s, 1)).copy().view(ct).reshape(-1, k); return r


def charge(portes=1.0, niveau=0):
    L = []
    for m in ("MOTEUR", "CAPOT"):
        d = Modele(os.path.join(MODELE, "TBM960_%s_LOD%d.gltf" % (m, niveau))); j = d.j
        for n, (i, k), ma, X, I in d.morceaux({"CAPOT_PORTE_G": 3.34 * portes, "CAPOT_PORTE_D": 3.34 * portes} if m == "CAPOT" and portes else None):
            nm = ma.get("name", "")
            if "COLLISION" in nm or (n.startswith("MOTEUR_PUITS") and portes): continue
            p = j["meshes"][d.N[i]["mesh"]]["primitives"][k]["attributes"]; P0 = acc(d, p["POSITION"]).astype(float); N0 = acc(d, p["NORMAL"]).astype(float); q = j["accessors"][p["TEXCOORD_0"]]; uv = acc(d, p["TEXCOORD_0"]); uv = (uv.view(np.float16) if uv.dtype == np.uint16 and not q.get("normalized") else uv / 65535. if uv.dtype == np.uint16 else uv).astype(float)
            M = np.linalg.lstsq(np.c_[P0, np.ones(len(P0))], X, rcond=None)[0].T[:3, :3]; N1 = N0[:, :3] @ np.linalg.inv(M); N1 /= np.linalg.norm(N1, axis=1, keepdims=True) + 1e-20; b = ma.get("pbrMetallicRoughness", {}); im = lambda t: None if t is None else os.path.basename(j["images"][j["textures"][t["index"]].get("source", 0)]["uri"].replace("\\", "/"))
            L.append(dict(noeud=n, mat=nm, V=X[I], N=N1[I], U=uv[I], alb=im(b.get("baseColorTexture")), orm=im(b.get("metallicRoughnessTexture")), nor=im(ma.get("normalTexture")), deux=ma.get("doubleSided", False), trou=ma.get("alphaMode") == "MASK"))
    return L


_I = {}
def tex(f, uv, brut=False, pas=0.0):
    """lecture lissee ; pas : cote d'un pixel de l'ecran, en part de la planche : au-dela d'un pixel de planche, l'image reduite (comme le jeu, qui prend la plus proche)"""
    if f not in _I: _I[f] = np.asarray(Image.open(os.path.join(TEXTURES, f)).convert("RGB"))
    m = int(np.clip(round(math.log2(max(pas * _I[f].shape[1], 1))), 0, 6))
    if m and (f, m) not in _I: _I[f, m] = np.asarray(Image.fromarray(_I[f]).reduce(2 ** m))
    a = _I[f, m] if m else _I[f]; h, w = a.shape[:2]; x, y = uv[:, 0] % 1 * w - .5, uv[:, 1] % 1 * h - .5; i, j = np.floor(x).astype(int), np.floor(y).astype(int); s, t = (x - i)[:, None], (y - j)[:, None]; g = lambda i, j: (lambda c: c if brut else lin(c))(a[j % h, i % w].astype(float) / 255); return (g(i, j) * (1 - s) + g(i + 1, j) * s) * (1 - t) + (g(i, j + 1) * (1 - s) + g(i + 1, j + 1) * s) * t


def ciel(d):
    """clarte du ciel couvert et du parking dans la direction d (x gauche, y haut, z nez), comme matieres_video.py : un cote plus clair"""
    h = (d[:, 1] + 1) / 2; c = np.stack([np.interp(h, (0, .485, .505, .62, 1), v) for v in ((.30, .33, .70, .92, .62), (.295, .325, .72, .95, .72), (.28, .31, .74, 1.0, .86))], 1); k = np.clip(((d @ (np.array([.55, .63, -.55]) / np.linalg.norm([.55, .63, .55]))) - .1) / .9, 0, 1); return c * (.80 + 1.1 * (k * k * (3 - 2 * k)))[:, None]


def prefiltre(n=(48, 96), rug=(.0, .12, .2, .3, .4, .52, .66, .82, 1.0)):
    """ciel floute par rugosite (lobe GGX autour du reflet), et ciel vu par une surface mate"""
    t, p = np.meshgrid((np.arange(n[0]) + .5) / n[0] * math.pi, (np.arange(n[1]) + .5) / n[1] * 2 * math.pi, indexing="ij"); d = np.stack([np.sin(t) * np.cos(p), np.cos(t), np.sin(t) * np.sin(p)], -1).reshape(-1, 3); w = np.sin(t).reshape(-1); E = ciel(d); c = np.clip(d @ d.T, -1, 1); R = []
    for r in rug:
        if r == 0: R.append(E); continue
        a2 = r ** 4; h = (1 + c) / 2; k = np.where(c > 0, c / (h * (a2 - 1) + 1) ** 2, 0) * w; R.append(k @ E / k.sum(1)[:, None])      # demi-angle : cos2 = (1 + cos) / 2
    k = np.maximum(c, 0) * w; return n, np.array(rug), np.array([x.reshape(n[0], n[1], 3) for x in R]), (k @ E / k.sum(1)[:, None]).reshape(n[0], n[1], 3)


def lit(M, n, d):
    t = np.arccos(np.clip(d[:, 1], -1, 1)) / math.pi * n[0] - .5; p = (np.arctan2(d[:, 2], d[:, 0]) / (2 * math.pi)) % 1 * n[1] - .5; i, j = np.clip(np.floor(t).astype(int), 0, n[0] - 2), np.floor(p).astype(int); a, b = np.clip(t - i, 0, 1)[:, None], (p - j)[:, None]; g = lambda i, j: M[..., i, j % n[1], :]; return (g(i, j) * (1 - b) + g(i, j + 1) * b) * (1 - a) + (g(i + 1, j) * (1 - b) + g(i + 1, j + 1) * b) * a


def rayonne(X, drap, K, cote):
    t = os.path.join(D, "_jeu_%d" % os.getpid()); open(t + ".tri", "wb").write(np.int32(len(X)).tobytes() + np.ascontiguousarray(X, np.float32).tobytes()); np.asarray(drap, np.uint8).tofile(t + ".drap"); open(t + ".cam", "wb").write(np.int32(1).tobytes() + np.float32(K).tobytes())
    r = subprocess.run([os.path.join(S, "rayons_moteur.exe"), "photos", t + ".tri", t + ".drap", t + ".s", t + ".cam", str(cote), "6", "1"], capture_output=True, text=True, encoding="cp850"); assert r.returncode == 0, r.stdout + r.stderr; z = np.fromfile(t + ".s", np.float32).reshape(cote, cote, 4)
    for e in (".tri", ".drap", ".cam", ".s"): os.remove(t + e)
    return z


L = charge(float(O.get("portes", 1)), int(O.get("niveau", 0))); LOC = (31.53 + 3.85 - (31.6 + 3.85) / .967) * IN
for p in L: p["V"] = p["V"].astype(float).copy()
X = np.concatenate([p["V"] for p in L]); XV = X.copy(); XV[..., 2] = XV[..., 2] / .967 - LOC      # stations de la video, comme matieres_video.py
VUES = [(v, None) for v in O.get("vues", "" if "libre" in O else "874").split(",") if v] + [(v.split(";")[0], v.split(";")[1:]) for v in O.get("libre", "").split("|") if v]
de = np.repeat(np.arange(len(L)), [len(p["V"]) for p in L]); deb = np.cumsum([0] + [len(p["V"]) for p in L]); drap = np.array([p["deux"] for p in L]).astype(np.uint8)[de]; NC, RUG, SPEC, MAT = prefiltre(); Q = json.load(open(os.path.join(ICI, "video_moteur", "cameras.json"), encoding="utf8")); montre = O.get("montre", "")
for vue, li in VUES:
    if li:
        W1 = int(O.get("large", 1200)); H1 = W1 * 2 // 3; e, c = [np.array([float(t) for t in q.split(",")]) for q in li[:2]]; e, c = [np.array([t[0], t[1], -3.85 - t[2]]) for t in (e, c)]; f = (c - e) / np.linalg.norm(c - e); r = np.cross(f, (0, 1., 0)); r /= np.linalg.norm(r); h = np.cross(r, f); k = math.tan(math.radians(float(li[2])) / 2); x, y = np.meshgrid(((np.arange(W1) + .5) / W1 * 2 - 1) * k, (1 - (np.arange(H1) + .5) / H1 * 2) * k * H1 / W1); d = f + r * x[..., None] + h * y[..., None]; c = dict(C=e); XX = X
    else:
        XX = XV; v = Q["vues"][vue]; c = Q["cameras"][v["cam"]]; W1 = int(O.get("large", 1200)); H1 = int(round(W1 * v["taille"][1] / v["taille"][0])); x, y = np.meshgrid((np.arange(W1) + .5) / W1 * v["taille"][0] / v["k"] + v["x0"], (np.arange(H1) + .5) / H1 * v["taille"][1] / v["k"] + v["y0"]); a, b = (x - c["cx"]) / c["f"], (y - c["cy"]) / c["f"]; q = 1 - c["k1"] * (a * a + b * b); d = np.stack([a * q, b * q, np.ones_like(a)], -1) @ np.array(c["R"])
    d /= np.linalg.norm(d, axis=2, keepdims=True); angle = np.linalg.norm(d[H1 // 2, W1 // 2 + 1] - d[H1 // 2, W1 // 2])
    f = d[H1 // 2, W1 // 2]; r = np.cross(f, (0, 1., 0)); r /= np.linalg.norm(r); h = np.cross(r, f); z = d @ f; pu, pv = d @ r / z, d @ h / z; g = max(np.abs(pu).max(), np.abs(pv).max()) * 1.01; n = int(W1 * 1.6 * g / np.abs(pu).max()); o = np.array(c["C"]) * IN; Z = rayonne(XX, drap, np.r_[o, f, r, g], n)
    i, j = np.clip((((h @ np.cross(r, f)) * pv / g + 1) / 2 * n).astype(int), 0, n - 1), np.clip(((pu / g + 1) / 2 * n).astype(int), 0, n - 1); P = Z[i, j]; t = P[..., 0].astype(int); ok = t >= 0; T0 = t[ok]; w = np.c_[1 - P[ok][:, 1] - P[ok][:, 2], P[ok][:, 1], P[ok][:, 2]]; V_ = -d[ok]; C = np.zeros((len(T0), 3)); pc = de[T0]
    for k in np.unique(pc):
        s = L[k]; m = pc == k; e = T0[m] - deb[k]; W = w[m]; uv = np.einsum("pk,pkc->pc", W, s["U"][e]); N = np.einsum("pk,pkc->pc", W, s["N"][e]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-20; Y = XX[deb[k]:deb[k + 1]][e]; u_ = s["U"][e]; u1, u2 = u_[:, 1] - u_[:, 0], u_[:, 2] - u_[:, 0]; pas = float(np.median(np.sqrt(np.abs(u1[:, 0] * u2[:, 1] - u1[:, 1] * u2[:, 0]) / (np.linalg.norm(np.cross(Y[:, 1] - Y[:, 0], Y[:, 2] - Y[:, 0]), axis=1) + 1e-20)) * P[ok][m, 3])) * angle
        alb = tex(s["alb"], uv, False, pas) if s["alb"] else np.full((m.sum(), 3), .5); om = tex(s["orm"], uv, True, pas) if s["orm"] else np.ones((m.sum(), 3)); ao, ru, me = om[:, 0], np.clip(om[:, 1], .04, 1), om[:, 2:3]
        if "gamma" in O: c0 = np.clip(((ao - .12) / .88 - .04) / .96, 0, 1); ao = .12 + .88 * (.04 + .96 * c0 ** (float(O["gamma"]) / .38))      # essai d'une autre courbe d'ombre sans repeindre (peindre_moteur.py : PUISSANCE = .38)
        if s["nor"]:
            E1, E2 = Y[:, 1] - Y[:, 0], Y[:, 2] - Y[:, 0]; d1, d2 = s["U"][e][:, 1] - s["U"][e][:, 0], s["U"][e][:, 2] - s["U"][e][:, 0]; det = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; det = np.where(np.abs(det) < 1e-16, 1e-16, det)[:, None]; tg, bt = (E1 * d2[:, 1:] - E2 * d1[:, 1:]) / det, (E2 * d1[:, :1] - E1 * d2[:, :1]) / det; tg -= N * (tg * N).sum(1)[:, None]; tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-20; bs = np.cross(N, tg); bs *= np.sign((bs * bt).sum(1))[:, None]
            q = tex(s["nor"], uv, True, pas) * 2 - 1; q[:, 2] = np.sqrt(np.clip(1 - q[:, 0] ** 2 - q[:, 1] ** 2, .01, 1)); N = tg * q[:, :1] + bs * q[:, 1:2] + N * q[:, 2:]; N /= np.linalg.norm(N, axis=1, keepdims=True)      # DirectX : le vert suit l'image vers le bas, comme bt dans le glTF
        vv = V_[m]; nv = np.clip((N * vv).sum(1), 1e-3, 1); rf = 2 * nv[:, None] * N - vv; F0 = .04 * (1 - me) + alb * me; r4 = np.stack([ru * -1 + 1, ru * -.0275 + .0425, ru * -.572 + 1.04, ru * .022 - .04], 1); a4 = np.minimum(r4[:, 0] ** 2, 2 ** (-9.28 * nv)) * r4[:, 0] + r4[:, 1]; AB = np.stack([-1.04 * a4 + r4[:, 2], 1.04 * a4 + r4[:, 3]], 1)      # partage de Karis
        lv = np.interp(ru, RUG, np.arange(len(RUG))); l0 = np.clip(np.floor(lv).astype(int), 0, len(RUG) - 2); fr = (lv - l0)[:, None]; sp = np.zeros((m.sum(), 3))
        for l in np.unique(l0): u = l0 == l; sp[u] = lit(SPEC[l], NC, rf[u]) * (1 - fr[u]) + lit(SPEC[l + 1], NC, rf[u]) * fr[u]
        so = np.clip((nv + ao) ** np.exp2(-16 * ru - 1) - 1 + ao, 0, 1)[:, None]; C[m] = lit(MAT, NC, N) * alb * (1 - me) * ao[:, None] + sp * (F0 * AB[:, :1] + AB[:, 1:]) * so
        if montre == "ombre": C[m] = lin(ao)[:, None]
        if montre == "couleur": C[m] = alb
    im = np.zeros((H1, W1, 3)); im[~ok] = (.03, .10, .35); im[ok] = C * (float(O.get("gain", 1.6)) if not montre else 1); f_ = os.path.join(D, "%s_%s.png" % (vue, NOM)); Image.fromarray((np.clip(srgb(im), 0, 1) * 255).astype(np.uint8)).save(f_); print("image", f_, "%.1f %% de fond" % (100 * (~ok).mean()))
    if O.get("carte") and os.path.exists(os.path.join(D, "%s_%s_pieces.npz" % (vue, O["carte"]))): shutil.copy2(os.path.join(D, "%s_%s_pieces.npz" % (vue, O["carte"])), os.path.join(D, "%s_%s_pieces.npz" % (vue, NOM)))
