# -*- coding: utf-8 -*-
"""Rendu des portes, plus proche du jeu que retour_2512/scene.py : faces vues de dos retirees avant le tir (comme le jeu), normales lissees, cartes de relief (DirectX), occlusion, rugosite, metal, transparence des etiquettes et des glaces.
Textures lues en pleine definition. Memes fichiers, meme file d'attente que scene.py ; les fichiers provisoires vont dans ce dossier."""
import sys, os, numpy as np
sys.dont_write_bytecode = True
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; ICI = T + "refonte/portes/"
sys.path.insert(0, T + "pause_2412/retour_2512")
import scene
scene.ICI = ICI
from scene import Modele, OUVERT, lance, lin, P
from PIL import Image, ImageDraw
LIVREE = "RAYSTUDIO_N530VX"
_T = {}


def tex(u, livree=LIVREE, sur=True):
    """texture entiere en uint8, livree d'abord ; None si absente."""
    if not u: return None
    u = os.path.basename(u.replace("\\", "/")); c = (u, livree)
    if c not in _T:
        f = P + "texture." + livree + "/" + u if livree else ""; f = f if f and os.path.exists(f) else P + "texture/" + u; _T[c] = None
        if os.path.exists(f):
            im = Image.open(f); im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB"); _T[c] = np.asarray(im)
    return _T[c]


def lis(im, uv, lineaire=False):
    """lecture bilineaire, valeurs 0..1 ; lineaire : passe le sRGB en lineaire avant de melanger."""
    h, w = im.shape[:2]; x = (uv[:, 0] % 1) * w - .5; y = (uv[:, 1] % 1) * h - .5; i, j = np.floor(x).astype(int), np.floor(y).astype(int); a, b = (x - i)[:, None], (y - j)[:, None]
    f = (lambda q: np.c_[lin(q[:, :3] / 255.), q[:, 3:] / 255.]) if lineaire else (lambda q: q / 255.)
    g = lambda jj, ii: f(im[jj % h, ii % w].astype(float))
    return (g(j, i) * (1 - a) + g(j, i + 1) * a) * (1 - b) + (g(j + 1, i) * (1 - a) + g(j + 1, i + 1) * a) * b


def charge(modules, temps=OUVERT, garde=None, saute=("IMMAT", "GPU_CABLE", "CABLE_PP"), niveau=0, livree=LIVREE):
    """liste de morceaux : V, N (n,3,3), UV (n,3,2), matiere et textures. garde : fonction (noeud, matiere, V) -> masque des triangles a garder, ou None."""
    L = []
    for m in modules:
        d = Modele("%s/TBM960_%s_LOD%d.gltf" % (P + "model", m, niveau)); j = d.j; W = d.mondes(temps.get(m) or None)
        for n, (i, k), ma, X, I in d.morceaux(temps.get(m) or None):
            nm = ma.get("name", ""); ex = ma.get("extensions", {}); dec = "ASOBO_material_geometry_decal" in ex; mode = ma.get("alphaMode", "OPAQUE")
            if "COLLISION" in nm or "ZONE_DE_CLIC" in nm or "OCCULTEUR" in nm or "OCCULTEUR" in n or n.startswith(("TBM960_COL_", "TAB_ZONE")) or n.startswith(tuple(saute)): continue
            p = j["meshes"][d.N[i]["mesh"]]["primitives"][k]; V = X[I]; g = garde(n, nm, V) if garde else None
            if g is not None and not g.any(): continue
            N = None
            if "NORMAL" in p["attributes"] and "skin" not in d.N[i]:
                R = np.linalg.inv(W[i][:3, :3]).T; N = d.lit(p["attributes"]["NORMAL"]).astype(float) @ R.T; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12; N = N[I]
            uv = d.lit(p["attributes"]["TEXCOORD_0"]).astype(float)[I] if "TEXCOORD_0" in p["attributes"] else np.zeros((len(I), 3, 2))
            def nomtex(b):
                t = (b or {}).get("index")
                if t is None: return None
                tx = j["textures"][t]; s = tx.get("source"); s = next(iter(tx["extensions"].values()))["source"] if s is None else s; return j["images"][s]["uri"]
            b = ma.get("pbrMetallicRoughness", {})
            if g is not None: V, uv = V[g], uv[g]; N = None if N is None else N[g]
            L.append(dict(module=m, noeud=n, mat=nm, V=V, N=N, UV=uv, albd=nomtex(b.get("baseColorTexture")), comp=nomtex(b.get("metallicRoughnessTexture")), norm=nomtex(ma.get("normalTexture")), fac=np.array(b.get("baseColorFactor", (1, 1, 1, 1)), float),
                          rug=b.get("roughnessFactor", 1.), met=b.get("metallicFactor", 1.), dec=dec, trou=mode == "MASK", deux=ma.get("doubleSided", False), verre=mode == "BLEND" and not dec, livree=livree))
    return L


