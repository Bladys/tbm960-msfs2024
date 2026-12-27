# -*- coding: utf-8 -*-
"""Allegement d'un module entier par reduction.exe (source reduction.cs, a cote) : soudure des pieces, ilots d'image, appel de l'outil. numpy seul.

soude() puis allege(). On ne soude jamais deux pieces de deux noeuds differents : elles bougent l'une par rapport a l'autre."""
import os, subprocess, tempfile
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__)); OUTIL = os.path.join(ICI, "reduction.exe"); SOUDE = 2e-5
CSC = r"C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe"


def outil(nom="reduction"):
    """compile l'outil s'il manque ou si sa source a change."""
    s, e = os.path.join(ICI, nom + ".cs"), os.path.join(ICI, nom + ".exe")
    if not os.path.exists(e) or os.path.getmtime(e) < os.path.getmtime(s): subprocess.run([CSC, "-nologo", "-o+", "-platform:x64", "-out:" + e, s], check=True)
    return e


def reunis(n, E):
    """numero de groupe (le plus petit element) de chacun des n elements relies par les paires E."""
    l = np.arange(n)
    while len(E):
        m = np.minimum(l[E[:, 0]], l[E[:, 1]]); q = l.copy(); np.minimum.at(q, l[E[:, 0]], m); np.minimum.at(q, l[E[:, 1]], m)
        while True:
            r = q[q]
            if (r == q).all(): break
            q = r
        if (q == l).all(): break
        l = q[l]
    return l


def soude(P, C, groupe, tol=SOUDE):
    """triangles sur des sommets uniques par noeud et par place ; deux quadrillages decales : aucune paire confondue n'est manquee au bord d'un carreau."""
    cs = np.unique(np.c_[np.repeat(groupe, 3), C.reshape(-1)], axis=0, return_inverse=True); s, k = cs[0], cs[1].reshape(-1); X = P[s[:, 1]].astype(float); liens = []
    for d in (0.0, .5):
        c = np.floor(X / tol + d).astype(np.int64); o = np.lexsort((c[:, 2], c[:, 1], c[:, 0], s[:, 0])); y = np.c_[s[o, 0], c[o]]; memes = (y[1:] == y[:-1]).all(1); liens.append(np.c_[o[:-1][memes], o[1:][memes]])
    r = reunis(len(s), np.vstack(liens)); u, j = np.unique(r, return_inverse=True); return X[u], j.reshape(-1)[k].reshape(-1, 3)


def ilots(C, U, piece):
    """numero d'ilot d'image de chaque triangle : triangles d'une piece relies par une arete aux memes sommets et aux memes uv."""
    k = np.unique(np.c_[np.repeat(piece, 3), C.reshape(-1), np.round(U.reshape(-1, 2) * 65536).astype(np.int64)], axis=0, return_inverse=True)[1].reshape(-1, 3); n = len(C); a = np.vstack([k[:, (0, 1)], k[:, (1, 2)], k[:, (2, 0)]]); a.sort(1); t = np.tile(np.arange(n), 3); o = np.lexsort((a[:, 1], a[:, 0])); m = (a[o][1:] == a[o][:-1]).all(1); return np.unique(reunis(n, np.c_[t[o][:-1][m], t[o][1:][m]]), return_inverse=True)[1].reshape(-1)


def coupes(T, garde):
    """part du poids de bord de chaque arete des triangles gardes : 1, ou .05 si le triangle voisin existait et a ete laisse parce que personne ne le voit."""
    n = int(T.max()) + 1; c = lambda t: np.sort(np.stack([t[:, (0, 1)], t[:, (1, 2)], t[:, (2, 0)]], 1), 2) @ np.array([n, 1], np.int64); return np.where(np.isin(c(T[garde]), c(T[~garde])), .05, 1.0)


def morceaux(T):
    """numero de morceau de chaque triangle (triangles relies par un sommet soude)."""
    n = int(T.max()) + 1; return np.unique(reunis(n, np.vstack([T[:, :2], T[:, 1:]]))[T[:, 0]], return_inverse=True)[1].reshape(-1)


