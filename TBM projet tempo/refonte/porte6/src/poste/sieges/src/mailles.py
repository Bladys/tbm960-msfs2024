# -*- coding: utf-8 -*-
"""mailles.py : des panneaux (siege.py) aux mailles basses : depliage sans etirement (ARAP), bouchons, miroir, controle de fermeture, ecriture npz pour Blender."""
import numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import splu
from noyau import *


# ------------------------------------------------------------------ depliage
def arap(V, F, uv0, it=30):
    """Depliage d'une nappe au plus pres des longueurs vraies (as-rigid-as-possible). V en mm -> uv en mm."""
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; e1 = b - a; l1 = np.linalg.norm(e1, axis=1); x = e1 / np.maximum(l1, 1e-12)[:, None]; n = np.cross(e1, c - a); A2 = np.linalg.norm(n, axis=1); y = np.cross(n / np.maximum(A2, 1e-12)[:, None], x); P = np.zeros((len(F), 3, 2)); P[:, 1, 0] = l1; P[:, 2, 0] = ((c - a) * x).sum(1); P[:, 2, 1] = ((c - a) * y).sum(1)
    cot = np.zeros((len(F), 3))
    for i in range(3):
        o, p, q = P[:, (i + 2) % 3], P[:, i], P[:, (i + 1) % 3]; u1, v1 = p - o, q - o; cot[:, i] = (u1 * v1).sum(1) / np.maximum(np.abs(u1[:, 0] * v1[:, 1] - u1[:, 1] * v1[:, 0]), 1e-9)      # angle oppose a l'arete (i, i+1)
    cot = np.clip(cot, .02, 50); n_ = len(V); I = np.concatenate([F[:, i] for i in range(3)]); J = np.concatenate([F[:, (i + 1) % 3] for i in range(3)]); W = np.concatenate([cot[:, i] for i in range(3)]) / 2; L = sp.coo_matrix((W, (I, J)), (n_, n_)); L = L + L.T; L = sp.diags(np.asarray(L.sum(1)).ravel()) - L; L = L.tolil(); L[0, :] = 0; L[0, 0] = 1; S = splu(L.tocsc()); uv = np.array(uv0, float)
    if np.cross(uv[F[:, 1]] - uv[F[:, 0]], uv[F[:, 2]] - uv[F[:, 0]]).sum() < 0: uv[:, 0] *= -1
    for _ in range(it):
        q = uv[F]; M = np.zeros((len(F), 2, 2))
        for i in range(3):
            d, e = P[:, (i + 1) % 3] - P[:, i], q[:, (i + 1) % 3] - q[:, i]; M += cot[:, i, None, None] * e[:, :, None] * d[:, None, :]
        ca, sa = M[:, 0, 0] + M[:, 1, 1], M[:, 1, 0] - M[:, 0, 1]; r = np.maximum(np.hypot(ca, sa), 1e-12); ca, sa = ca / r, sa / r; B = np.zeros((n_, 2))
        for i in range(3):
            d = (P[:, i] - P[:, (i + 1) % 3]) * (cot[:, i] / 2)[:, None]; Rd = np.stack([ca * d[:, 0] - sa * d[:, 1], sa * d[:, 0] + ca * d[:, 1]], 1); np.add.at(B, F[:, i], Rd); np.add.at(B, F[:, (i + 1) % 3], -Rd)
        B[0] = 0; uv = S.solve(B)
    s = np.linalg.svd(np.einsum("nij,njk->nik", np.stack([uv[F[:, 1]] - uv[F[:, 0]], uv[F[:, 2]] - uv[F[:, 0]]], 2), np.linalg.inv(np.stack([P[:, 1], P[:, 2]], 2) + 1e-12 * np.eye(2))), compute_uv=False); w = A2 / 2; o = np.argsort(s[:, 0]); s0 = np.interp(.98, np.cumsum(w[o]) / w.sum(), s[o, 0]); o = np.argsort(s[:, 1]); s1 = np.interp(.02, np.cumsum(w[o]) / w.sum(), s[o, 1]); return uv, np.array([s1, s0])


