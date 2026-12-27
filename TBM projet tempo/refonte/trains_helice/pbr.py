# -*- coding: utf-8 -*-
"""Rendu plus proche du jeu : couleur, relief (NORM), occlusion / rugosite / metal (COMP), normales lisses du modele, ombre du soleil, ciel et sol refletes, etiquettes a leur vraie transparence.
from pbr import * ; S = charge_pbr(["TRAIN"], {"TRAIN": {"TRAIN_AVANT": 6.67}}) ; rp(S, regarde(o, v, champ), 1200, 950, MOI + "x.png", soleil=(...))"""
from outils_rendu import *
from gltf_np import Modele, trs
AXE = trs((-.0057153, -.0019062, -.0001663), (.00872355, -.02617595, .00022843, .99961926))      # noeud TBM960_AXE_HELICE
_C = {}
def tex(u, livree="RAYSTUDIO_N530VX", q=4096):
    u = os.path.basename(u.replace("\\", "/"))
    if u not in _C:
        f = P + "texture." + livree + "/" + u; f = f if os.path.exists(f) else P + "texture/" + u; r = None
        if os.path.exists(f): im = Image.open(f).convert("RGBA"); r = np.asarray(im)
        _C[u] = r
    return _C[u]
def _uri(j, d):
    if not d: return None
    tx = j["textures"][d["index"]]; s = tx.get("source"); s = next(iter(tx["extensions"].values()))["source"] if s is None else s; return j["images"][s]["uri"]
def _uv(d, p, n):
    if "TEXCOORD_0" not in p["attributes"]: return np.zeros((n, 2))
    j = d.j; a = j["accessors"][p["attributes"]["TEXCOORD_0"]]; v = j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); ct = {5126: np.float32, 5123: np.uint16, 5131: np.float16, 5122: np.int16}[a["componentType"]]; q = np.frombuffer(d.b, ct, a["count"] * 2, o).reshape(-1, 2); return (q.view(np.float16) if ct is np.uint16 and not a.get("normalized") else q / 65535. if ct is np.uint16 else q).astype(float)
