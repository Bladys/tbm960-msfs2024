# -*- coding: utf-8 -*-
"""Rendu de controle avec TOUTES les cartes (couleur, relief, ombre/rugosite/metal) et les normales lisses, ce que scene.py ne montre pas.
Eclairage simple et fixe : ciel bleu au-dessus, sol sombre dessous, une lumiere douce ; reflet selon la rugosite. Ce n'est pas le moteur du jeu : il sert a comparer a eclairage egal."""
import sys, os, json, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/pause_2412/retour_2512")
import scene
from scene import Modele, regarde, camera, lin, file_attente, Image
T = scene.T; MOI = T + "refonte/sieges_cabine/"; scene.ICI = MOI + "src/"; P = scene.P
_C = {}
def carte(uri, livree="RAYSTUDIO_N530VX"):
    u = os.path.basename(uri)
    if u not in _C:
        f = P + "texture." + livree + "/" + u; f = f if os.path.exists(f) else P + "texture/" + u; _C[u] = np.asarray(Image.open(f).convert("RGB")) if os.path.exists(f) else None
    return _C[u]
def charge(modules, temps=scene.OUVERT, garde=lambda n, m: True, dossier=None, niveau=0):
    L = []
    for m in modules:
        d = Modele("%s/TBM960_%s_LOD%d.gltf" % (dossier or P + "model", m, niveau)); j = d.j; W = d.mondes(temps.get(m) or None)
        def uri(t): tx = j["textures"][t]; s = tx.get("source"); s = next(iter(tx["extensions"].values()))["source"] if s is None else s; return j["images"][s]["uri"]
        for n, (i, k), ma, X, I in d.morceaux(temps.get(m) or None):
            nm = ma.get("name", ""); ex = ma.get("extensions", {}); dec = "ASOBO_material_geometry_decal" in ex
            if ma.get("alphaMode", "OPAQUE") == "BLEND" or dec or "COLLISION" in nm or "ZONE_DE_CLIC" in nm or "OCCULTEUR" in nm + n or n.startswith(("TBM960_COL_", "TAB_ZONE")) or not garde(n, nm): continue
            p = j["meshes"][d.N[i]["mesh"]]["primitives"][k]["attributes"]; uv = d.lit(p["TEXCOORD_0"]).astype(float) if "TEXCOORD_0" in p else np.zeros((len(X), 2)); N = d.lit(p["NORMAL"]).astype(float) @ (W[i][:3, :3] if "skin" not in d.N[i] else np.eye(3)).T
            b = ma.get("pbrMetallicRoughness", {}); g = lambda q: uri(q["index"]) if q else None
            L.append(dict(module=m, noeud=n, mat=nm, V=X[I], UV=uv[I], N=N[I], alb=g(b.get("baseColorTexture")), comp=g(b.get("metallicRoughnessTexture")), norm=g(ma.get("normalTexture")), dx=ex.get("ASOBO_normal_map_convention", {}), fac=np.array(b.get("baseColorFactor", (1, 1, 1, 1)), float)[:3], ru=b.get("roughnessFactor", 1.), me=b.get("metallicFactor", 1.), deux=ma.get("doubleSided", False)))
    return L
def bil(im, uv):
    h, w = im.shape[:2]; x = uv[:, 0] % 1 * w - .5; y = uv[:, 1] % 1 * h - .5; x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int); fx, fy = (x - x0)[:, None], (y - y0)[:, None]; g = lambda a, b: im[b % h, a % w].astype(np.float32)
    return ((g(x0, y0) * (1 - fx) + g(x0 + 1, y0) * fx) * (1 - fy) + (g(x0, y0 + 1) * (1 - fx) + g(x0 + 1, y0 + 1) * fx) * fy) / 255.
def norme(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-20)
SOL, HOR, CIEL = np.array((.05, .048, .045)), np.array((.34, .37, .40)), np.array((.62, .82, 1.15))
def env(d, flou=.35):
    """eclat du decor dans la direction d ; flou selon la rugosite"""
    y = d[..., 1:2]; a = np.clip(.5 + y / (2 * flou + .15), 0, 1); a = a * a * (3 - 2 * a); b = np.clip((y - .1) / .9, 0, 1); return SOL * (1 - a) + (HOR * (1 - b) + CIEL * b) * a