def deplie(p, kt=2, kq=2):
    """Coordonnees de texture (mm) d'un panneau, aux sommets de sa grille basse ; t monte suivant v."""
    libre = hasattr(p, "f"); T, Q, f = p.grille(1, 1) if libre else p.grille(kt, kq); V = p.F(T, Q); tri = np.vstack([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); g = np.linalg.norm(np.cross(V[tri[:, 1]] - V[tri[:, 0]], V[tri[:, 2]] - V[tri[:, 0]]), axis=1) > 1e-6; tri = tri[g]
    if libre: uv0 = p.depart(T, Q) if hasattr(p, "depart") else V[:, [2, 1]].copy()
    else: nT, nQ = len(np.unique(T)), len(np.unique(Q)); G = V.reshape(nT, nQ, 3); du = np.linalg.norm(np.diff(G, axis=1), axis=2).mean(0); dv = np.linalg.norm(np.diff(G, axis=0), axis=2).mean(1); uu, vv = np.meshgrid(np.r_[0, np.cumsum(du)], np.r_[0, np.cumsum(dv)], indexing="xy"); uv0 = np.stack([uu.ravel(), vv.ravel()], 1)
    us, inv = np.unique(tri, return_inverse=True); x, s = arap(V[us], inv.reshape(-1, 3), uv0[us]); uv = np.array(uv0); uv[us] = x; ref = V[:, 1] if libre and not hasattr(p, "depart") else T; ref = (ref - ref[us].mean()) / max(np.ptp(ref), 1e-9); d = np.array([((uv[us, 0] - uv[us, 0].mean()) * ref[us]).sum(), ((uv[us, 1] - uv[us, 1].mean()) * ref[us]).sum()]); d /= np.linalg.norm(d); uv = uv @ np.array([[d[1], d[0]], [-d[0], d[1]]]); uv -= uv[us].min(0)
    if libre: return uv, s
    ts, qs = np.unique(T), np.unique(Q); it, iq = np.searchsorted(ts, p.ts - 1e-9), np.searchsorted(qs, p.qs - 1e-9); return uv.reshape(nT, nQ, 2)[np.ix_(it, iq)].reshape(-1, 2), s


# ------------------------------------------------------------------ bouchon : polygone simple, par oreilles
def oreilles(P2):
    n = len(P2); I = list(range(n)); ar = 0.5 * np.sum(P2[:, 0] * np.roll(P2[:, 1], -1) - P2[:, 1] * np.roll(P2[:, 0], -1)); sg = 1 if ar > 0 else -1; T = []; cr = lambda a, b, c: ((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) * sg; garde = 0
    while len(I) > 3 and garde < 10000:
        garde += 1; best = None
        for k in range(len(I)):
            i, j, l = I[k - 1], I[k], I[(k + 1) % len(I)]; a, b, c = P2[i], P2[j], P2[l]; s = cr(a, b, c)
            if s <= 1e-9: continue
            if any(cr(a, b, P2[m]) > -1e-9 and cr(b, c, P2[m]) > -1e-9 and cr(c, a, P2[m]) > -1e-9 for m in I if m not in (i, j, l)): continue
            d = [np.linalg.norm(a - b), np.linalg.norm(b - c), np.linalg.norm(c - a)]; q = s / (max(d) ** 2 + 1e-9)
            if best is None or q > best[0]: best = (q, k, (i, j, l))
        if best is None: break
        T.append(best[2]); I.pop(best[1])
    if len(I) == 3: T.append(tuple(I))
    T = np.array(T, int); return T if sg > 0 else T[:, ::-1]


class Noeud:
    """Maille d'un noeud : sommets, faces (4 indices, triangle : -1), et par coin normale, uv, (t, q) ; par face panneau, cote (+1, -1)."""

    def __init__(s, nom): s.nom = nom; s.V, s.F, s.N, s.UV, s.TQ, s.PAN, s.COTE, s.DENS = [], [], [], [], [], [], [], []; s.k = 0; s.pan = []

    def panneau(s, p, bavard=True):
        T, Q, f = p.grille(); V = p.F(T, Q); N = p.Ns(T, Q) if hasattr(p, "Ns") else p.N(T, Q); uv, sv = (np.stack([Q * p.info["s"].larg / 2, T - p.info["s"].L], 1), np.ones((1, 2))) if p.genre == "sangle" else deplie(p) if p.genre != "cache" else (grossier(p), np.ones((1, 2))); i = len(s.pan); s.pan.append(p)
        for c in ((1, -1) if p.miroir else (1,)):
            v = V * np.array([c, 1, 1]); n = N * np.array([c, 1, 1]); g = f if c > 0 else f[:, ::-1]; s.V.append(v); s.F.append(g + s.k); s.k += len(v); s.N.append(n[g]); s.UV.append(uv[g]); s.TQ.append(np.stack([T[g], Q[g]], -1)); m = len(g); s.PAN += [i] * m; s.COTE += [c] * m; s.DENS += [p.densite] * m
        if bavard: print("  %-18s %4d faces x%d  etirement %.2f a %.2f" % (p.nom, len(f), 2 if p.miroir else 1, sv.min(), sv.max()))
        return s

    def bouchon(s, nom, boucle, normale, densite=.25, genre="cache"):
        """Ferme une ouverture : boucle de points (dans l'ordre), normale du bouchon."""
        P = np.asarray(boucle, float); P = P[np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-3]]; P = P[:-1] if np.linalg.norm(P[0] - P[-1]) < 1e-3 else P; n = u(np.array(normale, float)); x = u(np.cross((0, 1, 0) if abs(n[1]) < .9 else (0, 0, 1), n)); y = np.cross(n, x); q = np.stack([P @ x, P @ y], 1); T = oreilles(q); f = np.c_[T, np.full(len(T), -1)]; i = len(s.pan); s.pan.append(type("B", (), dict(nom=nom, genre=genre, F=None, miroir=False, densite=densite))()); s.V.append(P); g = f.copy(); g[f >= 0] += s.k; s.F.append(g); s.k += len(P); h = np.where(f < 0, 0, f); s.N.append(np.broadcast_to(n, h.shape + (3,)).copy()); s.UV.append(q[h] - q.min(0)); s.TQ.append(np.zeros(h.shape + (2,))); s.PAN += [i] * len(f); s.COTE += [1] * len(f); s.DENS += [densite] * len(f); return s

    def fermeture(s, nom, V, f, N, uv, tq, densite, genre, surface=None):
        """Ferme une ouverture par une surface ronde deja maillee (triangles), avec ses normales et son depliage."""
        i = len(s.pan); s.pan.append(type("B", (), dict(nom=nom, genre=genre, F=None, miroir=False, densite=densite, surface=staticmethod(surface)))()); f4 = np.c_[f, np.full(len(f), -1)]; h = np.where(f4 < 0, 0, f4); g = f4.copy(); g[f4 >= 0] += s.k; s.V.append(V); s.F.append(g); s.k += len(V); s.N.append(N[h]); s.UV.append(uv[h]); s.TQ.append(tq[h]); m = len(f); s.PAN += [i] * m; s.COTE += [1] * m; s.DENS += [densite] * m; return s

    def fini(s, soude=.02):
        """Soude les sommets confondus ; rend le dict de tableaux."""
        V, F = np.vstack(s.V), np.vstack(s.F); _, i, inv = np.unique(np.round(V / soude).astype(np.int64), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); g = np.where(F < 0, -1, inv[np.maximum(F, 0)]); N, UV, TQ, PAN, CO, DE = np.concatenate(s.N), np.concatenate(s.UV), np.concatenate(s.TQ), np.array(s.PAN), np.array(s.COTE), np.array(s.DENS); V = V[i]
        # quadrangles pinces -> triangles ; faces nulles retirees
        G, KN, KU, KT, KP = [], [], [], [], []
        for k, f in enumerate(g):
            c = [j for j in range(4) if f[j] >= 0]; c = [j for a, j in enumerate(c) if f[j] != f[c[a - 1]]]
            if len({f[j] for j in c}) < 3: continue
            c4 = c + [c[-1]] * (4 - len(c)); G.append([f[j] for j in c] + [-1] * (4 - len(c))); KN.append(N[k][c4]); KU.append(UV[k][c4]); KT.append(TQ[k][c4]); KP.append(k)
        KP = np.array(KP); s.d = dict(v=V, f=np.array(G), n=np.array(KN), uv=np.array(KU), tq=np.array(KT), pan=PAN[KP], cote=CO[KP], dens=DE[KP]); return s.d

    def controle(s):
        """Aretes ouvertes, aretes a plus de deux faces, sens."""
        E = {}
        for f in s.d["f"]:
            c = [i for i in f if i >= 0]
            for a, b in zip(c, c[1:] + c[:1]): E.setdefault((min(a, b), max(a, b)), []).append(a < b)
        ouv = [e for e, l in E.items() if len(l) == 1]; tr = [e for e, l in E.items() if len(l) > 2]; inv = [e for e, l in E.items() if len(l) == 2 and l[0] == l[1]]; nt = int((s.d["f"][:, 3] < 0).sum() + 2 * (s.d["f"][:, 3] >= 0).sum()); print("%-22s %5d sommets %5d faces %5d triangles ; aretes ouvertes %d, triples %d, sens %d" % (s.nom, len(s.d["v"]), len(s.d["f"]), nt, len(ouv), len(tr), len(inv))); s.ouv = ouv
        f, v = s.d["f"], s.d["v"]; t = np.vstack([f[:, :3], f[f[:, 3] >= 0][:, [0, 2, 3]]]); vol = (v[t[:, 0]] * np.cross(v[t[:, 1]], v[t[:, 2]])).sum() / 6; g = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); d = (u(g) * u(s.d["n"].mean(1))).sum(1); mal = {}
        for i, x in zip(s.d["pan"], d):
            if x < .2: mal.setdefault(s.pan[i].nom, []).append(round(float(x), 2))
        print("     volume %.1f litres ; normales contraires aux faces : %s" % (vol / 1e6, {k: (len(x), min(x)) for k, x in mal.items()})); return ouv, tr, inv


def grossier(p):
    """Coordonnees simples pour les faces cachees."""
    T, Q, f = p.grille(); V = p.F(T, Q); nt, nq = len(p.ts), len(p.qs); G = V.reshape(nt, nq, 3); du = np.linalg.norm(np.diff(G, axis=1), axis=2).mean(0); dv = np.linalg.norm(np.diff(G, axis=0), axis=2).mean(1); a, b = np.meshgrid(np.r_[0, np.cumsum(du)], np.r_[0, np.cumsum(dv)], indexing="xy"); return np.stack([a.ravel(), b.ravel()], 1)
