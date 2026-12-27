# -*- coding: utf-8 -*-
"""rendu.py : rendu plus proche du jeu que scene.rend : normales lissees, carte de relief, rugosite, metal, occlusion, etiquettes avec leur transparence, verres, ombre du soleil.
Modes de controle : zebre (rayures de reflet : un pli se voit tout de suite), facette (ecart entre la face et sa normale lissee), densite (pixels de texture par mm), dos (faces vues de dos), piece."""
import sys, os, subprocess, numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/pause_2412/retour_2512")
import scene, file_attente
from scene import regarde, camera, OUVERT, FERME, Modele, lin, P as PROJET, EXE
from PIL import Image, ImageDraw, ImageFont
D = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/exterieur/"; W = D + "travail/"; REF = "H:/TBM 980/TBM 960/TBM projet tempo/pause_2412/retour_2512/"; T = "H:/TBM 980/TBM 960/TBM projet tempo/"
scene.ICI = W
TOUT = ["FUSELAGE", "CAPOT", "HELICE", "AILE_GAUCHE", "AILE_DROITE", "TRAIN", "TRAIN_GAUCHE", "TRAIN_DROIT"]
_C = {}
def pyramide(u, livree, q):
    u = os.path.basename(u.replace("\\", "/")); k = (u, livree, q)
    if k not in _C:
        f = PROJET + "texture." + livree + "/" + u if livree else ""; f = f if f and os.path.exists(f) else PROJET + "texture/" + u
        if not os.path.exists(f): _C[k] = None; return None
        im = Image.open(f); im = im.convert("RGBA" if "ALBD" in u else "RGB"); n0 = im.size[0]
        if im.size[0] > q: im = im.resize((q, q * im.size[1] // im.size[0]), Image.BOX)
        L = [np.asarray(im)]
        while min(im.size) > 8: im = im.resize((im.size[0] // 2, im.size[1] // 2), Image.BOX); L.append(np.asarray(im))
        _C[k] = (L, n0)
    return _C[k]
FORCE_SOLEIL = 2.6          # 0 : lumiere du ciel seule ; c'est ainsi que les ombres cuites se voient comme dans le jeu, a l'ombre
class Scene:
    def __init__(self, modules=TOUT, temps=FERME, livree="RAYSTUDIO_N530VX", niveau=0, q=2048, saute=("IMMAT", "GPU_CABLE", "CABLE_PP"), dossier=None, garde=None):
        self.livree, self.q = livree, q; P_, N_, U_, M_, C_ = [], [], [], [], []; self.pieces = []
        for m in modules:
            d = Modele("%s/TBM960_%s_LOD%d.gltf" % (dossier or PROJET + "model", m, niveau)); j = d.j; WM = d.mondes(temps.get(m) or None)
            for n, (i, k), ma, X, I in d.morceaux(temps.get(m) or None):
                nm = ma.get("name", ""); ex = ma.get("extensions", {})
                if "COLLISION" in nm or "ZONE_DE_CLIC" in nm or "OCCULTEUR" in nm or "OCCULTEUR" in n or n.startswith(("TBM960_COL_", "TAB_ZONE")) or n.startswith(tuple(saute)) or "ASOBO_material_invisible" in ex: continue
                if garde and not garde(m, n, nm): continue
                p = j["meshes"][d.N[i]["mesh"]]["primitives"][k]; at = p["attributes"]; no = d.lit(at["NORMAL"]).astype(float) if "NORMAL" in at else None
                if no is None: g = np.cross(X[I][:, 1] - X[I][:, 0], X[I][:, 2] - X[I][:, 0]); NO = np.repeat(g[:, None], 3, 1)
                elif "skin" in d.N[i]: NO = no[I]
                else: NO = (no @ np.linalg.inv(WM[i][:3, :3]))[I]
                NO = NO / (np.linalg.norm(NO, axis=2, keepdims=True) + 1e-20); uv = np.zeros((len(X), 2))
                if "TEXCOORD_0" in at:
                    a = j["accessors"][at["TEXCOORD_0"]]; v = j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); ct = {5126: np.float32, 5123: np.uint16}[a["componentType"]]; z = np.frombuffer(d.b, ct, a["count"] * 2, o).reshape(-1, 2); uv = (z.view(np.float16) if ct is np.uint16 and not a.get("normalized") else z / 65535. if ct is np.uint16 else z).astype(float)
                def tx(t):
                    if not t: return None
                    x = j["textures"][t["index"]]; s = x.get("source"); s = next(iter(x["extensions"].values()))["source"] if s is None else s; return j["images"][s]["uri"]
                b = ma.get("pbrMetallicRoughness", {}); dec = "ASOBO_material_geometry_decal" in ex; cat = 1 if dec else 2 if ma.get("alphaMode") == "BLEND" else 0
                self.pieces.append(dict(module=m, noeud=n, mat=nm, alb=tx(b.get("baseColorTexture")), comp=tx(b.get("metallicRoughnessTexture")), norm=tx(ma.get("normalTexture")), fac=np.array(b.get("baseColorFactor", (1, 1, 1, 1)), float), me=b.get("metallicFactor", 1), ru=b.get("roughnessFactor", 1), deux=ma.get("doubleSided", False), masque=ma.get("alphaMode") == "MASK", cat=cat, deb=sum(map(len, P_)), n=len(I), prim=(i, k)))
                P_.append(X[I]); N_.append(NO); U_.append(uv[I]); M_.append(np.full(len(I), len(self.pieces) - 1)); C_.append(np.full(len(I), cat, np.uint8))
        self.P, self.N, self.U, self.M, self.C = map(np.concatenate, (P_, N_, U_, M_, C_)); e1, e2 = self.P[:, 1] - self.P[:, 0], self.P[:, 2] - self.P[:, 0]; g = np.cross(e1, e2); l = np.linalg.norm(g, axis=1); self.A = l / 2; self.G = g / (l[:, None] + 1e-20)
        d1, d2 = self.U[:, 1] - self.U[:, 0], self.U[:, 2] - self.U[:, 0]; det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; self.det = det; r = 1 / np.where(np.abs(det) < 1e-14, 1e-14, det); self.TA = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) * r[:, None]; self.TB = (e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) * r[:, None]; self.dens = np.sqrt(np.abs(det) / 2 / np.maximum(self.A, 1e-14))
    def lance(self, g, K, L, H, deux=None):
        tri = self.P[g]; ids = np.flatnonzero(g); t = W + "tmp_r_%d" % os.getpid(); open(t + ".tri", "wb").write(np.int32(len(tri)).tobytes() + tri.reshape(-1, 9).astype(np.float32).tobytes()); f = np.array([p["deux"] for p in self.pieces], np.uint8)[self.M[g]]; f = np.ones(len(tri), np.uint8) if deux else f; f.tofile(t + ".drap"); open(t + ".cam", "wb").write(np.int32(1).tobytes() + K.astype(np.float32).tobytes())
        place = file_attente.prend("rayon", 2, 300)
        try: p = subprocess.run([EXE, "image", t + ".tri", t + ".drap", t + ".im", t + ".cam", "%dx%d" % (L, H), "3", "0"], capture_output=True, text=True, encoding="cp850", creationflags=0x4000); assert p.returncode == 0, p.stderr + p.stdout; X = np.fromfile(t + ".im", np.float32).reshape(H, L, 4).copy()
        finally:
            file_attente.rend(place)
            for e in (".tri", ".drap", ".cam", ".im"):
                if os.path.exists(t + e): os.remove(t + e)
        I = X[..., 0].astype(int); I = np.where(I >= 0, ids[np.maximum(I, 0)], -1); return I, X[..., 1], X[..., 2], X[..., 3]
    def lit_tex(self, u, uv, lod, q):
        p = pyramide(u, self.livree, q)
        if p is None: return None
        L, n0 = p; k = np.clip(np.round(lod + np.log2(L[0].shape[0])).astype(int), 0, len(L) - 1); r = np.zeros((len(uv), L[0].shape[2]), float)
        for i in np.unique(k):
            g = k == i; im = L[i]; h, w = im.shape[:2]; x, y = (uv[g, 0] % 1) * w - .5, (uv[g, 1] % 1) * h - .5; x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = (x - x0)[:, None], (y - y0)[:, None]; f = lambda a, b: im[(y0 + b) % h, (x0 + a) % w].astype(float); r[g] = (f(0, 0) * (1 - fx) + f(1, 0) * fx) * (1 - fy) + (f(0, 1) * (1 - fx) + f(1, 1) * fx) * fy
        return r / 255.
    def ombre_du_soleil(self, so, n=2600):
        k = tuple(np.round(so, 4))
        if k not in self.__dict__.setdefault('_om', {}): self._om[k] = self._ombre(so, n)
        return self._om[k]
    def _ombre(self, so, n):
        g = (self.C == 0); c = (self.P.reshape(-1, 3).min(0) + self.P.reshape(-1, 3).max(0)) / 2; R = np.linalg.norm(self.P.reshape(-1, 3) - c, axis=1).max(); o = c + so * 150; K = regarde(tuple(o), tuple(c), R / 150); return K, self.lance(g, K, n, n)[3], n
ENV = dict(zenith=np.array([.10, .22, .50]), horizon=np.array([.62, .74, .88]), sol=np.array([.17, .155, .15]), sol_h=np.array([.30, .29, .29]))
def ciel(R, ru):
    y = R[:, 1:2]; h = np.clip(y, 0, 1); c = ENV["horizon"] * (1 - h) ** 3 + ENV["zenith"] * (1 - (1 - h) ** 3); s = ENV["sol_h"] * (1 + np.clip(y, -1, 0)) ** 6 + ENV["sol"] * (1 - (1 + np.clip(y, -1, 0)) ** 6); w = .02 + .45 * ru[:, None]; t = np.clip(y / w * .5 + .5, 0, 1); t = t * t * (3 - 2 * t); return s * (1 - t) + c * t
def rend(S, K, L=1200, H=700, fichier=None, soleil=(.6, .7, .3), mode="jeu", verres=True, ombres=False, relief=True, ss=1, fond=None, q=None, expo=1., choix=None, etiquettes=True):
    if ss > 1:
        im, Q, Z = rend(S, K, L * ss, H * ss, None, soleil, mode, verres, ombres, relief, 1, fond, q, expo, choix, etiquettes); im = im.resize((L, H), Image.BOX)
        if fichier: im.save(fichier)
        return im, Q[::ss, ::ss], Z[::ss, ::ss]
    q = q or S.q; so = np.array(soleil, float); so /= np.linalg.norm(so); K = np.asarray(K, float); o, a, r, tg = K[:3], K[3:6], K[6:9], K[9]; h = np.cross(r, a); yy, xx = np.mgrid[0:H, 0:L]; V = a + r * (((xx + .5) / L * 2 - 1) * tg * L / H)[..., None] + h * ((1 - (yy + .5) / H * 2) * tg)[..., None]; V /= np.linalg.norm(V, axis=2, keepdims=True); pix = 2 * tg / H
    om = S.ombre_du_soleil(so) if ombres else None
    base = np.ones(len(S.M), bool) if choix is None else choix
    def couche(cat, deux=None):
        I, u, v, Z = S.lance(base & (S.C == cat), K, L, H, deux); ok = I >= 0; t = I[ok]; w = np.c_[1 - u[ok] - v[ok], u[ok], v[ok]]; Vo = V[ok]; n = np.einsum("pk,pkc->pc", w, S.N[t]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-20; g = S.G[t]; der = (g * Vo).sum(1) > 0; uv = np.einsum("pk,pkc->pc", w, S.U[t]); m = S.M[t]; z = Z[ok]; cosv = np.clip(np.abs((g * Vo).sum(1)), .05, 1); al = np.ones(len(t)); C = np.zeros((len(t), 3))
        if mode == "piece": pal = np.random.default_rng(3).uniform(.15, .95, (len(S.pieces), 3)); C = pal[m] * (.45 + .55 * np.clip(-(n * Vo).sum(1), 0, 1))[:, None]; C[der] = (.8, 0, .5); return ok, C, al, I, Z
        if mode == "densite":
            dn = np.zeros(len(t))
            for k in np.unique(m):
                p = S.pieces[k]; y = pyramide(p["alb"], S.livree, q) if p["alb"] else None; dn[m == k] = S.dens[t[m == k]] * (y[1] if y else 0) / 1000
            e = np.clip((np.log2(np.maximum(dn, .05)) + 3) / 6, 0, 1); C = np.stack([np.clip(1.5 - np.abs(4 * e - q0), 0, 1) for q0 in (1, 2, 3)], 1); C *= (.4 + .6 * np.clip(-(n * Vo).sum(1), 0, 1))[:, None]; return ok, C, al, I, Z
        lod = np.log2(np.maximum(S.dens[t], 1e-9) * z * pix / cosv ** .5); lod = -lod   # niveau tel que 1 pixel d'ecran = 1 texel : taille voulue de l'image = 1 / (densite uv * pas)
        alb, ao, ru, me = np.ones((len(t), 3)), np.ones(len(t)), np.ones(len(t)), np.zeros(len(t)); nn = n.copy()
        for k in np.unique(m):
            e = m == k; p = S.pieces[k]; alb[e] = p["fac"][:3]; al[e] = p["fac"][3] if cat else 1; ru[e] = p["ru"]; me[e] = p["me"]
            sel = lambda im_, e=e: -np.round(np.log2(im_.shape[0]) - np.clip(lod[e], 3, 12))
            if p["alb"]:
                y = pyr(S, p["alb"], uv[e], lod[e], q)
                if y is not None:
                    alb[e] = lin(y[:, :3]) * p["fac"][:3]
                    if cat: al[e] = y[:, 3] * p["fac"][3]
            if p["comp"]:
                y = pyr(S, p["comp"], uv[e], lod[e], q)
                if y is not None: ao[e], ru[e], me[e] = y[:, 0], y[:, 1] * p["ru"], y[:, 2] * p["me"]
            if p["norm"] and relief:
                y = pyr(S, p["norm"], uv[e], lod[e], q)
                if y is not None:
                    y = y * 2 - 1; x_, y_ = y[:, 0:1], -y[:, 1:2]; z_ = np.sqrt(np.clip(1 - x_ ** 2 - y_ ** 2, 0, 1)); ta, tb = S.TA[t[e]], -S.TB[t[e]]; ne = n[e]; ta = ta - ne * (ta * ne).sum(1, keepdims=True); ta /= np.linalg.norm(ta, axis=1, keepdims=True) + 1e-20; tb = tb - ne * (tb * ne).sum(1, keepdims=True); tb -= ta * (tb * ta).sum(1, keepdims=True); tb /= np.linalg.norm(tb, axis=1, keepdims=True) + 1e-20; nn[e] = ta * x_ + tb * y_ + ne * z_
        nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-20; nn = np.where(der[:, None], -nn, nn); f = (nn * Vo).sum(1, keepdims=True); R = Vo - 2 * f * nn; nv = np.clip(-f[:, 0], .02, 1)
        if mode == "zebre":
            x = np.arctan2(R[:, 1], np.hypot(R[:, 0], R[:, 2])) * 14 + 6 * np.arctan2(R[:, 0], R[:, 2]) * 0; C = np.where((np.sin(x * 2 * np.pi / 1.6) > 0)[:, None], .9, .04) * np.ones(3); C[der] = (.8, 0, .5); return ok, C, al, I, Z
        if mode == "maille":
            J = np.full((H, L), -1); J[ok] = t; e = np.zeros((H, L), bool); e[:, 1:] |= J[:, 1:] != J[:, :-1]; e[1:] |= J[1:] != J[:-1]; b = .35 + .5 * np.clip(-(n * Vo).sum(1), 0, 1); C = np.repeat(b[:, None], 3, 1) * np.array([.75, .85, 1.]); C[e[ok]] = (.02, .02, .05); return ok, C, al, I, Z
        if mode == "facette":
            e = np.degrees(np.arccos(np.clip((n * g).sum(1), -1, 1))); C = np.stack([np.clip(e / 20, 0, 1), np.clip(1 - np.abs(e - 8) / 8, 0, 1) * .7, np.clip(1 - e / 6, 0, 1) * .5], 1); return ok, C, al, I, Z
        ru = np.clip(ru, .045, 1); F0 = .04 * (1 - me[:, None]) + alb * me[:, None]; F = F0 + (np.maximum(1 - ru[:, None], F0) - F0) * (1 - nv[:, None]) ** 5; hh = so - Vo; hh /= np.linalg.norm(hh, axis=1, keepdims=True); nl = np.clip(nn @ so, 0, 1); nh = np.clip((nn * hh).sum(1), 0, 1); a2 = ru ** 4; dg = a2 / (np.pi * (nh ** 2 * (a2 - 1) + 1) ** 2 + 1e-9); vis = .25 / (nv * nl * .9 + .1 * (nv + nl) / 2 + .02); sp = np.minimum(dg * np.minimum(vis, 3), 60)
        sh = np.ones(len(t))
        if om is not None:
            KS, ZS, ns = om; pt = o + Vo * z[:, None] + n * .004; dd = pt - KS[:3]; za = dd @ KS[3:6]; hs = np.cross(KS[6:9], KS[3:6]); x = (dd @ KS[6:9]) / za / KS[9]; y = (dd @ hs) / za / KS[9]; ix, iy = ((x + 1) / 2 * ns).astype(int).clip(1, ns - 2), ((1 - y) / 2 * ns).astype(int).clip(1, ns - 2); dist = np.linalg.norm(dd, axis=1); sh = np.mean([(ZS[iy + b, ix + c] <= 0) | (ZS[iy + b, ix + c] > dist - .02) for b in (-1, 0, 1) for c in (-1, 0, 1)], 0)
        am = ciel(nn, np.ones(len(t))) * .9; C = alb * (1 - me[:, None]) * (am * ao[:, None] + FORCE_SOLEIL * (nl * sh)[:, None] * np.array([1., .95, .87])) + F * ciel(R, ru) * (.35 + .65 * ao[:, None]) + F * (FORCE_SOLEIL * nl * sh * sp)[:, None]; C[der & (cat == 0)] = (.9, 0, .55)
        if cat == 2: C = F * ciel(R, ru) + F * np.minimum(FORCE_SOLEIL * nl * sh * sp, 8)[:, None] + alb * am * al[:, None] * .5; al = np.clip(F[:, 0] + al, 0, 1)
        return ok, C, al, I, Z
    ok, C, al, I, Z = couche(0, True if mode in ("dos", "piece") else None) if mode != "dos" else (lambda m: couche(0, True))(0)
    F = np.tile(np.array(fond, float), (H, L, 1)) if fond is not None else ciel(V.reshape(-1, 3), np.full(H * L, .02)).reshape(H, L, 3); im = F; im[ok] = C; Zb = np.where(ok, Z, 1e9)
    if mode in ("jeu", "dos"):
        if etiquettes and (S.C == 1).any():
            ok1, C1, a1, I1, Z1 = couche(1); vu = np.zeros((H, L)); vu[ok1] = a1; vu = np.where(ok1 & (Z1 < Zb + 5e-4), vu, 0)[..., None]; c1 = np.zeros((H, L, 3)); c1[ok1] = C1; im = im * (1 - vu) + c1 * vu
        if verres and (S.C == 2).any():
            ok2, C2, a2_, I2, Z2 = couche(2); vu = np.zeros((H, L)); vu[ok2] = a2_; vu = np.where(ok2 & (Z2 < Zb), vu, 0)[..., None]; c2 = np.zeros((H, L, 3)); c2[ok2] = C2; im = np.where(ok2[..., None] & (Z2 < Zb)[..., None], im * (1 - vu) + c2, im)
    im = im * expo; im = im * (1 + im / 2.2) / (1 + im); im = np.clip(im, 0, 1) ** (1 / 2.2); out = Image.fromarray((im * 255).astype(np.uint8)); Q = np.where(I >= 0, S.M[np.maximum(I, 0)], -1)
    if fichier: out.save(fichier)
    S.der_I = I; return out, Q, Z
def pyr(S, u, uv, lod, q):
    p = pyramide(u, S.livree, q)
    if p is None: return None
    L, n0 = p; tail = np.array([x.shape[0] for x in L]); k = np.clip(np.round(np.log2(L[0].shape[0]) - lod), 0, len(L) - 1).astype(int); r = np.zeros((len(uv), L[0].shape[2]), float)
    for i in np.unique(k):
        g = k == i; im = L[i]; h, w = im.shape[:2]; x, y = (uv[g, 0] % 1) * w - .5, (uv[g, 1] % 1) * h - .5; x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = (x - x0)[:, None], (y - y0)[:, None]; f = lambda a, b: im[(y0 + b) % h, (x0 + a) % w].astype(float); r[g] = (f(0, 0) * (1 - fx) + f(1, 0) * fx) * (1 - fy) + (f(0, 1) * (1 - fx) + f(1, 1) * fx) * fy
    return r / 255.
def noms(S, Q, seuil=.002, boite=None):
    q = Q if boite is None else Q[boite[1]:boite[3], boite[0]:boite[2]]; k, c = np.unique(q, return_counts=True)
    for i, n in sorted(zip(k, c), key=lambda e: -e[1]):
        if n > seuil * q.size: y, x = np.nonzero(q == i); print("  %6.2f %%  (%4d,%4d)  %s" % (100 * n / q.size, np.median(x), np.median(y), "CIEL" if i < 0 else "%s / %s [%s]" % (S.pieces[i]["module"], S.pieces[i]["noeud"], S.pieces[i]["mat"])))
def planche(ims, sortie, h=600, titres=None, col=None, ecart=6):
    ims = [Image.open(f).convert("RGB") if isinstance(f, str) else f.convert("RGB") for f in ims]; ims = [i.resize((max(1, round(i.size[0] * h / i.size[1])), h), Image.LANCZOS) for i in ims]
    if titres:
        fo = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 20); X = []
        for i, t in zip(ims, titres):
            i = i.copy(); d = ImageDraw.Draw(i); b = d.textbbox((8, 6), t, font=fo); d.rectangle((0, 0, b[2] + 8, b[3] + 6), fill=(0, 0, 0)); d.text((8, 6), t, font=fo, fill=(255, 255, 255)); X.append(i)
        ims = X
    col = col or len(ims); lig = [ims[i:i + col] for i in range(0, len(ims), col)]; w = max(sum(i.size[0] for i in l) + ecart * (len(l) - 1) for l in lig); o = Image.new("RGB", (w, len(lig) * h + ecart * (len(lig) - 1)), (255, 255, 255)); y = 0
    for l in lig:
        x = 0
        for i in l: o.paste(i, (x, y)); x += i.size[0] + ecart
        y += h + ecart
    if o.size[0] > 1900: o = o.resize((1900, round(o.size[1] * 1900 / o.size[0])), Image.LANCZOS)
    o.save(sortie); return o
