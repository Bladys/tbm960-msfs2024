# -*- coding: utf-8 -*-
"""Pieces fabriquees mais absentes, retournees ou tres entamees dans le modele exporte.   python controle_moteur.py <projet, qui contient pieces_export.npz et model/> [rapport.json]
pieces_export.npz est ecrit par src/exporter_moteur.py avant tout allegement : triangles de chaque piece, place dans la planche, code de visibilite, morceau. Quatre points de chaque triangle sont cherches sur le niveau 0 du modele : il y faut une surface
tournee du meme cote, qui porte le meme endroit de la meme planche (une etiquette absente ne passe donc pas pour la tole qu'elle couvrait), a moins de 3 mm si la face est bien vue, 5 mm si elle ne se voit que par une fente, 12 mm si elle ne se voit jamais (pieces mobiles, gardees entieres).
Un morceau dont plus de la moitie de la surface vue manque, ou un morceau d'une piece mobile auquel il manque plus de 3 % et plus d'un dixieme de pouce carre, est liste ; code de sortie 4 si la liste n'est pas vide."""
import sys, os, json
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(ICI), "avion", "src"))
import numpy as np
from scipy.spatial import cKDTree
from gltf_np import Modele
IN = .0254; MAILLE = .012; TOL = {1: .003, 2: .005, 3: .012}; IMAGE = .004      # IMAGE : ecart permis dans la planche, en part de sa largeur (16 pixels sur 4096)
PLANCHE = dict(M="TBM960_MOTEUR", N="TBM960_ALENTOUR", I="TBM960_CAPOT_INT", K="TBM960_CAPOT", W="TBM960_GAUFRE", G="TBM960_TAMIS")


def geo(X): c = X.mean(1); n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); a = np.linalg.norm(n, axis=1); return c, n / np.maximum(a, 1e-30)[:, None], a / 2


def acc(d, i):
    a = d.j["accessors"][i]; v = d.j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); ct = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5131: np.float16}[a["componentType"]]; k = {"SCALAR": 1, "VEC2": 2}[a["type"]]; t = np.dtype(ct).itemsize * k; s = v.get("byteStride", 0) or t
    r = np.lib.stride_tricks.as_strided(np.frombuffer(d.b, np.uint8, s * (a["count"] - 1) + t, o), (a["count"], t), (s, 1)).copy().view(ct).reshape(-1, k); return (r.view(np.float16) if ct == np.uint16 and not a.get("normalized") else r / 65535. if ct == np.uint16 else r).astype(float)


def exporte(modele, niveau=0):
    """triangles d'un niveau dans le repere de Blender, uv de Blender (le glTF compte la hauteur depuis le haut), lettre de planche"""
    L, U, A = [], [], []; lettre = {v: k for k, v in PLANCHE.items()}
    for m in ("MOTEUR", "CAPOT"):
        d = Modele(os.path.join(modele, "TBM960_%s_LOD%d.gltf" % (m, niveau)))
        for n, (i, k), ma, X, I in d.morceaux(None):
            if n.startswith("MOTEUR_PUITS") or "COLLISION" in ma.get("name", ""): continue
            p = d.j["meshes"][d.N[i]["mesh"]]["primitives"][k]["attributes"]; L.append(X[I]); U.append(np.array((0, 1.0)) + np.array((1.0, -1.0)) * acc(d, p["TEXCOORD_0"])[I]); A.append(np.full(len(I), lettre.get(ma.get("name", ""), "?")))
    X = np.concatenate(L).astype(float); return np.stack([X[..., 0], -X[..., 2], X[..., 1]], -1), np.concatenate(U), np.concatenate(A)


def decoupe(E, s=MAILLE):
    """triangles recoupes par le milieu de leur plus grand cote jusqu'a ce qu'aucun cote ne depasse s metres ; rend aussi le triangle d'origine de chacun"""
    fini, de, q = [], [], np.arange(len(E))
    while len(E):
        l = np.linalg.norm(E[:, (1, 2, 0)] - E, axis=2); k = l.argmax(1); g = l.max(1) > s; fini.append(E[~g]); de.append(q[~g]); E, k, q = E[g], k[g], q[g]; r = np.arange(len(E)); a, b, c = E[r, k], E[r, (k + 1) % 3], E[r, (k + 2) % 3]; m = (a + b) / 2; E = np.concatenate([np.stack([a, m, c], 1), np.stack([m, b, c], 1)]); q = np.r_[q, q]
    return np.concatenate(fini), np.concatenate(de)


def distance(p, T):
    """distance de chaque point a son triangle"""
    a, b, c = T[:, 0], T[:, 1], T[:, 2]; n = np.cross(b - a, c - a); l = np.linalg.norm(n, axis=1); n = n / np.maximum(l, 1e-30)[:, None]; h = np.abs(((p - a) * n).sum(1)); dedans = l > 1e-14; d = np.full(len(p), 9.0)
    for u, v in ((a, b), (b, c), (c, a)):
        e = v - u; dedans &= (np.cross(e, p - u) * n).sum(1) >= 0; t = np.clip(((p - u) * e).sum(1) / np.maximum((e * e).sum(1), 1e-30), 0, 1)[:, None]; d = np.minimum(d, np.linalg.norm(p - u - e * t, axis=1))
    return np.where(dedans, h, d)


def image(p, T, U):
    """place dans la planche du point de chaque triangle le plus proche de p (parts bornees a 0 et 1)"""
    a, e, f = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; q = p - a; ee, ff, ef = (e * e).sum(1), (f * f).sum(1), (e * f).sum(1); qe, qf = (q * e).sum(1), (q * f).sum(1); D = np.maximum(ee * ff - ef * ef, 1e-30); w = np.stack([1 - (ff * qe - ef * qf + ee * qf - ef * qe) / D, (ff * qe - ef * qf) / D, (ee * qf - ef * qe) / D], 1); w = np.clip(w, 0, 1); w /= w.sum(1, keepdims=True)
    return np.einsum("nk,nkc->nc", w, U)


