# -*- coding: utf-8 -*-
"""facettes_jeu.py : facettes visibles en plein jour sur les surfaces lisses, mesurees sur l'export, sans Blender (python facettes_jeu.py [dossier] [zones=coque,plafond] [cartes=<dossier des _NORM.png>] [seuil=3] [coque=travail : la coque de travail/nappes.npz au lieu de celle de l'export]).

Deux defauts, sur les aretes entre deux triangles presque alignes (1 a 35 degres) et longues d'au moins 6 mm :
  saut    : la normale d'eclairage change d'un coup de plus de 3 degres en passant l'arete (carte de normales comprise si elle existe) ;
  cassure : la normale est continue, mais la forme tourne de plus de 9 degres d'un coup sur une arete de plus de 12 mm : la surface est trop grossiere, l'oeil voit les pans.
Rend assemblage/facettes_jeu.json et, par endroit (cases de 4 pouces), la longueur, le pire angle et la place dans H."""
import json, os, sys, time
import numpy as np
import lu


def carte(f):
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None; return np.asarray(Image.open(f).convert("RGB"))


def soude(V, pas=2e-5):
    q = np.round(V / pas).astype(np.int64); _, i = np.unique(q, axis=0, return_inverse=True); return i.ravel()


def aretes(P, S):
    """Aretes partagees par exactement deux triangles parmi S : (coin a, coin a', triangle a, coin b, coin b', triangle b) ; a et b face a face."""
    T = P.T[S]; w = soude(P.V[T.ravel()]).reshape(-1, 3); a = np.concatenate([w[:, [0, 1]], w[:, [1, 2]], w[:, [2, 0]]]); c = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); t = np.tile(np.arange(len(T)), 3); g = a[:, 0] != a[:, 1]; a, c, t = a[g], c[g], t[g]; k = np.sort(a, 1); cle = k[:, 0].astype(np.int64) * (w.max() + 1) + k[:, 1]; o = np.argsort(cle, kind="stable"); s = cle[o]; d = np.flatnonzero(np.r_[True, s[1:] != s[:-1]]); n = np.diff(np.r_[d, len(s)]); p = d[n == 2]; i, j = o[p], o[p + 1]; ok = (a[i, 0] == a[j, 1]) & (a[i, 1] == a[j, 0]); i, j = i[ok], j[ok]; return c[i, 0], c[i, 1], S[t[i]], c[j, 1], c[j, 0], S[t[j]]


def mesure(P, S, im=None, seuil=3.0, ecart=.0012, mini=.006, vert=1, points=(.15, .32, .5, .68, .85)):
    a, a_, ta, b, b_, tb = aretes(P, S); X = P.V[P.T]; G = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); G = G / np.maximum(np.linalg.norm(G, axis=1), 1e-20)[:, None]; pli = np.degrees(np.arccos(np.clip((G[ta] * G[tb]).sum(1), -1, 1))); L = np.linalg.norm(P.V[a] - P.V[a_], axis=1); q = (pli > 1) & (pli < 35) & (L > mini); a, a_, ta, b, b_, tb, pli, L = (x[q] for x in (a, a_, ta, b, b_, tb, pli, L)); cen, cu, cn = X.mean(1), P.U[P.T].mean(1), P.N[P.T].mean(1)

    def normale(i, i_, t, carte=True):
        """Normale moyenne le long de l'arete, relevee un peu a l'interieur du triangle t : un point de couture ou un grain ne compte pas pour une facette."""
        n = sum(un(i, i_, t, s, im if carte else None) for s in points); return n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]

    def un(i, i_, t, s, im=im):
        p = P.V[i] + (P.V[i_] - P.V[i]) * s; h = cen[t] - p; f = np.minimum(ecart / np.maximum(np.linalg.norm(h, axis=1), 1e-9), .9)[:, None]; n = (P.N[i] + (P.N[i_] - P.N[i]) * s).astype(float); n = n + (cn[t] - n) * f; n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
        if im is None: return n
        w = (P.U[i] + (P.U[i_] - P.U[i]) * s).astype(float); w = w + (cu[t] - w) * f; Y = X[t]; W = P.U[P.T[t]].astype(float); e1, e2, u1, u2 = Y[:, 1] - Y[:, 0], Y[:, 2] - Y[:, 0], W[:, 1] - W[:, 0], W[:, 2] - W[:, 0]; dt = u1[:, 0] * u2[:, 1] - u2[:, 0] * u1[:, 1]; ok = np.abs(dt) > 1e-14; dt = np.where(ok, dt, 1); Tg = (e1 * u2[:, 1:] - e2 * u1[:, 1:]) / dt[:, None]; Bg = (e2 * u1[:, :1] - e1 * u2[:, :1]) / dt[:, None]; Tg = Tg - n * (Tg * n).sum(1)[:, None]; Tg /= np.maximum(np.linalg.norm(Tg, axis=1), 1e-12)[:, None]; Bt = np.cross(n, Tg); Bt *= np.sign((Bt * Bg).sum(1))[:, None]      # Bt suit v croissant de la glTF, vers le bas de l'image : normale DirectX telle quelle
        H, La = im.shape[:2]; x, y = np.clip((w[:, 0] * La).astype(int), 0, La - 1), np.clip((w[:, 1] * H).astype(int), 0, H - 1); c = np.mean([im[np.clip(y + j, 0, H - 1), np.clip(x + z, 0, La - 1)].astype(np.float32) for j in (-1, 0, 1) for z in (-1, 0, 1)], 0) / 127.5 - 1; v = Tg * c[:, :1] + vert * Bt * c[:, 1:2] + n * c[:, 2:]; return np.where(ok[:, None], v / np.maximum(np.linalg.norm(v, axis=1), 1e-9)[:, None], n)
    ang = lambda c: np.degrees(np.arccos(np.clip((normale(a, a_, ta, c) * normale(b, b_, tb, c)).sum(1), -1, 1)))
    saut = ang(False) if im is None else np.minimum(ang(False), ang(True))      # avec la carte : le plus petit des deux, car un relief peint (couture, rainure) n'est pas une facette de la maille
    return dict(a=P.V[a] / lu.K, b=P.V[a_] / lu.K, place=.5 * (P.V[a] + P.V[a_]) / lu.K, saut=saut, pli=pli, mm=L * 1000, noeud=P.noeud[ta], normale=(G[ta] + G[tb]) / 2)