def charge_pbr(modules, temps=None, sauf=("ROUE_FLOUE", "PROP_ROTATION_MESH", "CONE_OMBRE"), axe=True, tour=0., livree="RAYSTUDIO_N530VX", niveau=0):
    R = []; temps = temps or {}
    for m in modules:
        d = Modele("%s/TBM960_%s_LOD%d.gltf" % (P + "model", m, niveau)); j = d.j; W = d.mondes(temps.get(m) or None); a = np.radians(tour); B = np.eye(4)
        if m == "HELICE" and axe: Z = np.eye(4); Z[:2, :2] = [[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]; B = AXE @ Z
        for i, n in enumerate(d.N):
            if "mesh" not in n or n["name"] in sauf or n["name"].startswith(EXCLUS) or n["name"].startswith(("TBM960_COL_", "TAB_ZONE")) or "OCCULTEUR" in n["name"]: continue
            for p in j["meshes"][n["mesh"]]["primitives"]:
                ma = j["materials"][p["material"]]; nm = ma.get("name", ""); dec = "ASOBO_material_geometry_decal" in ma.get("extensions", {})
                if "COLLISION" in nm or "CLIC" in nm or "OCCULTEUR" in nm: continue
                verre = ma.get("alphaMode") == "BLEND" and not dec
                if verre: continue
                X0 = d.lit(p["attributes"]["POSITION"]).astype(float); N0 = d.lit(p["attributes"]["NORMAL"]).astype(float) if "NORMAL" in p["attributes"] else None; I = d.lit(p["indices"]).astype(np.int64).reshape(-1, 3)
                if N0 is not None: N0 = N0[:, :3]; N0 = N0 / (np.linalg.norm(N0, axis=1, keepdims=True) + 1e-12)
                if "skin" in n:
                    s = j["skins"][n["skin"]]; Bi = d.lit(s["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); J = np.stack([W[q] @ b for q, b in zip(s["joints"], Bi)]); jo, w = d.lit(p["attributes"]["JOINTS_0"]), d.lit(p["attributes"]["WEIGHTS_0"]).astype(float); M = np.einsum("vj,vjab->vab", w / w.sum(1, keepdims=True), J[jo])
                    X = np.einsum("vab,vb->va", M, np.c_[X0, np.ones(len(X0))])[:, :3]; N = None if N0 is None else np.einsum("vab,vb->va", M[:, :3, :3], N0)
                else: X = X0 @ W[i][:3, :3].T + W[i][:3, 3]; N = None if N0 is None else N0 @ np.linalg.inv(W[i][:3, :3])
                X = X @ B[:3, :3].T + B[:3, 3]; N = None if N is None else N @ B[:3, :3].T; uv = _uv(d, p, len(X)); b = ma.get("pbrMetallicRoughness", {})
                R.append(dict(module=m, noeud=n["name"], mat=nm, V=X[I], N=None if N is None else N[I], UV=uv[I], alb=_uri(j, b.get("baseColorTexture")), comp=_uri(j, b.get("metallicRoughnessTexture")), norm=_uri(j, ma.get("normalTexture")), fac=np.array(b.get("baseColorFactor", (1, 1, 1, 1)), float), fm=b.get("metallicFactor", 1.), fr=b.get("roughnessFactor", 1.), dec=dec, trou=ma.get("alphaMode") == "MASK", deux=ma.get("doubleSided", False), livree=livree,
                              dx=ma.get("extensions", {}).get("ASOBO_normal_map_convention", {}).get("tangent_space_convention", "DirectX" if "ASOBO_normal_map_convention" in j.get("extensionsUsed", []) else "OpenGL")))
    return R
def _ech(u, uv, livree, defaut):
    t = tex(u, livree) if u else None
    if t is None: return np.tile(np.array(defaut, float), (len(uv), 1))
    h, w = t.shape[:2]; x = (uv[:, 0] % 1) * w - .5; y = (uv[:, 1] % 1) * h - .5; x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = (x - x0)[:, None], (y - y0)[:, None]; g = lambda a, b: t[b % h, a % w].astype(float) / 255.
    return (g(x0, y0) * (1 - fx) + g(x0 + 1, y0) * fx) * (1 - fy) + (g(x0, y0 + 1) * (1 - fx) + g(x0 + 1, y0 + 1) * fx) * fy
def _env(d, r):
    """ciel clair au dessus, sol gris fonce en dessous ; horizon d'autant plus flou que la matiere est mate"""
    y = d[:, 1]; k = 1 / (1 + np.exp(-y / (.03 + .45 * r))); z = np.clip(y, 0, 1)[:, None]; ciel = np.array((.95, 1.0, 1.05)) * (1 - z) + np.array((.30, .48, .85)) * z; sol = np.array((.16, .155, .15)); return ciel * k[:, None] + sol * (1 - k[:, None])
def _touche(S, K, L, H):
    tri = np.concatenate([s["V"] for s in S]); X = lance(tri, K, L, H, "p"); t = X[..., 0].astype(int); ok = t >= 0; T0 = t[ok]; u, v = X[..., 1][ok], X[..., 2][ok]; w = np.c_[1 - u - v, u, v]; pc = np.concatenate([np.full(len(s["V"]), k) for k, s in enumerate(S)]); return ok, T0, w, tri, pc, np.cumsum([0] + [len(s["V"]) for s in S])
def _matiere(S, T0, w, tri, pc, deb, K):
    n = len(T0); A = np.zeros((n, 4)); C = np.ones((n, 3)); N = np.zeros((n, 3)); G = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); G /= np.linalg.norm(G, axis=1, keepdims=True) + 1e-20; pt = np.einsum("pk,pkc->pc", w, tri[T0]); p0 = pc[T0]
    for k in np.unique(p0):
        g = p0 == k; s = S[k]; q = T0[g] - deb[k]; uv = np.einsum("pk,pkc->pc", w[g], s["UV"][q]); a = _ech(s["alb"], uv, s["livree"], (1, 1, 1, 1)); A[g, :3] = lin(a[:, :3]) * s["fac"][:3]; A[g, 3] = a[:, 3] * s["fac"][3]; c = _ech(s["comp"], uv, s["livree"], (1, 1, 1, 1))[:, :3]; C[g] = c * (1, s["fr"], s["fm"])
        if s["comp"] is None: C[g] = (1, s["fr"], s["fm"])
        ng = G[T0[g]]; nl = np.einsum("pk,pkc->pc", w[g], s["N"][q]) if s["N"] is not None else ng; nl = nl / (np.linalg.norm(nl, axis=1, keepdims=True) + 1e-12); nl = np.where((nl * ng).sum(1, keepdims=True) < -.2, ng, nl)
        if s["norm"]:
            z = _ech(s["norm"], uv, s["livree"], (.5, .5, 1, 1))[:, :3] * 2 - 1; V, U = s["V"][q], s["UV"][q]; e1, e2 = V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]; d1, d2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; de = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; de = np.where(np.abs(de) < 1e-14, 1e-14, de)[:, None]; Pu = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) / de; Pv = (e2 * d1[:, :1] - e1 * d2[:, :1]) / de
            Pu = Pu - nl * (Pu * nl).sum(1, keepdims=True); Pu /= np.linalg.norm(Pu, axis=1, keepdims=True) + 1e-12; Pv = Pv - nl * (Pv * nl).sum(1, keepdims=True); Pv /= np.linalg.norm(Pv, axis=1, keepdims=True) + 1e-12; sg = 1. if s["dx"].lower().startswith("direct") else -1.; zz = np.sqrt(np.clip(1 - z[:, 0] ** 2 - z[:, 1] ** 2, 1e-4, 1)); nl = Pu * z[:, :1] + Pv * z[:, 1:2] * sg + nl * zz[:, None]; nl /= np.linalg.norm(nl, axis=1, keepdims=True) + 1e-12
        N[g] = nl
    return A, C, N, G[T0], pt, p0
