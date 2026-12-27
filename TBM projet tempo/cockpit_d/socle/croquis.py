# -*- coding: utf-8 -*-
"""croquis.py : image du poste exporte sans Blender (z-buffer en numpy, un seul fil, quelques secondes) : ce que le jeu recoit vraiment, faces de dos absentes, cartes 4K comprises.

python croquis.py <image.png> [dossier=<export>] [niveau=0] [oeil=11.4,25.2,-135] [cible=9,16,-113 | cap=0 site=-12] [champ=78] [taille=1280x720] [soleil=30,40 | soleil=non] [mode=jour|normales|gris|zones|dos] [seuls=CKP_COQUE,CKP_PLAFOND] [sans=...] [seuil=3 montre=facettes] [ombres=oui|non|2048] [coque=travail]
gris : tout en gris mat, pour juger les formes et les facettes ; zones : une couleur par zone, magenta ou l'on voit au travers ; dos : en rouge les faces vues par derriere (trous dans le jeu). Points en pouces H ; soleil=cap,hauteur en degres (cap 0 = devant, vers la droite du pilote)."""
import os, sys, time
import numpy as np
import lu
TEINTES = dict(coque=(.55, .50, .42), planche_centre=(.25, .30, .45), planche_cotes=(.30, .42, .30), console=(.45, .32, .30), volants=(.42, .42, .20), plafond=(.35, .25, .45), sieges=(.55, .38, .25))


def camera(oeil, cible=None, cap=0.0, site=0.0):
    o = np.asarray(oeil, float) * lu.K
    if cible is not None: f = np.asarray(cible, float) * lu.K - o
    else: c, s = np.radians(cap), np.radians(site); f = np.array([-np.sin(c) * np.cos(s), np.sin(s), np.cos(c) * np.cos(s)])
    f /= np.linalg.norm(f); d = np.cross(f, (0, 1, 0)); d /= np.linalg.norm(d); return o, np.array([d, np.cross(d, f), f])


def vise(P, o, F, champ, l, h, garde=None, dos=False, pres=.03):
    """Triangle vu par pixel (-1 : rien), et profondeur."""
    I = np.arange(len(P.T)) if garde is None else np.flatnonzero(garde); A = P.V[P.T[I]] - o; g = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); q = -(g * A.mean(1)).sum(1) > 0
    if not dos: I, A = I[q], A[q]
    B, r = lu._coupe(A @ F.T, pres); z = B[:, :, 2]; k = l / 2 / np.tan(np.radians(champ) / 2); X, Y = B[:, :, 0] / z * k + l / 2, h / 2 - B[:, :, 1] / z * k; v = (X.max(1) > 0) & (X.min(1) < l) & (Y.max(1) > 0) & (Y.min(1) < h); r, X, Y, z = r[v], X[v], Y[v], z[v]; p, w, t = lu.trame(X, Y, 1 / z, l, h); s = np.argsort(w, kind="stable"); W, T = np.zeros(l * h, np.float32), np.full(l * h, -1); W[p[s]] = w[s]; T[p[s]] = I[r[t[s]]]; return T, np.where(W > 0, 1 / np.maximum(W, 1e-9), np.inf), k


def poids(P, t, X):
    """Coordonnees barycentriques des points X dans leurs triangles t."""
    A = P.V[P.T[t]]; u, v, w = A[:, 1] - A[:, 0], A[:, 2] - A[:, 0], X - A[:, 0]; a, b, c, d, e = (u * u).sum(1), (u * v).sum(1), (v * v).sum(1), (w * u).sum(1), (w * v).sum(1); m = np.maximum(a * c - b * b, 1e-24); y, z = (c * d - b * e) / m, (a * e - b * d) / m; return np.stack([1 - y - z, y, z], 1)