def camera(o, a, haut=(0, 1., 0), champ=.4):
    """oeil o, axe a, direction qui doit monter dans l'image, tangente du demi-champ vertical."""
    a = np.array(a, float); a /= np.linalg.norm(a); r = np.cross(a, np.array(haut, float)); r /= np.linalg.norm(r); return np.r_[np.array(o, float), a, r, champ].astype(np.float32)


def vers(o, v, haut=(0, 1., 0), champ=.4): return camera(o, np.array(v, float) - np.array(o, float), haut, champ)


def ciel_env(d, rug):
    """lumiere du decor dans la direction d : sol sombre, horizon clair, ciel ; brouillee quand la surface est mate."""
    y = d[:, 1]; k = .06 + .55 * rug; h = .5 * (1 + np.tanh(y / k)); sol, haut, hz = np.array([.20, .19, .175]), np.array([.40, .52, .72]), np.array([.80, .82, .84]); b = np.exp(-(y / (.18 + .6 * rug)) ** 2)[:, None] * (.75 - .45 * rug)[:, None]
    return (sol * (1 - h[:, None]) + haut * h[:, None]) * (1 - b) + hz * b


def _couche(S, K, L, H, nom):
    """tir de rayons sur les morceaux S, faces vues de dos retirees d'abord."""
    o = K[:3].astype(float); tri, pc, ou = [], [], []
    for k, s in enumerate(S):
        V = s["V"]; n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); g = ((o - V[:, 0]) * n).sum(1) > 0 if not s["deux"] else np.ones(len(V), bool); q = np.nonzero(g)[0]; tri.append(V[q]); pc.append(np.full(len(q), k)); ou.append(q)
    tri, pc, ou = np.concatenate(tri), np.concatenate(pc), np.concatenate(ou); X = lance(tri, K, L, H, nom); t = X[..., 0].astype(int); ok = t >= 0; T0 = t[ok]; return tri, pc, ou, X, ok, T0


