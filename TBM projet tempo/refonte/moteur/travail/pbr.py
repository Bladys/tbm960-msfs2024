# -*- coding: utf-8 -*-
"""Rendu plus proche du jeu : normales lisses du fichier, carte de relief, metal et rugosite, reflet d'un hangar simple. Pour juger l'ombrage et les textures (le rendu rapide, lui, montre les facettes)."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
import scene
from gltf_np import Modele
def acc(d, i):
    a = d.j["accessors"][i]; v = d.j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); ct = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5120: np.int8, 5122: np.int16, 5131: np.float16, 5121: np.uint8}[a["componentType"]]; k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]; t = np.dtype(ct).itemsize * k; s = v.get("byteStride", 0)
    if s and s != t: return np.stack([np.frombuffer(d.b, ct, k, o + s * n) for n in range(a["count"])]).astype(float)
    return np.frombuffer(d.b, ct, a["count"] * k, o).reshape(-1, k).astype(float)
_I = {}
def image(u, lin_=False, q=4096):
    u = os.path.basename(u.replace("\\", "/"))
    if u not in _I:
        f = scene.P + "texture.RAYSTUDIO_N530VX/" + u; f = f if os.path.exists(f) else scene.P + "texture/" + u; im = Image.open(f); im = im.convert("RGB"); _I[u] = np.asarray(im)
    return _I[u]
def charge_pbr(modules, temps, niveau=0):
    """comme scene.charge, avec normales lisses (dans le repere du monde) et les trois cartes"""
    L = []
    for m in modules:
        d = Modele("%s/TBM960_%s_LOD%d.gltf" % (scene.P + "model", m, niveau)); j = d.j
        for n, (i, k), ma, X, I in d.morceaux(temps.get(m) or None):
            nm = ma.get("name", ""); ex = ma.get("extensions", {}); mode = ma.get("alphaMode", "OPAQUE")
            if "COLLISION" in nm or "ZONE_DE_CLIC" in nm or "OCCULTEUR" in nm or "OCCULTEUR" in n or n.startswith(("TBM960_COL_", "TAB_ZONE", "IMMAT", "GPU_CABLE", "CABLE_PP", "MOTEUR_PUITS")): continue
            if mode == "BLEND" and "ASOBO_material_geometry_decal" not in ex: continue
            p = j["meshes"][d.N[i]["mesh"]]["primitives"][k]; at = p["attributes"]; P0 = acc(d, at["POSITION"]); N0 = acc(d, at["NORMAL"]) if "NORMAL" in at else None; uv = acc(d, at["TEXCOORD_0"]) if "TEXCOORD_0" in at else np.zeros((len(X), 2))
            A = np.linalg.lstsq(np.c_[P0, np.ones(len(P0))], X, rcond=None)[0].T[:3, :3] if len(P0) > 3 else np.eye(3); N1 = N0 @ np.linalg.inv(A) if N0 is not None else None
            if N1 is not None: N1 = N1 / (np.linalg.norm(N1, axis=1, keepdims=True) + 1e-20)
            b = ma.get("pbrMetallicRoughness", {}); g = lambda t: None if t is None else j["images"][j["textures"][t["index"]].get("source", 0)]["uri"]
            L.append(dict(module=m, noeud=n, mat=nm, V=X[I], N=N1[I] if N1 is not None else None, UV=uv[I], alb=g(b.get("baseColorTexture")), orm=g(b.get("metallicRoughnessTexture")), nor=g(ma.get("normalTexture")), fac=np.array(b.get("baseColorFactor", (1, 1, 1, 1)), float)[:3], mf=b.get("metallicFactor", 1.), rf=b.get("roughnessFactor", 1.)))
    return L
def tex(u, uv):
    A = image(u); h, w = A.shape[:2]; x = uv[:, 0] % 1 * w - .5; y = uv[:, 1] % 1 * h - .5; x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); a, b = (x - x0)[:, None], (y - y0)[:, None]; f = lambda i, j: A[j % h, i % w].astype(float) / 255; return (f(x0, y0) * (1 - a) + f(x0 + 1, y0) * a) * (1 - b) + (f(x0, y0 + 1) * (1 - a) + f(x0 + 1, y0 + 1) * a) * b
def hangar(D, r):
    """lumiere d'un hangar : plafond clair a rampes, sol beton, porte ouverte ; r : rugosite (adoucit)"""
    y = D[:, 1]; e = np.clip(r[:, None], .06, 1); az = np.arctan2(D[:, 0], D[:, 2]); s = 1 / (1 + np.exp(-y[:, None] / (.05 + .5 * e))); sol = np.array([.20, .19, .18]); haut = np.array([.55, .58, .62]); c = sol * (1 - s) + haut * s; ramp = np.maximum(0, np.cos(az * 4)) ** (2 / (.12 + e[:, 0])) * np.exp(-((y - .62) / (.10 + .5 * e[:, 0])) ** 2); porte = np.exp(-((np.abs(az) - 1.9) / (.35 + .6 * e[:, 0])) ** 2) * np.exp(-((y - .12) / (.22 + .5 * e[:, 0])) ** 2); return c + ramp[:, None] * np.array([2.6, 2.6, 2.5]) * (1.15 - e) + porte[:, None] * np.array([1.5, 1.6, 1.8]) * (1.1 - .6 * e)
