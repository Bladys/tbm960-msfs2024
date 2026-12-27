# -*- coding: utf-8 -*-
"""peinture.py (sans Blender) : cuit les textures 4096 de CKP_SIEGES. Pour chaque ilot unique : forme basse et forme haute (relief.py) lues au meme point, normale haute dans le repere tangent de la basse, couleur, rugosite, metal.
python peinture.py [ilots...] ecrit travail/peint_*.npy ; compose.py ajoute l'occlusion et ecrit les PNG."""
import sys, os, json, math, time, zlib
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges/src")
import sans_blender
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter
from noyau import *
import relief as RL, rangement as RG
from relief import lin, bruit, doux
T = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges/travail/"; TX = 4096


class Cartes:
    """Les cartes en memoire : couleur, (occlusion fine, rugosite, metal), normale, et a demi-taille la position, la normale et le groupe pour l'occlusion."""

    def __init__(s): s.alb = np.zeros((TX, TX, 3), np.uint8); s.orm = np.zeros((TX, TX, 3), np.uint8); s.nor = np.zeros((TX, TX, 3), np.uint8); s.ok = np.zeros((TX, TX), bool); s.P = np.zeros((TX // 2, TX // 2, 3), np.float32); s.N = np.zeros((TX // 2, TX // 2, 3), np.int8); s.g = np.zeros((TX // 2, TX // 2), np.uint8); s.h = np.zeros((TX // 2, TX // 2), np.float16)

    def garde(s):
        for k in ("alb", "orm", "nor", "ok", "P", "N", "g", "h"): np.save(T + "peint_%s.npy" % k, getattr(s, k))


RNG = np.random.default_rng(4)
GROUPE = dict(assise=1, dossier=2, tete=3, bras=4, sangles=5, harnais=6, SIE_005_01=7, SIE_005_01_ASSISE=8, SIE_005_01_DOSSIER=9, SIE_006_01=4, SIE_013_01=11, SIE_012_01=11, SIE_013_01_HARNAIS=6, SIE_001_01=8, SIE_023_01=13, SIE_RAILS=14)       # fenetres de calcul de l'occlusion


def tangentes(P3, uv, n):
    """Tangente par coin (moyenne des faces autour du meme sommet), comme le moteur du jeu. P3 (m,3,3) mm, uv (m,3,2), n (m,3,3)."""
    e1, e2 = P3[:, 1] - P3[:, 0], P3[:, 2] - P3[:, 0]; d1, d2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; det = np.where(np.abs(det) < 1e-9, 1e-9, det); t = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / det[:, None]; t = u(t); cle = np.round(np.concatenate([P3.reshape(-1, 3) * 100, uv.reshape(-1, 2) * 50], 1)).astype(np.int64); _, inv = np.unique(cle, axis=0, return_inverse=True); inv = inv.ravel(); S = np.zeros((inv.max() + 1, 3)); w = np.linalg.norm(np.cross(e1, e2), axis=1)[:, None]; tt = np.repeat((t * w)[:, None], 3, 1).reshape(-1, 3); np.add.at(S, inv, tt); r = S[inv].reshape(-1, 3, 3); r = r - n * (r * n).sum(-1, keepdims=True); return u(r)


class Tuile:
    """Pixels d'un ilot : rectangle de texture, indices, attributs interpoles."""

    def __init__(s, uv, A, t, attrs, pad=6):
        px = uv.reshape(-1, 2) @ A.T + t; px = np.stack([px[:, 0] * TX, (1 - px[:, 1]) * TX], 1); lo = np.maximum(np.floor(px.min(0)).astype(int) - pad, 0); hi = np.minimum(np.ceil(px.max(0)).astype(int) + pad, TX); s.x0, s.y0 = lo; s.w, s.h = hi - lo; q = px - lo; pix, tri, b1, b2 = raster(q, np.arange(len(q)).reshape(-1, 3), s.h, s.w); _, i = np.unique(pix, return_index=True); s.pix, s.tri, b1, b2 = pix[i], tri[i], b1[i], b2[i]; b = np.stack([1 - b1 - b2, b1, b2], 1); s.b = b; s.a = [(x[s.tri] * b[..., None]).sum(1) if x.ndim == 3 else x[s.tri] for x in attrs]; s.pxmm = math.sqrt(abs(np.linalg.det(A))) * TX; s.ok = np.zeros(s.h * s.w, bool); s.ok[s.pix] = True; s.lignes, s.cols = s.pix // s.w, s.pix % s.w

    def pente(s, h):
        """dh/dx (vers la droite) et dh/dy (vers le haut), sans unite."""
        H = np.zeros(s.h * s.w, np.float32); H[s.pix] = h; ok = s.ok.reshape(s.h, s.w); H = H.reshape(s.h, s.w); i = distance_transform_edt(~ok, return_distances=False, return_indices=True); H = H[i[0], i[1]]; dx = np.zeros_like(H); dy = np.zeros_like(H); dx[:, 1:-1] = (H[:, 2:] - H[:, :-2]) * .5; dy[1:-1] = (H[:-2] - H[2:]) * .5; return dx.ravel()[s.pix] * s.pxmm, dy.ravel()[s.pix] * s.pxmm

    def creux(s, X, Y):
        """Creux (0 a 1) et cretes (0 a 1) d'apres la divergence des pentes a deux echelles, 1,1 et 3 mm. X, Y : normale tangente divisee par sa hauteur (droite, haut)."""
        ok = s.ok.reshape(s.h, s.w); f = lambda a: (lambda I: (I.__setitem__(s.pix, a), I)[1].reshape(s.h, s.w))(np.zeros(s.h * s.w, np.float32)); X, Y = f(X), f(Y); i = distance_transform_edt(~ok, return_distances=False, return_indices=True); X, Y = X[i[0], i[1]], Y[i[0], i[1]]; dv = -(np.gradient(X, axis=1) - np.gradient(Y, axis=0)) * s.pxmm; r = np.zeros_like(dv)
        for g, k in ((1.1, .55), (3.0, .45)): r += k * np.clip(gaussian_filter(dv, max(g * s.pxmm, .8)) * g * 2.2, -1, 1)
        r = r.ravel()[s.pix]; return np.clip(r, 0, 1), np.clip(-r, 0, 1)

    def ecrit(s, M, alb, occ, rug, met, n, P, N, groupe, h):
        """n : normale dans le repere tangent (v vers le haut) ; ecrite a la DirectX (vert retourne)."""
        y, x = s.lignes + s.y0, s.cols + s.x0; c = np.clip(alb, 0, 1) ** (1 / 2.2) * 255; M.alb[y, x] = np.clip(c + RNG.random(c.shape) - .5, 18, 235).round().astype(np.uint8); o = np.stack([occ, rug, met], 1).clip(0, 1) * 255; o[:, :2] += RNG.random((len(o), 2)) - .5; M.orm[y, x] = o.clip(0, 255).round().astype(np.uint8); n = u(n); v = np.stack([n[:, 0], -n[:, 1], n[:, 2]], 1) * 127.5 + 127.5; M.nor[y, x] = (v + (RNG.random(v.shape) - .5) * .8).clip(0, 255).round().astype(np.uint8); M.ok[y, x] = True; d = (y % 2 == 0) & (x % 2 == 0); y2, x2 = y[d] // 2, x[d] // 2; M.P[y2, x2] = P[d]; M.N[y2, x2] = (N[d] * 127).astype(np.int8); M.g[y2, x2] = groupe; M.h[y2, x2] = h[d]


# ------------------------------------------------------------------ cuir
def bout(p, z, tq, r_):
    """Bout d'epaule du dossier : la couture qui le joint au dessus, a la bande du ruban et au flanc ; rien en bas, ou le cuir continue dans le dos."""
    D = distance_transform_edt(np.pad(z.ok.reshape(z.h, z.w), 2))[2:-2, 2:-2].ravel()[z.pix] / z.pxmm; RL.couture(r_, D + 25.0 * doux(tq[:, 0], .84, .95), 1.3, 1.4)


def efface(M, noms):
    """Retire de la peinture en place les ilots (ancien rangement) qui vont etre refaits."""
    V = json.load(open(T + "sauve_1000/noeuds.json")); A = np.load(T + "sauve_1000/noeuds.npz")
    for j in V:
        ids = [i for i, x in enumerate(j["ilots"]) if x in noms]
        if not ids: continue
        fi, fn, uv, il = (A[j["nom"] + "|" + k] for k in ("fi", "fn", "uv", "il")); st = np.r_[0, np.cumsum(fn)]; tri = np.array([(a, q, q + 1) for k, (a, b) in enumerate(zip(st[:-1], st[1:])) if il[k] in ids for q in range(a + 1, b - 1)]); pix, *_ = raster(np.stack([uv[:, 0] * TX, (1 - uv[:, 1]) * TX], 1), tri, TX, TX); y, x = np.divmod(np.unique(pix), TX); M.ok[y, x] = False; M.g[y // 2, x // 2] = 0


def cuirs(M, UV, garde=None, bavard=True):
    import export_np as EX
    O = EX.noeuds(); faits = set(); t0 = time.time()
    for nom, n in O.items():
        d = n.d
        for i, p in enumerate(n.pan):
            il = "cuir:" + ((getattr(p, "info", None) or {}).get("ilot", p.nom))
            if il in faits or (garde and not any(g in il for g in garde)): continue
            faits.add(il); k = (d["pan"] == i) & (d["cote"] == 1); f, uv, tq, no = d["f"][k], d["uv"][k], d["tq"][k], d["n"][k]
            if not len(f): continue
            v = EX.dans_S(nom, d["v"]); NS = EX.dans_S(nom, no.reshape(-1, 3), True).reshape(no.shape); c = np.array([[0, 1, 2]] * len(f) + [[0, 2, 3]] * int((f[:, 3] >= 0).sum())); r = np.r_[np.arange(len(f)), np.nonzero(f[:, 3] >= 0)[0]]; g = lambda X: X[r[:, None], c]; P3 = v[g(f)]; U3, Q3, N3 = g(uv), g(tq), g(NS); T3 = tangentes(P3, U3, N3); A, t = UV[il]; Q3 = Q3.copy()
            if p.nom == "tete_joue": w = Q3[..., 0]; w += (w.max(1, keepdims=True) - w > .5)          # tour complet : la derniere tranche finit au tour suivant
            z = Tuile(U3, A, t, [Q3, U3, N3, T3, P3])
            if not len(z.pix): print("!! ilot vide", il); continue
            tq_, uv_, nl, tl, P_ = z.a; ferme = p.F is None
            if ferme: r_ = RL.Rendu((len(z.pix),)); r_.alb[:] = lin((52, 49, 46)); r_.rug[:] = .85; ne = nl; 
            else: ch = RL.champ(p); r_ = RL.fonction(p)(ch, tq_[:, 0], tq_[:, 1], uv_[:, 0], uv_[:, 1], z.pxmm); ne = u(EX.dans_S(nom, ch.lit(ch.N, tq_[:, 0], tq_[:, 1]), True))
            if ferme and p.genre == "coque" or p.nom in ("assise_arriere", "dossier_bas", "tete_entaille_d", "tete_entaille_g"): RL.cuir_nu(r_, uv_[:, 0], uv_[:, 1], 7.0, z.pxmm, .7)
            if p.nom == "dossier_haut": bout(p, z, tq_, r_)
            if nom in ("sangles", "harnais") and p.genre == "cache": r_.alb[:] = lin(RL.SANGLE) * .80; r_.rug[:] = .8
            nl = u(nl); tl = u(tl - nl * (tl * nl).sum(1, keepdims=True)); bl = np.cross(nl, tl); q = np.stack([(ne * tl).sum(1), (ne * bl).sum(1), np.maximum((ne * nl).sum(1), .2)], 1); sx, sy = z.pente(r_.h); nt = np.stack([q[:, 0] / q[:, 2] - sx, q[:, 1] / q[:, 2] - sy, np.ones(len(sx))], 1)
            if p.genre not in ("cache", "sangle", "B") and not ferme:
                g = np.minimum(1, 1.9 / np.maximum(np.hypot(nt[:, 0], nt[:, 1]), 1e-6)); nt[:, :2] *= g[:, None]; k_, c_ = z.creux(nt[:, 0], nt[:, 1]); r_.alb *= np.stack([1 + 0 * k_, 1 - .02 * k_, 1 - .05 * k_], 1) * ((1 + .035 * c_) * (1 - .22 * k_))[:, None]; r_.rug = np.clip(r_.rug - .065 * np.clip(1.6 * c_, 0, 1) + .11 * k_, .34, .90); r_.occ = r_.occ * (1 - .50 * k_)
            z.ecrit(M, r_.alb, r_.occ, r_.rug, r_.met, nt, P_, nl, GROUPE[nom], r_.h)
            if bavard: print("  %-28s %8d px  %.2f px/mm  correction max %.1f deg  %.0f s" % (il, len(z.pix), z.pxmm, math.degrees(math.acos(min(1, float(np.quantile((ne * nl).sum(1), .001))))), time.time() - t0), flush=True)
    return faits


# ------------------------------------------------------------------ quincaillerie
def aretes_vives(V, F, seuil=24.0):
    """Aretes saillantes d'un lot : {(a, b) sommets soudes}. Rend un tableau par coin de face : 1 si l'arete (coin, suivant) est vive."""
    k = np.unique(np.round(V * 200).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); E = {}; Nf, C = [], []
    for f in F:
        q = V[list(f)]; n = sum(np.cross(q[i] - q[0], q[i + 1] - q[0]) for i in range(1, len(f) - 1)); Nf.append(n / max(np.linalg.norm(n), 1e-12)); C.append(q.mean(0))
    for i, f in enumerate(F):
        for j in range(len(f)): a, b = k[f[j]], k[f[(j + 1) % len(f)]]; E.setdefault((min(a, b), max(a, b)), []).append(i)
    vive = {}
    for e, l in E.items():
        if len(l) != 2: vive[e] = len(l) == 1; continue
        a, b = l; vive[e] = float(Nf[a] @ Nf[b]) < math.cos(math.radians(seuil)) and float(Nf[a] @ (C[b] - C[a])) < 0
    return [[vive[tuple(sorted((k[f[j]], k[f[(j + 1) % len(f)]])))] for j in range(len(f))] for f in F]


def fer(z, m, U, V, da, nom, P):
    """Finition d'une piece dure. U, V : mm dans l'ilot ; da : distance (mm) a l'arete vive la plus proche."""
    import matieres as MA
    rgb, rug, met, vc, vr, us, sale, gr, _ = MA.F[m]; g = (zlib.crc32(nom.encode()) % 97) / 9.7; n = len(U); r = RL.Rendu((n,)); ta, mo = bruit("tache")(U * 2.2, V * 2.2, g), bruit("tache")(U * .8, V * .8, g + 1); fi = bruit("fin")(U, V, g); r.alb[:] = lin(rgb); r.alb *= (1 + vc * (.5 * ta + .35 * mo))[:, None]; r.rug = rug + vr * (.7 * ta + .3 * fi); r.met[:] = met
    if gr:
        k, taille, haut = gr
        if k == "grain": r.h = r.h + haut * 1.4 * bruit("fin")(U * .6 / max(taille, .28), V * .6 / max(taille, .28), g)
        elif k == "brosse": b = bruit("fin")(U * .06, V * 1.3, 0); r.h = r.h + haut * 1.2 * b; r.rug = r.rug + .035 * b; r.alb *= (1 + .03 * b)[:, None]
        elif k == "cuir": G = bruit("grain")(U, V, g); r.h = r.h + haut * G; r.alb *= (1 - .10 * (1 - G))[:, None]; r.rug = r.rug + .06 * (1 - G)
        elif k == "toile": w = .5 + .25 * np.cos(2 * np.pi * U / taille) + .25 * np.cos(2 * np.pi * (V / taille + .5 * np.round(U / taille))); r.h = r.h + haut * w; r.alb *= (.78 + .3 * w)[:, None]
    if us: w = np.clip(us[1] * 1.5 * np.exp(-(da / .42) ** 1.3) * doux(ta + .6 * fi, -.5, 1.3), 0, .8); r.alb = r.alb * (1 - w[:, None]) + lin(us[0]) * w[:, None]; r.rug = r.rug - .04 * w
    c = nom.split("#")[0]
    if c.startswith("tresse"): a, b = U / 2.3, V / 2.6; h = np.maximum(np.abs(np.sin(np.pi * (a + b))), np.abs(np.sin(np.pi * (a - b)))); r.h = r.h + .34 * h; r.alb *= (.62 + .46 * h)[:, None]; r.occ = .72 + .28 * h
    elif c.startswith("tuyau"): h = .5 + .5 * np.cos(2 * np.pi * V / 5.2); r.h = r.h + .75 * h; r.occ = .62 + .38 * h
    elif c.startswith("rail") and "bout" not in c:
        d = np.hypot(U, ((V + 12.7) % 25.4) - 12.7) - 8.9; tr = np.clip(-d * z.pxmm + .5, 0, 1) * (np.abs(U) < 17); r.teinte(tr, (44, 43, 42), .7); r.met *= 1 - tr; r.h = r.h - 1.2 * doux(d, .35, -.35); r.occ = 1 - .55 * tr; po = np.clip(1 - np.abs(np.abs(U) - 11) / 5, 0, 1); r.rug = r.rug - .10 * po * (.6 + .4 * ta).clip(0, 1)
    elif c.startswith("dos_ar"):
        h = V - V.min() if False else P[:, 1]; hh = (P[:, 1] + 137.0) * math.cos(math.radians(11.5)) - (P[:, 2] + 75.0) * math.sin(math.radians(11.5)); x = np.abs(U); b, t_, l = 46.0, 322.0, 156.0; dh = np.minimum(np.minimum(hh - b, t_ - hh), l - x); ca = np.minimum(l - x, hh - b); r_ = 26.0; coin = (l - x < r_) & (hh - b < r_); dh = np.where(coin, r_ - np.hypot(r_ - (l - x), r_ - (hh - b)), dh); dedans = doux(dh, -.6, .6); haut_ = np.abs(hh - t_) + 1e3 * (x > l); r.h = r.h + 1.7 * dedans; G = bruit("grain")(U, V, .4); r.h = r.h + .05 * G * dedans; s = np.where(l - x < hh - b, hh, x); a = RL.Rendu((n,)); a.alb[:] = r.alb; a.rug = r.rug.copy(); a.h = np.zeros(n); lat = dedans * (t_ - hh > 9); RL.surpiqure(a, dh - 6.0, s, z.pxmm, RL.FIL_B * .92, 4.2, 6.0, .42, sillon=.45, froisse=.14); r.alb = r.alb * (1 - lat[:, None]) + a.alb * lat[:, None]; r.h = r.h + a.h * lat; r.occ = 1 - .5 * np.exp(-((dh + .5) / 1.1) ** 2) - .35 * np.exp(-np.maximum(hh - t_, 0) / 2.4) * (hh > t_) * (x < l); ou = np.exp(-((hh - t_ - .8) / 1.0) ** 2) * (x < l - 2); r.teinte(ou * .75, (70, 64, 58)); r.h = r.h - 1.6 * ou; ril = np.exp(-((hh - t_ + 9) / .8) ** 2) * (x < l - 4) * dedans; r.h = r.h - .3 * ril
    elif c.startswith("ailette"):
        plat = np.abs(U) < 120; y = (V + 7) / 6.0; f = np.abs(y - np.round(y)) * 6.0; ne = doux(f, 1.5, .8) * plat * (np.abs(V - 2) < 12.6) * doux(np.abs(U - 20.5), 15.2, 14.6); r.h = r.h + 1.25 * ne; r.occ = 1 - .25 * (1 - ne) * plat
    elif c.startswith("jupe") and "bouts" not in c: r.h = r.h + .3 * bruit("mou")(U, V, .3)
    elif c.startswith("visage"): r.h = r.h + .25 * bruit("mou")(U * 2, V * 2, .2); r.rug = r.rug + .03 * ta
    elif c.startswith("coupelle") or c.startswith("boitier"): r.h = r.h + .02 * bruit("grain")(U, V, .2)
    dirt = np.clip(sale * .55 * doux(mo, .4, 1.6), 0, .4); r.alb *= (1 - .35 * dirt)[:, None]; r.rug = np.clip(r.rug + .08 * dirt, .06, .95); return r


def durs(M, UV, garde=None, bavard=True):
    import construire as K, matieres as MA
    K.finitions(); N = K.tous(); vus = {}; t0 = time.time(); nb = 0
    for n in N:
        gr = GROUPE.get(n.nom, 12 if n.nom.startswith(("SIE_CASQUE", "SIE_016", "SIE_017", "SIE_018", "SIE_019", "SIE_02")) else 10)
        for l in n.lots:
            if "src" in l: continue
            I = {}
            for i, il in enumerate(l["il"]):
                if vus.setdefault(il, id(l)) == id(l): I.setdefault(il, []).append(i)
            if not I: continue
            viv = aretes_vives(l["v"], l["f"])
            for il, fs in I.items():
                if garde and not any(g in il for g in garde): continue
                P3, U3, N3, seg = [], [], [], []
                for i in fs:
                    f, uv, no = l["f"][i], np.asarray(l["uv"][i], float), l["n"][i]; ar = .5 * sum((uv[j][0] * uv[(j + 1) % len(f)][1] - uv[j][1] * uv[(j + 1) % len(f)][0]) for j in range(len(f)))
                    for j in range(1, len(f) - 1): P3.append(l["v"][[f[0], f[j], f[j + 1]]]); U3.append(uv[[0, j, j + 1]]); N3.append(no[[0, j, j + 1]])
                    seg += [(uv[j], uv[(j + 1) % len(f)]) for j in range(len(f)) if viv[i][j]]
                P3, U3, N3 = map(np.array, (P3, U3, N3)); ai = np.cross(np.c_[U3[:, 1] - U3[:, 0], np.zeros(len(U3))], np.c_[U3[:, 2] - U3[:, 0], np.zeros(len(U3))])[:, 2]
                if (ai > 0).any() and (ai < 0).any(): k = ai > 0; P3, U3, N3 = P3[k], U3[k], N3[k]          # moities qui partagent leurs pixels : une seule
                A, t = UV[il]; m = l["m"][fs[0]]; z = Tuile(U3, A, t, [U3, N3, P3])
                if not len(z.pix): continue
                uv_, nl, P_ = z.a; nl = u(nl)
                if seg and not il.startswith("dos_ar"):      # bord rond : pas d'arete a user
                    S = np.zeros(z.h * z.w, bool); a, b = np.array([x for x, _ in seg]), np.array([y for _, y in seg]); L = np.linalg.norm(b - a, axis=1) * z.pxmm; kk = np.maximum(2, np.ceil(L * 1.5).astype(int)); rr = np.repeat(np.arange(len(a)), kk); w = (np.arange(kk.sum()) - np.repeat(np.r_[0, np.cumsum(kk)[:-1]], kk)) / np.repeat(kk - 1, kk); e = (a[rr] + (b - a)[rr] * w[:, None]) @ A.T + t; x, y = np.floor(e[:, 0] * TX).astype(int) - z.x0, np.floor((1 - e[:, 1]) * TX).astype(int) - z.y0; g_ = (x >= 0) & (y >= 0) & (x < z.w) & (y < z.h); S[y[g_] * z.w + x[g_]] = True; da = distance_transform_edt(~S.reshape(z.h, z.w)).ravel()[z.pix] / z.pxmm
                else: da = np.full(len(z.pix), 50.0)
                r = fer(z, m, uv_[:, 0], uv_[:, 1], da, il, P_); sx, sy = z.pente(r.h); z.ecrit(M, r.alb, r.occ, r.rug, r.met, np.stack([-sx, -sy, np.ones(len(sx))], 1), P_, nl, gr, r.h); nb += 1
    if bavard: print("  pieces dures : %d ilots, %.0f s" % (nb, time.time() - t0), flush=True)


if __name__ == "__main__":
    t0 = time.time(); g = sys.argv[1:] or None; UV = RG.relit(); M = Cartes()
    if g == ["retouche"]:                                   # apres remet.py : repart de la peinture en place, ne refait que les ilots changes et leurs voisins de couture
        J = json.load(open(T + "retouche.json")); g = J["neuf"] + ["cuir:dossier_bourrelet", "cuir:dossier_centre", "cuir:dossier_ruban"]
        for k in ("alb", "orm", "nor", "ok", "P", "N", "g", "h"): setattr(M, k, np.load(T + "sauve_1000/peint_%s.npy" % k))
        efface(M, set(g) | set(J["ote"]))
    cuirs(M, UV, g); durs(M, UV, g); M.garde(); print("couvert %.1f %%, %.0f s" % (100 * M.ok.mean(), time.time() - t0))