def _peint(S, K, tri, pc, ou, X, ok, T0, soleil, force, mode):
    o = K[:3].astype(float); w = np.c_[1 - X[..., 1][ok] - X[..., 2][ok], X[..., 1][ok], X[..., 2][ok]]; pt = np.einsum("pk,pkc->pc", w, tri[T0]); vv = pt - o; vv /= np.linalg.norm(vv, axis=1, keepdims=True); C = np.zeros((len(T0), 3)); A = np.ones(len(T0)); p0 = pc[T0]; q0 = ou[T0]; so = np.array(soleil, float); so /= np.linalg.norm(so); NN = np.zeros((len(T0), 3))
    for k in np.unique(p0):
        g = np.nonzero(p0 == k)[0]; s = S[k]; q = q0[g]; V, UV = s["V"][q], s["UV"][q]; e1, e2 = V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]; nf = np.cross(e1, e2); nf /= np.linalg.norm(nf, axis=1, keepdims=True) + 1e-20
        n = nf if s["N"] is None or mode == "plat" else np.einsum("pk,pkc->pc", w[g], s["N"][q]); n = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12); uv = np.einsum("pk,pkc->pc", w[g], UV); dv = (n * vv[g]).sum(1) > 0; n = np.where((dv & s["deux"])[:, None], -n, n)
        al, co, no = tex(s["albd"], s["livree"]), tex(s["comp"], s["livree"]), tex(s["norm"], s["livree"]); c = np.tile(s["fac"][:3], (len(g), 1)); a = np.full(len(g), s["fac"][3]); ao = np.ones(len(g)); ru = np.full(len(g), float(s["rug"])); me = np.full(len(g), float(s["met"]))
        if al is not None:
            z = lis(al, uv, True); c = z[:, :3] * c; a = a * z[:, 3] if z.shape[1] > 3 else a
        if co is not None: z = lis(co, uv); ao, ru, me = z[:, 0], np.clip(z[:, 1] * ru, .04, 1), z[:, 2] * me
        elif s["comp"] is None and s["dec"]: me = me * 0
        if no is not None and mode == "relief":
            d1, d2 = UV[:, 1] - UV[:, 0], UV[:, 2] - UV[:, 0]; det = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; det = np.where(np.abs(det) < 1e-14, 1e-14, det)[:, None]; Tg = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) / det; Bg = (e2 * d1[:, :1] - e1 * d2[:, :1]) / det
            Tg = Tg - (Tg * n).sum(1, keepdims=True) * n; Tg /= np.linalg.norm(Tg, axis=1, keepdims=True) + 1e-20; Bg = Bg - (Bg * n).sum(1, keepdims=True) * n; Bg /= np.linalg.norm(Bg, axis=1, keepdims=True) + 1e-20; z = lis(no, uv)[:, :3] * 2 - 1; n = z[:, :1] * Tg + z[:, 1:2] * Bg + np.maximum(z[:, 2:], .05) * n; n /= np.linalg.norm(n, axis=1, keepdims=True)
        NN[g] = n; d = vv[g]; nv = np.clip(-(n * d).sum(1), .02, 1); r = d - 2 * (d * n).sum(1, keepdims=True) * n; f0 = .04 * (1 - me)[:, None] + c * me[:, None]; F = f0 + (np.maximum(1 - ru, 0)[:, None].clip(f0) - f0) * (1 - nv)[:, None] ** 5
        dif = ciel_env(n, np.ones(len(g))) * 1.05 * ao[:, None]; nl = np.clip(n @ so, 0, 1); hv = so - d; hv /= np.linalg.norm(hv, axis=1, keepdims=True); al2 = (ru ** 2).clip(.003) ** 2; nh = np.clip((n * hv).sum(1), 0, 1); D = al2 / (np.pi * (nh ** 2 * (al2 - 1) + 1) ** 2); spec = D * nl / (4 * np.maximum(nl * (1 - ru / 2) + ru / 2, .05) * np.maximum(nv * (1 - ru / 2) + ru / 2, .05))
        C[g] = c * (1 - me)[:, None] * (1 - F) * (dif + force * nl[:, None] * (.35 + .65 * ao[:, None])) + F * ciel_env(r, ru) * (.25 + .75 * ao[:, None]) + F * np.minimum(spec, 8)[:, None] * force * .25; A[g] = a
        if mode == "teinte": C[g] = c
        if mode == "occlusion": C[g] = ao[:, None]
    return C, A