def rend_pbr(S, K, L=1200, H=900, relief=True, lisse=True, nom=None):
    tri = np.concatenate([s["V"] for s in S]); deb = np.cumsum([0] + [len(s["V"]) for s in S]); X = scene.lance(tri, K, L, H, "p"); t = X[..., 0].astype(int); ok = t >= 0; T0 = t[ok]; u, v = X[..., 1][ok], X[..., 2][ok]; w = np.c_[1 - u - v, u, v]; pc = np.searchsorted(deb, T0, "right") - 1; o = K[:3]; C = np.zeros((len(T0), 3)); G = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); G /= np.linalg.norm(G, axis=1, keepdims=True) + 1e-20
    for p in np.unique(pc):
        s = S[p]; m = pc == p; f = T0[m] - deb[p]; W = w[m]; uv = np.einsum("pk,pkc->pc", W, s["UV"][f]); P_ = np.einsum("pk,pkc->pc", W, s["V"][f]); vv = P_ - o; vv /= np.linalg.norm(vv, axis=1, keepdims=True); ng = G[T0[m]]; n = np.einsum("pk,pkc->pc", W, s["N"][f]) if lisse and s["N"] is not None else ng.copy(); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-20
        alb = lin(tex(s["alb"], uv)) * s["fac"] if s["alb"] else np.tile(s["fac"], (m.sum(), 1)); orm = tex(s["orm"], uv) if s["orm"] else np.ones((m.sum(), 3)); ao, ru, me = orm[:, 0], np.clip(orm[:, 1] * s["rf"], .05, 1), orm[:, 2] * s["mf"]
        if relief and s["nor"]:
            V_ = s["V"][f]; U_ = s["UV"][f]; e1, e2 = V_[:, 1] - V_[:, 0], V_[:, 2] - V_[:, 0]; d1, d2 = U_[:, 1] - U_[:, 0], U_[:, 2] - U_[:, 0]; q = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; q = np.where(np.abs(q) < 1e-14, 1e-14, q)[:, None]; tg = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / q; bt = (e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) / q; tg -= n * (tg * n).sum(1)[:, None]; tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-20; bt -= n * (bt * n).sum(1)[:, None]; bt /= np.linalg.norm(bt, axis=1, keepdims=True) + 1e-20; c = tex(s["nor"], uv) * 2 - 1; c[:, 2] = np.sqrt(np.clip(1 - c[:, 0] ** 2 - c[:, 1] ** 2, 0, 1)); n = tg * c[:, :1] + SIGNE * bt * c[:, 1:2] + n * c[:, 2:]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-20
        n = np.where(((n * vv).sum(1) > 0)[:, None], n - 1.02 * (n * vv).sum(1)[:, None] * vv, n); n /= np.linalg.norm(n, axis=1, keepdims=True); cv = np.clip(-(n * vv).sum(1), 0, 1); r = vv + 2 * cv[:, None] * n; F0 = .04 * (1 - me[:, None]) + alb * me[:, None]; F = F0 + (np.maximum(1 - ru[:, None], F0) - F0) * (1 - cv[:, None]) ** 5; spec = hangar(r, ru) * F; dif = hangar(n, np.ones(len(n))) * alb * (1 - me[:, None]) * 1.5; C[m] = (dif + spec) * ao[:, None]
    I = np.full((H, L, 3), .35); I[ok] = C; I = np.clip(I * 1.25, 0, None); I = I * (2.51 * I + .03) / (I * (2.43 * I + .59) + .14); I = np.clip(I, 0, 1); I = np.where(I <= .0031308, I * 12.92, 1.055 * I ** (1 / 2.4) - .055); im = Image.fromarray((I * 255).astype(np.uint8))
    if nom: im.save(nom)
    return im
SIGNE = 1
def vue_video_pbr(S, im, boite, k=1.0, **kw):
    """meme cadre et meme objectif que l'image de la video (voir base.vue_video) ; S deja etire"""
    import base
    n = im[:3]; c = C9[n]; x0, y0, kz = base.ZZ[im] if im in base.ZZ else (0, 0, 1); R = np.array(c["R"]); C_ = np.array(c["C"]); f = c["f"]; k1 = c["k1"]; W, H = int((boite[2] - boite[0]) * k), int((boite[3] - boite[1]) * k); X, Y = np.meshgrid((np.arange(W) + .5) / k + boite[0], (np.arange(H) + .5) / k + boite[1]); u = (x0 + X / kz - c["cx"]) / f; v = (y0 + Y / kz - c["cy"]) / f; r = u * u + v * v; q = 1 - k1 * r; D = np.stack([u * q, v * q, np.ones_like(u)], -1); m = D[H // 2, W // 2]; a = m @ R; a /= np.linalg.norm(a); rr = np.cross(a, (0, 1., 0)); rr /= np.linalg.norm(rr); up = np.cross(rr, a); G = D @ R; p = G @ a; px, py = (G @ rr) / p, (G @ up) / p; g = max(abs(py).max(), abs(px).max() * H / W) * 1.02; HR = int(H * 1.6); WR = int(W * 1.6); A = np.asarray(rend_pbr(S, camera(C_ * IN, a, rr, g), WR, HR, **kw).filter(__import__("PIL.ImageFilter", fromlist=["x"]).GaussianBlur(.7))); i = np.clip(((1 - py / g) * HR / 2).astype(int), 0, HR - 1); j = np.clip(((px / g * HR + WR) / 2).astype(int), 0, WR - 1); return Image.fromarray(A[i, j])
def etire_pbr(S):
    R = etire(S)
    return R