def rend(S, K, L=1200, H=840, fichier=None, x2=2, cle=(.75, .6, .45), force=.9, cartes=True, teinte=None, detail=None, ombre=1., expo=1., fond=(.03, .035, .045)):
    """teinte : fonction(piece, couleur lineaire) -> couleur ; detail : fonction(piece) -> None ou dict(norm, comp, uvscale, scale)"""
    L2, H2 = L * x2, H * x2; tri = np.concatenate([s["V"] for s in S]); pc = np.concatenate([np.full(len(s["V"]), k) for k, s in enumerate(S)]); deb = np.cumsum([0] + [len(s["V"]) for s in S])
    X = scene.lance(tri, K, L2, H2, "l"); t = X[..., 0].astype(int); ok = t >= 0; T0 = t[ok]; u, v = X[..., 1][ok], X[..., 2][ok]; w = np.c_[1 - u - v, u, v]; pt = np.einsum("pk,pkc->pc", w, tri[T0]); vue = norme(K[:3] - pt); p0 = pc[T0]
    R = np.zeros((len(T0), 3)); cl = norme(np.array(cle, float)); dos = np.zeros(len(T0), bool)
    for k in np.unique(p0):
        g = np.nonzero(p0 == k)[0]; s = S[k]; f = T0[g] - deb[k]; V3, U3 = s["V"][f], s["UV"][f]; uv = np.einsum("pk,pkc->pc", w[g], U3); N = norme(np.einsum("pk,pkc->pc", w[g], s["N"][f])); geo = norme(np.cross(V3[:, 1] - V3[:, 0], V3[:, 2] - V3[:, 0])); dos[g] = ((geo * vue[g]).sum(1) < 0) & (not s["deux"])
        c = s["fac"][None] * np.ones((len(g), 3)); ao, ru, me = np.ones(len(g)), np.full(len(g), s["ru"]), np.full(len(g), s["me"])
        if s["alb"] and carte(s["alb"]) is not None: c = lin(bil(carte(s["alb"]), uv)) * s["fac"]
        if cartes and s["comp"] and carte(s["comp"]) is not None: q = bil(carte(s["comp"]), uv); ao, ru, me = 1 - ombre * (1 - q[:, 0]), q[:, 1] * s["ru"], q[:, 2] * s["me"]
        elif not s["comp"] or not cartes: me = me * 0 if not s["comp"] and s["me"] == 1 else me; ru = np.maximum(ru, .5)
        c0 = c
        if teinte: c = teinte(s, c)
        if cartes and s["norm"] and carte(s["norm"]) is not None:
            m = bil(carte(s["norm"]), uv) * 2 - 1
            D = detail(s) if detail else None
            if D:
                gm = D["masque"](c0) if "masque" in D else np.ones(len(c0)); q = bil(D["norm"], uv * D["uvscale"]) * 2 - 1; m[:, :2] += D["scale"] * gm[:, None] * q[:, :2]
                if D.get("comp") is not None: q = bil(D["comp"], uv * D["uvscale"]) * 2 - 1; ao = np.clip(ao + gm * q[:, 0], 0, 1); ru = np.clip(ru + gm * q[:, 1], .02, 1)
            e1, e2 = V3[:, 1] - V3[:, 0], V3[:, 2] - V3[:, 0]; a, b = U3[:, 1] - U3[:, 0], U3[:, 2] - U3[:, 0]; de = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]; de = np.where(abs(de) < 1e-14, 1e-14, de)[:, None]; tu = (e1 * b[:, 1:2] - e2 * a[:, 1:2]) / de; tv = (e2 * a[:, 0:1] - e1 * b[:, 0:1]) / de
            tu = norme(tu - N * (tu * N).sum(1, keepdims=True)); tv = norme(tv - N * (tv * N).sum(1, keepdims=True)); N = norme(m[:, 0:1] * tu + m[:, 1:2] * tv + np.maximum(m[:, 2:3], .05) * N)      # vert vers le bas de l'image : convention DirectX
        vv = vue[g]; nv = np.clip((N * vv).sum(1), .02, 1); r = 2 * nv[:, None] * N - vv; F0 = .04 * (1 - me)[:, None] + c * me[:, None]
        # reflet du decor (approximation de Karis) + lumiere douce
        rr = ru; A = np.minimum((1 - rr) ** 2, 2 ** (-9.28 * nv)) * (1 - rr) + (-.0275 * rr + .0425); B = 1.04 * A + (-.572 * rr + 1.04 * -.04 + 1.04 * 0) * 0
        a004 = np.minimum((1 - rr) ** 2, 2 ** (-9.28 * nv)) * (1 - rr) + (-.0275 * rr + .0425); AB0 = -1.04 * a004 + (-.572 * rr + 1.04); AB1 = 1.04 * a004 + (.022 * rr - .04)
        sp = env(r, .08 + .5 * ru.mean()) * (F0 * AB0[:, None] + AB1[:, None])
        h = norme(vv + cl); nh = np.clip((N * h).sum(1), 0, 1); al = np.maximum(ru, .08) ** 2; Dg = al ** 2 / (np.pi * ((nh ** 2) * (al ** 2 - 1) + 1) ** 2); nl = np.clip((N * cl).sum(1), 0, 1); kv = (ru + 1) ** 2 / 8; G = 1 / ((nl * (1 - kv) + kv) * (nv * (1 - kv) + kv) * 4); vh = np.clip((vv * h).sum(1), 0, 1)
        dif = c * (1 - me)[:, None]; am = env(N, 1.) * .8
        R[g] = (dif * am + sp) * ao[:, None] + force * nl[:, None] * (np.array((1, .95, .86)) * (dif / np.pi * 1.6 + (F0 + (1 - F0) * ((1 - vh) ** 5)[:, None]) * (Dg * G)[:, None] * .8)) * (.35 + .65 * ao[:, None])
    I = np.tile(np.array(fond, float), (H2, L2, 1)); R[dos] = (.6, 0, .4); I[ok] = R * expo; I = I.reshape(H, x2, L, x2, 3).mean((1, 3)); I = I / (1 + I * .25); im = Image.fromarray((np.clip(I, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)); Q = np.full((H2, L2), -1); Q[ok] = p0
    if fichier: im.save(fichier)
    return im, Q, X