def vues(P, m, oeil=lu.OEIL):
    """Aretes tournees vers l'oeil du pilote (sans chercher ce qui les cache)."""
    d = np.asarray(oeil, float) - m["place"]; return (d * m["normale"]).sum(1) > 0


def endroits(P, m, q, case=4.0, n=30):
    """Regroupe les aretes retenues par cases de H : [longueur mm, pire angle, nombre, centre, noeud]."""
    if not q.any(): return []
    p = m["place"][q]; c = np.floor(p / case).astype(int); _, i = np.unique(np.c_[c, m["noeud"][q]], axis=0, return_inverse=True); i = i.ravel(); R = []
    for k in range(i.max() + 1):
        s = np.flatnonzero(i == k); a = np.maximum(m["saut"][q][s], 0); R.append(dict(mm=round(float(m["mm"][q][s].sum())), saut=round(float(a.max()), 1), pli=round(float(m["pli"][q][s].max()), 1), aretes=len(s), place=[round(float(v), 1) for v in np.average(p[s], axis=0, weights=m["mm"][q][s])], noeud=P.noeuds[m["noeud"][q][s[0]]]))
    return sorted(R, key=lambda r: -r["mm"] * max(r["saut"], r["pli"] / 3))[:n]


def tout(P, zones=("coque", "plafond"), cartes=None, seuil=3.0):
    R = {}; inv = {v: k for k, v in lu.ZONE_DE.items()}
    for z in zones:
        nom = inv[z]; S = np.flatnonzero(np.isin(P.mat, [i for i, x in enumerate(P.mats) if x.split("__")[0] == nom])); im = None; f = os.path.join(cartes or os.path.join(P.dossier, "texture"), nom + "_NORM.png")
        if cartes != "non" and os.path.exists(f):            # seulement la carte de cet export : une autre mise a plat ne voudrait rien dire ; une palette provisoire de 256 non plus
            im = carte(f); im = im if im.shape[0] >= 1024 else None
        m = mesure(P, S, im, seuil); v = vues(P, m); s = m["saut"] > seuil; c = ~s & (m["pli"] > 9) & (m["mm"] > 12); R[z] = dict(triangles=len(S), avec_carte=im is not None, saut_m=round(float(m["mm"][s & v].sum()) / 1000, 2), saut_m_partout=round(float(m["mm"][s].sum()) / 1000, 2), pire=round(float(m["saut"].max()), 1) if len(m["saut"]) else 0, cassure_m=round(float(m["mm"][c & v].sum()) / 1000, 2), aretes_m=round(float(m["mm"].sum()) / 1000, 1), sauts=endroits(P, m, s & v), cassures=endroits(P, m, c & v))
    return R


if __name__ == "__main__":
    t = time.time(); a = [x for x in sys.argv[1:] if "=" not in x]; o = dict(x.split("=", 1) for x in sys.argv[1:] if "=" in x); P = lu.charge(a[0] if a else None); P = lu.avec_coque(P) if o.get("coque") == "travail" else P; R = tout(P, o.get("zones", "coque,plafond").split(","), o.get("cartes"), float(o.get("seuil", 3))); f = os.path.join(lu.ICI, "assemblage", "facettes_jeu.json"); json.dump(R, open(f + ".neuf", "w", encoding="utf-8"), ensure_ascii=False, indent=1); os.replace(f + ".neuf", f)
    for z, r in R.items():
        print("== %s : %d triangles, %s ; sauts de plus de %s degres : %.2f m tournes vers le pilote (%.2f m partout, pire %.1f) ; cassures : %.2f m ; %.1f m d'aretes douces" % (z, r["triangles"], "avec sa carte de normales" if r["avec_carte"] else "normales de la maille seules", o.get("seuil", 3), r["saut_m"], r["saut_m_partout"], r["pire"], r["cassure_m"], r["aretes_m"]))
        for k in ("sauts", "cassures"):
            print("  " + k)
            for e in r[k][:int(o.get("n", 16))]: print("    %5d mm, saut %4.1f, pli %4.1f, %3d aretes, vers x %6.1f y %6.1f a %7.1f  %s" % (e["mm"], e["saut"], e["pli"], e["aretes"], *e["place"], e["noeud"]))
    print("%.1f s" % (time.time() - t))