def ombre(P, X, S, n=2048, biais=.0025):
    """Vrai si le soleil (direction S) atteint X ; vitres et gravures ouvertes."""
    S = np.asarray(S, float); a = np.cross(S, (0, 1, 0)); a /= np.linalg.norm(a); F = np.array([a, np.cross(a, S), S]); g = ~np.isin(P.mat, [i for i, m in enumerate(P.mats) if m in ("CKP_VERRE", "CKP_GRAVURES")]); A = P.V[P.T[g]] @ F.T; lo, hi = A[:, :, :2].min((0, 1)), A[:, :, :2].max((0, 1)); k = n / (hi - lo).max(); p, w, _ = lu.trame((A[:, :, 0] - lo[0]) * k, (A[:, :, 1] - lo[1]) * k, A[:, :, 2] + 100, n, n); Z = np.full(n * n, -1e9, np.float32); s = np.argsort(w, kind="stable"); Z[p[s]] = w[s]; Q = X @ F.T; r = np.zeros(len(X))
    for dx, dy in ((0, 0), (.7, .2), (-.2, .7), (-.7, -.2), (.2, -.7)): u, v = np.clip(((Q[:, 0] - lo[0]) * k + dx).astype(int), 0, n - 1), np.clip(((Q[:, 1] - lo[1]) * k + dy).astype(int), 0, n - 1); r += Q[:, 2] + 100 + biais > Z[v * n + u]
    return r / 5


CACHE = {}


def carte(P, nom):
    """Carte de l'export, reduite de moitie et gardee dans travail/cartes (la memoire et le temps de lecture sont comptes)."""
    f = os.path.join(P.dossier, "texture", nom)
    if f not in CACHE:
        CACHE[f] = None
        if os.path.exists(f):
            from PIL import Image
            Image.MAX_IMAGE_PIXELS = None; e = os.stat(f); g = os.path.join(lu.ICI, "travail", "cartes", "%s_%d_%d.npy" % (nom[:-4], e.st_size, int(e.st_mtime)))
            if not os.path.exists(g):
                im = Image.open(f); r = 2 if im.size[0] >= 4096 else 1; im = im.convert("RGBA" if "GRAVURES_ALBD" in nom else "RGB"); im = im.reduce(r) if r > 1 else im; np.save(g + ".neuf.npy", np.asarray(im)); os.replace(g + ".neuf.npy", g)
            CACHE[f] = np.load(g, mmap_mode="r")
    return CACHE[f]