def allege(X, T, N, U, case, exigence=None, part_couture=None, part_bord=None, dossier=None, **options):
    """X, T : sommets soudes (metres) et triangles ; N, U : normales (t, 9) et uv (t, 6) des coins ; case : piece et ilot d'image ; exigence : 4 = ecart permis deux fois plus petit ; part_couture, part_bord : parts des poids, par triangle et par arete.
    options : cible (triangles), ecart (mm), bord, couture, image, pli, normale, fils (voir reduction.cs). Rend sommets, normales, uv, triangles, triangle d'origine de chacun, glissement de l'image, ecart atteint (mm)."""
    v, T = np.unique(T, return_inverse=True); X, T = X[v], T.reshape(-1, 3); n = len(T); d = dossier or tempfile.gettempdir(); os.makedirs(d, exist_ok=True); a, b = [os.path.join(d, "reduction_%d_%s.bin" % (os.getpid(), x)) for x in "es"]; un = lambda x, k: np.ones(n * k) if x is None else x
    with open(a, "wb") as f:
        for x, t in ((np.array([len(X), n]), "<i4"), (X, "<f8"), (T, "<i4"), (N, "<f4"), (U, "<f4"), (case, "<i4"), (un(exigence, 1), "<f4"), (un(part_couture, 1), "<f4"), (un(part_bord, 3), "<f4")): f.write(np.ascontiguousarray(x, dtype=t).tobytes())
    r = subprocess.run([outil(), "allege", a, b] + ["%s=%g" % (k, v) for k, v in options.items()], capture_output=True, text=True)
    if r.returncode: raise SystemExit("ECHEC de reduction.exe : " + r.stdout + r.stderr)
    z = open(b, "rb").read(); nv, nt = np.frombuffer(z, "<i4", 2); o = [8]; os.remove(a); os.remove(b)

    def lit(t, k, l): v = np.frombuffer(z, t, k * l, o[0]); o[0] += v.nbytes; return (v.reshape(-1, l) if l > 1 else v).copy()
    return dict(P=lit("<f4", nv, 3), N=lit("<f4", nv, 3), U=lit("<f4", nv, 2), T=lit("<i4", nt, 3), source=lit("<i4", nt, 1), glisse=lit("<f4", nt, 1), ecart=float(lit("<f4", 1, 1)[0]), texte=r.stdout.strip())


def proches(X, case, P, N, voulue=None, normale=50, fils=6, dossier=None):
    """triangle de X (n, 3, 3), en metres, le plus proche de chaque point P oriente par N, dans la case voulue (None : partout) ; un ecart d'orientation compte comme de la distance (normale, mm). Rend triangle, poids (k, 3), distance (m)."""
    d = dossier or tempfile.gettempdir(); a, b = [os.path.join(d, "proches_%d_%s.bin" % (os.getpid(), x)) for x in "es"]; v = np.full(len(P), -1) if voulue is None else voulue
    with open(a, "wb") as f:
        for x, t in ((np.array([len(X), len(P)]), "<i4"), (np.asarray(X) * 1000, "<f4"), (case, "<i4"), (np.c_[np.asarray(P) * 1000, N], "<f4"), (v, "<i4")): f.write(np.ascontiguousarray(x, dtype=t).tobytes())
    r = subprocess.run([outil(), "proches", a, b, "normale=%g" % normale, "fils=%d" % fils], capture_output=True, text=True)
    if r.returncode: raise SystemExit("ECHEC de reduction.exe : " + r.stdout + r.stderr)
    z = open(b, "rb").read(); os.remove(a); os.remove(b); n = len(P); w = np.frombuffer(z, "<f4", 4 * n, 4 * n).reshape(-1, 4); return np.frombuffer(z, "<i4", n).copy(), w[:, :3].astype(float), w[:, 3] / 1000.0


def ecarts(A, B, points=40000, fils=6, dossier=None):
    """distance en mm de points pris au hasard sur A (n, 3, 3) jusqu'a la surface B."""
    d = dossier or tempfile.gettempdir(); f = [os.path.join(d, "ecart_%d_%s.tri" % (os.getpid(), x)) for x in "ab"]
    for x, y in zip(f, (A, B)): open(x, "wb").write(np.array([len(y)], "<i4").tobytes() + np.ascontiguousarray(y, "<f4").tobytes())
    r = subprocess.run([outil(), "ecart"] + f + [str(points), str(fils)], capture_output=True, text=True).stdout.strip()
    for x in f: os.remove(x)
    return r