def rend(S, K, L=1200, H=800, fichier=None, soleil=(.6, .7, .3), force=1.1, expo=1.0, mode="relief", sur=2, fond=(.62, .68, .74)):
    """image PIL, plus la carte des morceaux vus (indices dans S). mode : relief (comme en jeu), lisse (sans carte de relief), plat (par facette), teinte (couleur seule), occlusion, faux (une couleur par morceau). sur : echantillonnage."""
    l, h = L * sur, H * sur; op = [k for k, s in enumerate(S) if not (s["dec"] or s["verre"])]; tr = [k for k, s in enumerate(S) if s["dec"] or s["verre"]]; I = np.tile(lin(np.array(fond, float)), (h, l, 1)); Q = np.full((h, l), -1)
    R = _couche([S[k] for k in op], K, l, h, "o"); ok, T0 = R[4], R[5]; Z = np.where(ok, R[3][..., 3], 1e9)
    if mode == "faux": pal = np.random.default_rng(3).uniform(.12, .95, (len(S), 3)); C = pal[np.array(op)[R[1][T0]]]; I[ok] = C
    else: C, A = _peint([S[k] for k in op], K, *R, soleil, force, mode); I[ok] = C
    Q[ok] = np.array(op)[R[1][T0]]
    if tr and mode not in ("occlusion",):
        R = _couche([S[k] for k in op + tr], K, l, h, "t"); ok, T0 = R[4], R[5]; p = R[1][T0]; de = p >= len(op); m = np.zeros_like(ok); m[ok] = de
        if m.any():
            X2 = R[3].copy(); s2 = [S[k] for k in op + tr]
            if mode == "faux": I[m] = pal[np.array(op + tr)[p[de]]]
            else: C, A = _peint(s2, K, R[0], R[1], R[2], X2, m, T0[de], soleil, force, mode); I[m] = I[m] * (1 - A[:, None]) + C * A[:, None]
            Q[m] = np.array(op + tr)[p[de]]
    I = I * expo; I = I / (1 + np.maximum(I - .8, 0)) if mode in ("relief", "lisse", "plat") else I; I = np.clip(I, 0, 1)
    if sur > 1: I = I.reshape(H, sur, L, sur, 3).mean((1, 3))
    im = Image.fromarray((np.where(I <= .0031308, I * 12.92, 1.055 * np.maximum(I, 1e-9) ** (1 / 2.4) - .055) * 255).round().astype(np.uint8)); Q = Q[::sur, ::sur]
    if fichier: im.save(fichier)
    return im, Q


def noms(S, Q, seuil=.002):
    k, c = np.unique(Q, return_counts=True)
    for i, n in sorted(zip(k, c), key=lambda e: -e[1]):
        if n > seuil * Q.size: y, x = np.nonzero(Q == i); print("  %6.2f %%  (%4d,%4d)  %s" % (100 * n / Q.size, np.median(x), np.median(y), "CIEL" if i < 0 else "%s / %s [%s]" % (S[i]["module"], S[i]["noeud"], S[i]["mat"])))


def cote(gauche, droite, fichier, titres=("", ""), haut=None):
    """met deux images cote a cote a la meme hauteur : nous a gauche, reference a droite."""
    g, d = [Image.open(q).convert("RGB") if isinstance(q, str) else q.convert("RGB") for q in (gauche, droite)]; h = haut or min(g.size[1], d.size[1]); r = [q.resize((round(q.size[0] * h / q.size[1]), h), Image.LANCZOS) for q in (g, d)]; im = Image.new("RGB", (r[0].size[0] + r[1].size[0] + 8, h + 26), (20, 20, 20)); im.paste(r[0], (0, 26)); im.paste(r[1], (r[0].size[0] + 8, 26)); D = ImageDraw.Draw(im)
    for x, t in ((8, titres[0]), (r[0].size[0] + 16, titres[1])): D.text((x, 7), t, fill=(240, 240, 240))
    im.save(fichier); return im


def projette(K, X, L, H):
    """points (n, 3) -> pixels (x, y)."""
    o, a, r, c = K[:3].astype(float), K[3:6].astype(float), K[6:9].astype(float), float(K[9]); u = np.cross(r, a); d = np.asarray(X, float) - o; z = d @ a; return np.stack([L / 2 + (d @ r) / z / c * H / 2, H / 2 - (d @ u) / z / c * H / 2], 1)