def releve(im, uv):
    """Pixel le plus proche, moyenne de quatre."""
    h, l = im.shape[:2]; x, y = uv[:, 0] * l - .5, uv[:, 1] * h - .5; i, j = np.floor(x).astype(int), np.floor(y).astype(int); a, b = (x - i)[:, None], (y - j)[:, None]; g = lambda i, j: im[np.clip(j, 0, h - 1), np.clip(i, 0, l - 1)].astype(np.float32) / 255; return (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b


def lin(c): c = np.asarray(c, np.float32); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def tangentes(P, t, n):
    Y, W = P.V[P.T[t]], P.U[P.T[t]].astype(float); e1, e2, u1, u2 = Y[:, 1] - Y[:, 0], Y[:, 2] - Y[:, 0], W[:, 1] - W[:, 0], W[:, 2] - W[:, 0]; d = u1[:, 0] * u2[:, 1] - u2[:, 0] * u1[:, 1]; ok = np.abs(d) > 1e-14; d = np.where(ok, d, 1); T = (e1 * u2[:, 1:] - e2 * u1[:, 1:]) / d[:, None]; B = (e2 * u1[:, :1] - e1 * u2[:, :1]) / d[:, None]; T = T - n * (T * n).sum(1)[:, None]; T /= np.maximum(np.linalg.norm(T, axis=1), 1e-12)[:, None]; b = np.cross(n, T); return T, b * np.where((b * B).sum(1) < 0, -1, 1)[:, None], ok


def image(P, f, oeil=lu.OEIL, cible=None, cap=0.0, site=-12.0, champ=78.0, l=1280, h=720, soleil=(35, 38), mode="jour", seuls=None, sans=(), facettes=None, expo=1.0, portee="oui"):
    from PIL import Image
    o, F = camera(oeil, cible, cap, site); clair = [i for i, m in enumerate(P.mats) if m == "CKP_VERRE" or m in sans or seuls and m not in seuls]; grav = [i for i, m in enumerate(P.mats) if m == "CKP_GRAVURES"]; g = ~np.isin(P.mat, clair + grav); T, Z, k = vise(P, o, F, champ, l, h, g, dos=mode == "dos"); fond = np.array((1, 0, 1) if mode in ("zones", "dos") else (.62, .74, .92), np.float32); C = np.tile(fond, (l * h, 1)); i = np.flatnonzero(T >= 0); t = T[i]; x, y = i % l + .5, i // l + .5; R = np.stack([(x - l / 2) / k, (h / 2 - y) / k, np.ones(len(i))], 1); X = o + (R * Z[i][:, None]) @ F; w = poids(P, t, X); n = (P.N[P.T[t]] * w[..., None]).sum(1).astype(float); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; uv = (P.U[P.T[t]] * w[..., None]).sum(1); V = -(R @ F); V /= np.linalg.norm(V, axis=1)[:, None]; m = P.mat[t]; alb = np.full((len(i), 3), .35, np.float32); ao, ru, me = np.ones(len(i), np.float32), np.full(len(i), .55, np.float32), np.zeros(len(i), np.float32); em = np.zeros((len(i), 3), np.float32)
    if mode == "zones":
        z = {a: TEINTES.get(P.zone(a), (.5, .5, .5)) for a in np.unique(P.noeud[t])}; alb = np.array([z[a] for a in P.noeud[t]], np.float32)
    elif mode in ("jour", "normales"):
        for a in np.unique(m):
            q = np.flatnonzero(m == a); M = P.j["materials"][a]; nom = P.mats[a].split("__")[0]; c = carte(P, nom + "_ALBD.png")
            if nom.startswith("TBM960_ECRAN"): alb[q] = .004; ru[q] = .25; e = carte_ecran(nom); em[q] = lin(releve(e, uv[q])[:, :3]) * 1.1 if e is not None else .02; continue
            if c is not None: alb[q] = lin(releve(c, uv[q])[:, :3])
            c = carte(P, nom + "_COMP.png")
            if c is not None: v = releve(c, uv[q]); ao[q], ru[q], me[q] = v[:, 0], v[:, 1], v[:, 2]
            c = carte(P, nom + "_NORM.png")
            if c is not None and c.shape[0] >= 1024: T1, B1, ok = tangentes(P, t[q], n[q]); v = releve(c, uv[q])[:, :3] * 2 - 1; r = T1 * v[:, :1] + B1 * v[:, 1:2] + n[q] * v[:, 2:]; n[q] = np.where(ok[:, None], r / np.maximum(np.linalg.norm(r, axis=1), 1e-9)[:, None], n[q])
    if mode == "normales": C[i] = np.abs(n * .5 + .5)
    elif mode == "dos":
        A = P.V[P.T[t]]; gn = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); C[i] = np.where(((gn * V).sum(1) < 0)[:, None], (1, .05, .05), .25 + .5 * np.abs((n * V).sum(1))[:, None])
    else:
        ciel = .30 + .20 * n[:, 1]; c = alb * (1 - me[:, None]) * (ciel * ao)[:, None] * np.array((.95, 1, 1.08)); app = np.maximum((n * V).sum(1), 0) * .16 * ao; c = c + alb * (1 - me[:, None]) * app[:, None]
        r_ = 2 * (n * V).sum(1)[:, None] * n - V; fr = .04 + (1 - .04) * (1 - np.clip((n * V).sum(1), 0, 1)) ** 5 * (1 - ru) ** 2; sp = np.where(me[:, None] > .5, alb, fr[:, None]); c = c + sp * ((.25 + .30 * r_[:, 1]) * ao * (1 - .55 * ru))[:, None]
        if soleil is not None:
            a, b = np.radians(soleil[0]), np.radians(soleil[1]); S = np.array([-np.sin(a) * np.cos(b), np.sin(b), np.cos(a) * np.cos(b)]); s = np.maximum((n * S).sum(1), 0) * (ombre(P, X + n * .0015, S, 1024 if portee == "oui" else int(portee)) if portee != "non" else 1); H = V + S; H /= np.linalg.norm(H, axis=1)[:, None]; al = np.maximum(ru, .08) ** 2; nh = np.maximum((n * H).sum(1), 0); D_ = al ** 2 / np.maximum(np.pi * (nh ** 2 * (al ** 2 - 1) + 1) ** 2, 1e-6); c = c + (alb * (1 - me[:, None]) * 1.9 + sp * (D_ * .8)[:, None]) * s[:, None] * np.array((1.05, 1, .92))
        c = c * expo + em; C[i] = np.where(c <= .0031308, 12.92 * c, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
        if len(grav) and mode == "jour": _gravures(P, C, o, F, champ, l, h, Z, grav)
    if facettes is not None: C = trait(P, C, facettes, o, F, k, l, h, Z)
    Image.fromarray((np.clip(C, 0, 1) * 255 + .5).astype(np.uint8).reshape(h, l, 3)).save(f); return T.reshape(h, l)


def _gravures(P, C, o, F, champ, l, h, Z, grav):
    a = carte(P, "CKP_GRAVURES_ALBD.png")
    if a is None: return
    T, z, k = vise(P, o, F, champ, l, h, np.isin(P.mat, grav)); i = np.flatnonzero((T >= 0) & (z < Z + .0015)); t = T[i]; x, y = i % l + .5, i // l + .5; R = np.stack([(x - l / 2) / k, (h / 2 - y) / k, np.ones(len(i))], 1); w = poids(P, t, o + (R * z[i][:, None]) @ F); v = releve(a, (P.U[P.T[t]] * w[..., None]).sum(1)); q = v[:, 3:4]; C[i] = C[i] * (1 - q) + v[:, :3] * .8 * q


def carte_ecran(nom):
    from PIL import Image
    f = os.path.join(lu.D, "g3000", "captures", nom + ".png")
    if f not in CACHE: CACHE[f] = np.asarray(Image.open(f).convert("RGBA")) if os.path.exists(f) else None
    return CACHE[f]


def trait(P, C, m, o, F, k, l, h, Z):
    """Dessine en rouge (saut) et en jaune (cassure) les aretes de facettes_jeu.mesure retenues : m = [(p0, p1, couleur)]."""
    for a, b, c in m:
        n = 400; X = (a + (b - a) * np.linspace(0, 1, n)[:, None]) * lu.K - o; Y = X @ F.T; q = Y[:, 2] > .03; Y = Y[q]
        if not len(Y): continue
        x, y = (Y[:, 0] / Y[:, 2] * k + l / 2).astype(int), (h / 2 - Y[:, 1] / Y[:, 2] * k).astype(int); g = (x >= 0) & (x < l) & (y >= 0) & (y < h); i = y[g] * l + x[g]; C[i[Y[g, 2] < Z[i] + .004]] = c
    return C


if __name__ == "__main__":
    t = time.time(); f = sys.argv[1]; o = dict(x.split("=", 1) for x in sys.argv[2:]); num = lambda s: [float(v) for v in s.split(",")]; P = lu.charge(o.get("dossier"), int(o.get("niveau", 0))); P = lu.avec_coque(P) if o.get("coque") == "travail" else P; l, h = (int(v) for v in o.get("taille", "1280x720").split("x")); os.makedirs(os.path.dirname(os.path.abspath(f)), exist_ok=True); L = None
    if o.get("montre") == "facettes":
        import facettes_jeu as FJ; S = np.flatnonzero(np.isin(P.mat, [i for i, m in enumerate(P.mats) if m in (o.get("seuls") or "CKP_COQUE,CKP_PLAFOND").split(",")])); m = FJ.mesure(P, S); s = m["saut"] > float(o.get("seuil", 3)); c = ~s & (m["pli"] > 9) & (m["mm"] > 12); L = [(m["a"][i], m["b"][i], (1, .9, 0)) for i in np.flatnonzero(c)] + [(m["a"][i], m["b"][i], (1, 0, 0)) for i in np.flatnonzero(s)]
    image(P, f, num(o["oeil"]) if "oeil" in o else lu.OEIL, num(o["cible"]) if "cible" in o else None, float(o.get("cap", 0)), float(o.get("site", -12)), float(o.get("champ", 78)), l, h, None if o.get("soleil") == "non" else num(o.get("soleil", "35,38")), o.get("mode", "jour"), o["seuls"].split(",") if "seuls" in o and L is None else None, tuple(o.get("sans", "").split(",")), L, float(o.get("expo", 1)), o.get("ombres", "non" if o.get("mode") in ("gris", "zones") else "oui")); print("%s : %.1f s" % (f, time.time() - t))