def rp(S, K, L=1200, H=950, fichier=None, soleil=(.55, .75, .35), expo=1.05, ombre=True, quoi="image"):
    """quoi : image, ou 'comp' (R occlusion, V rugosite, B metal), 'alb', 'norm'"""
    D = [s for s in S if s["dec"]]; F = [s for s in S if not s["dec"]]; ok, T0, w, tri, pc, deb = _touche(F, K, L, H); A, C, N, G, pt, p0 = _matiere(F, T0, w, tri, pc, deb, K); o = K[:3]; Z = np.full((H, L), np.inf); Z[ok] = np.linalg.norm(pt - o, axis=1)
    if D:
        ok2, T2, w2, tri2, pc2, deb2 = _touche(D, K, L, H); A2, C2, N2, G2, pt2, p2 = _matiere(D, T2, w2, tri2, pc2, deb2, K); Z2 = np.linalg.norm(pt2 - o, axis=1); pos = np.full((H, L), -1); pos[ok] = np.arange(len(T0)); q = pos[ok2]; g = (q >= 0) & (Z2 < Z[ok2] + .004); al = A2[g, 3:4]; q = q[g]; A[q, :3] = A[q, :3] * (1 - al) + A2[g, :3] * al; C[q] = C[q] * (1 - al) + C2[g] * al
    if quoi == "comp": I = np.zeros((H, L, 3)); I[ok] = C; im = Image.fromarray((np.clip(I, 0, 1) * 255).astype(np.uint8))
    elif quoi == "alb": I = np.zeros((H, L, 3)); I[ok] = A[:, :3]; im = Image.fromarray((np.clip(I, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
    elif quoi == "norm": I = np.zeros((H, L, 3)); I[ok] = N * .5 + .5; im = Image.fromarray((np.clip(I, 0, 1) * 255).astype(np.uint8))
    else:
        vv = o - pt; vv /= np.linalg.norm(vv, axis=1, keepdims=True); so = np.array(soleil, float); so /= np.linalg.norm(so); N = np.where((N * vv).sum(1, keepdims=True) < 0.02, N + vv * (.02 - (N * vv).sum(1, keepdims=True)), N); N /= np.linalg.norm(N, axis=1, keepdims=True); lum = np.ones(len(T0))
        if ombre:
            c = np.median(pt, axis=0); R = 1.25 * np.percentile(np.linalg.norm(pt - c, axis=1), 97); Ks = regarde(c + so * 40, c, R / 40); n = 1800; oks, Ts, ws, tris, _, _ = _touche(F, Ks, n, n); ps = np.einsum("pk,pkc->pc", ws, tris[Ts]); Zs = np.full((n, n), np.inf); Zs[oks] = np.linalg.norm(ps - Ks[:3], axis=1); a, r = Ks[3:6].astype(float), Ks[6:9].astype(float); h = np.cross(r, a); v = pt + G * .002 - Ks[:3]; z = v @ a; x = (v @ r) / z / Ks[9]; y = (v @ h) / z / Ks[9]; ix = ((x + 1) / 2 * n).astype(int); iy = ((1 - y) / 2 * n).astype(int); g = (ix >= 0) & (ix < n) & (iy >= 0) & (iy < n); dd = np.linalg.norm(v, axis=1); lum[g] = 0
            for a1 in (-1, 0, 1):
                for a2 in (-1, 0, 1): lum[g] += (dd[g] < Zs[np.clip(iy[g] + a1, 0, n - 1), np.clip(ix[g] + a2, 0, n - 1)] + .004) / 9.
        ao, ru, me = C[:, 0:1], np.clip(C[:, 1:2], .05, 1), C[:, 2:3]; F0 = .04 * (1 - me) + A[:, :3] * me; dif = A[:, :3] * (1 - me); nv = np.clip((N * vv).sum(1, keepdims=True), 1e-3, 1); nl = np.clip(N @ so, 0, 1)[:, None] * lum[:, None]; hh = vv + so; hh /= np.linalg.norm(hh, axis=1, keepdims=True); nh = np.clip((N * hh).sum(1, keepdims=True), 0, 1); vh = np.clip((vv * hh).sum(1, keepdims=True), 0, 1); a2 = ru ** 4; Dg = a2 / (np.pi * (nh ** 2 * (a2 - 1) + 1) ** 2); k = (ru + 1) ** 2 / 8; Vg = 1 / (4 * (nv * (1 - k) + k) * (np.clip(N @ so, 0, 1)[:, None] * (1 - k) + k)); Fr = F0 + (1 - F0) * (1 - vh) ** 5
        amb = _env(N, np.ones(len(N))) * .55; ref = 2 * (N * vv).sum(1, keepdims=True) * N - vv; e = _env(ref, ru[:, 0]); r4 = ru * np.array((-1, -.0275, -.572, .022)) + np.array((1, .0425, 1.04, -.04)); a004 = np.minimum(r4[:, 0:1] ** 2, 2 ** (-9.28 * nv)) * r4[:, 0:1] + r4[:, 1:2]; ab = np.c_[-1.04 * a004 + r4[:, 2:3], 1.04 * a004 + r4[:, 3:4]]; so_ = np.clip((nv + ao) ** (2 ** (-16 * ru - 1)) - 1 + ao, 0, 1); col = dif * (amb * ao + 2.2 * nl) + e * (F0 * ab[:, :1] + ab[:, 1:]) * so_ + np.minimum(Dg * Vg * Fr, 8) * nl * 2.2 * np.pi * .8
        I = np.tile(np.array((.42, .62, .85), float), (H, L, 1)); col = col * expo * .62; col = col * (2.51 * col + .03) / (col * (2.43 * col + .59) + .14); I[ok] = np.clip(col, 0, 1); im = Image.fromarray((np.clip(I, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
    if fichier: im.save(fichier)
    Q = np.full((H, L), -1); Q[ok] = p0; mc = np.zeros((H, L, 3)); mc[ok] = C; ma = np.zeros((H, L, 3)); ma[ok] = A[:, :3]; return im, Q, mc, ma, F
def moyennes(Q, mc, ma, F, seuil=.004):
    """par morceau vu : occlusion, rugosite, metal, couleur sRGB (mediane)"""
    k, c = np.unique(Q[Q >= 0], return_counts=True)
    for i, n in sorted(zip(k, c), key=lambda e: -e[1]):
        if n > seuil * Q.size: g = Q == i; print("%5.1f %% %-34s occl %.2f rugo %.2f metal %.2f couleur %s" % (100 * n / Q.size, F[i]["noeud"][:34], *np.median(mc[g], 0), (np.clip(np.median(ma[g], 0), 0, 1) ** (1 / 2.2) * 255).astype(int)))
if __name__ == "__main__":
    S = charge_pbr(["HELICE", "CAPOT"], {"HELICE": {"PROPELLER_PITCH": .13}}); print({s["dx"] for s in S}, {(s["mat"], s["alb"], s["comp"], s["norm"]) for s in S if s["module"] == "HELICE"})
    K = regarde((1.25, .42, .72), (0, .03, .20), .245); im, Q, mc, ma, F = rp(S, K, 1200, 950, MOI + "p01_cone.png", soleil=(.5, .75, .2)); moyennes(Q, mc, ma, F); rp(S, K, 1200, 950, MOI + "travail/p01_cone_comp.png", quoi="comp")