class Surface:
    def __init__(s, E, U, A): s.o, s.U, s.A = E, U, A; s.E, s.de = decoupe(E); s.c, s.n, _ = geo(s.E); s.t = cKDTree(s.c)

    def pres(s, p, n, tol, uv, pl):
        """vrai pour chaque point pose a tol pres sur une surface tournee comme lui et qui porte le meme endroit de la meme planche"""
        ok = np.zeros(len(p), bool)
        for k0, k1 in ((0, 4), (4, 32), (32, 200)):
            r = np.nonzero(~ok)[0]
            for q in np.array_split(r, max(1, len(r) * k1 // 3000000)):
                if not len(q): continue
                d, i = s.t.query(p[q], k1, distance_upper_bound=.67 * MAILLE + tol, workers=4); d, i = d[:, k0:], i[:, k0:]; a, b = np.nonzero(np.isfinite(d)); j = i[a, b]; m = ((n[q[a]] * s.n[j]).sum(1) > .5) & (pl[q[a]] == s.A[s.de[j]]); a, j = a[m], j[m]; m = distance(p[q[a]], s.E[j]) < tol; a, j = a[m], j[m]
                o = s.de[j]; m = np.isin(pl[q[a]], ("G", "W")) | (np.abs(image(p[q[a]], s.o[o], s.U[o]) - uv[q[a]]).max(1) < IMAGE); ok[q[a[m]]] = True
        return ok


def controle(npz, modele):
    z = np.load(npz, allow_pickle=False); E = Surface(*exporte(modele)); noms = [str(n) for n in z["noms"]]; X, U, pi, v, mo = z["X"], z["U"], z["piece"], z["vue"], z["morceau"]; mob = z["mobile"][pi]; pl = z["atlas"][pi]; R = []; B = np.array([(1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4)], float); B /= B.sum(1, keepdims=True); sauf = np.array(["VIROLE_AR" in n for n in noms])[pi]      # amorce du fuselage : remplacee par le vrai fuselage
    q = np.nonzero(((v == 1) | (v == 2) | (mob & (v > 0))) & ~sauf)[0]; _, nq, a = geo(X[q].astype(float)); a = a / IN ** 2; q, nq, a = q[a > 1e-6], nq[a > 1e-6], a[a > 1e-6]; part = np.zeros(len(q))
    for c, tol in TOL.items():
        s = np.nonzero(v[q] == c)[0]
        if len(s): f = lambda M, k: np.einsum("bk,nkc->nbc", B, M[q[s]].astype(float)).reshape(-1, k); part[s] = E.pres(f(X, 3), np.repeat(nq[s], 4, 0), tol, f(U, 2), np.repeat(pl[q[s]], 4)).reshape(-1, 4).mean(1)
    k = mo[q]; n = k.max() + 1; tot, la = np.bincount(k, a, n), np.bincount(k, a * part, n); p = la / np.maximum(tot, 1e-30); de = np.zeros(n, int); de[k] = pi[q]; m_ = np.zeros(n, bool); m_[k] = mob[q]
    for i in np.nonzero((tot > .02) & ((p < .5) | (m_ & (p < .97) & (tot - la > .1))))[0]:
        x = X[q[k == i]].reshape(-1, 3) / IN; R.append(dict(piece=noms[de[i]], surface_vue_po2=round(float(tot[i]), 2), presente_pour_cent=round(100 * float(p[i])), triangles=int((k == i).sum()), x=[round(float(t), 1) for t in (x[:, 0].min(), x[:, 0].max())], y=[round(float(t), 1) for t in (x[:, 2].min(), x[:, 2].max())], station=[round(float(t), 1) for t in (x[:, 1].min() - 3.85, x[:, 1].max() - 3.85)]))
    R.sort(key=lambda r: -r["surface_vue_po2"] * (100 - r["presente_pour_cent"])); par = {}
    for c in TOL: s = v[q] == c; par[str(c)] = [round(float(a[s].sum())), round(100 * float((a[s] * part[s]).sum() / max(a[s].sum(), 1e-9)), 2)]
    return R, dict(surface_vue_po2=round(float(a.sum())), manque_po2=round(float((a * (1 - part)).sum()), 1), manque_pour_cent=round(100 * float((a * (1 - part)).sum() / max(a.sum(), 1e-9)), 2), morceaux_examines=int((tot > .02).sum()), morceaux=len(R), pieces=len({r["piece"] for r in R}), surface_et_part_presente_par_code=par)


if __name__ == "__main__":
    A = sys.argv[1:]; R, b = controle(os.path.join(A[0], "pieces_export.npz"), os.path.join(A[0], "model")); print("controle des pieces effacees : %(surface_vue_po2)d po2 que l'on peut voir, en %(morceaux_examines)d morceaux ; %(manque_po2).1f po2 absents du modele (%(manque_pour_cent).2f %%) ; %(morceaux)d morceaux de %(pieces)d pieces effaces ou tres entames" % b); print("  surface (po2) et part presente, bien vue / par une fente / jamais vue :", b["surface_et_part_presente_par_code"])
    for r in R[:60]: print("  %-24s %7.2f po2, present a %3d %%, %5d triangles, x %s y %s station %s" % (r["piece"], r["surface_vue_po2"], r["presente_pour_cent"], r["triangles"], r["x"], r["y"], r["station"]))
    if len(A) > 1: json.dump(dict(bilan=b, liste=R), open(A[1], "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    sys.exit(4 if R else 0)
