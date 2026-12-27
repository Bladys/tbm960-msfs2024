# -*- coding: utf-8 -*-
"""Cartes de profondeur du poste vues depuis un oeil : six faces de cube. python cartes.py -> travail/carte_<nom>.npz (indice de piece et distance, sans vitres et avec vitres)."""
import os, subprocess, sys, time
import numpy as np
import geo as G
N = 900
FACES = {"av": ((0, 0, 1), (-1, 0, 0)), "ga": ((1, 0, 0), (0, 0, 1)), "ar": ((0, 0, -1), (1, 0, 0)), "dr": ((-1, 0, 0), (0, 0, -1)), "ba": ((0, -1, 0), (-1, 0, 0)), "ha": ((0, 1, 0), (-1, 0, 0))}      # axe, droite de l'image


def rayons(P, F, cams, L, H, nom):
    """P (n,3,3) metres ; F drapeaux ; cams (k,10) : oeil, axe, droite, tangente du demi-angle vertical"""
    t = os.path.join(G.TRAV, "ry_%s_%d" % (nom, os.getpid())); open(t + ".tri", "wb").write(np.int32(len(P)).tobytes() + P.reshape(-1, 9).astype(np.float32).tobytes()); F.astype(np.uint8).tofile(t + ".drap"); R = []
    for K in cams:
        open(t + ".cam", "wb").write(np.int32(1).tobytes() + np.asarray(K, np.float32).tobytes()); p = subprocess.run([os.path.join(G.RAC, "poste", "outils", "rayons.exe"), "image", t + ".tri", t + ".drap", t + ".im", t + ".cam", "%dx%d" % (L, H), "4", "0"], capture_output=True, text=True, encoding="cp850"); assert p.returncode == 0, p.stderr
        R.append(np.fromfile(t + ".im", np.float32).reshape(H, L, 4).copy())
    for e in (".tri", ".drap", ".cam", ".im"): os.remove(t + e)
    return R


def scene(sans_poste=(), temps=None, ouvert=None, niv=0):
    """triangles, etiquettes (module/noeud/matiere), drapeaux : 1 deux faces ; verre a part"""
    P, L, E, V = [], [], [], []
    for mod, lod, tp in (("TBM960_FUSELAGE", niv, ouvert), ("TBM960_POSTE", 0, temps), ("TBM960_CAPOT", 1, None), ("TBM960_AILE_GAUCHE", 2, None)):
        for nom, mat, T in G.morceaux(mod, lod, tp, sans=("PANEL_COLLISION", "ISSUE_BAIE_MESH", "POSTE_MASQUE_VOLANT_G", "POSTE_MASQUE_VOLANT_D") + tuple(sans_poste)):
            E.append((mod, nom, mat)); P.append(T); L.append(np.full(len(T), len(E) - 1, np.int32)); V.append(np.full(len(T), any(k in mat for k in ("PARE_BRISE", "HUBLOT", "GLACE", "FUME", "ETIQUETTE")) or "ZONE" in mat or "COLLISION" in mat or "CLIC" in mat))
    return np.concatenate(P), np.concatenate(L), E, np.concatenate(V)


def cubes(P, L, sel, oeil, nom):
    cams = [np.r_[oeil, a, d, 1.0] for a, d in FACES.values()]; ids = np.flatnonzero(sel); R = rayons(P[sel], np.ones(sel.sum(), np.uint8), cams, N, N, nom); K, D = [], []
    for X in R: t = X[..., 0].astype(np.int64); q = t >= 0; k = np.full(t.shape, -1, np.int32); k[q] = L[ids[t[q]]]; K.append(k); D.append(np.where(q, X[..., 3], 1e9).astype(np.float32))
    return np.array(K), np.array(D)


def lit(K, dirs):
    """valeur de la carte (6,N,N) dans des directions quelconques"""
    d = np.asarray(dirs, float); d = d / np.linalg.norm(d, axis=-1, keepdims=True); best = np.full(d.shape[:-1], -9.); out = np.zeros(d.shape[:-1], K.dtype)
    for i, (a, r) in enumerate(FACES.values()):
        a, r = np.array(a, float), np.array(r, float); h = np.cross(r, a); c = d @ a; q = c > best; q &= c > 1e-6; u, v = (d @ r) / np.where(c > 1e-6, c, 1), (d @ h) / np.where(c > 1e-6, c, 1); q &= (np.abs(u) <= 1.0001) & (np.abs(v) <= 1.0001)
        x, y = np.clip(((u + 1) / 2 * N).astype(int), 0, N - 1), np.clip(((1 - v) / 2 * N).astype(int), 0, N - 1); out[q] = K[i][y[q], x[q]]; best[q] = c[q]
    return out


if __name__ == "__main__":
    t0 = time.time(); P, L, E, V = scene(); print(len(P), "triangles", "%.1f s" % (time.time() - t0)); yo = [i for i, e in enumerate(E) if "VOLANT_G" in e[1]]
    K0, D0 = cubes(P, L, ~V, G.OEIL, "c0"); K1, D1 = cubes(P, L, ~np.isin(L, yo) & ~np.isin(L, [i for i, e in enumerate(E) if "FUME" in e[2]]), G.OEIL, "c1")
    np.savez_compressed(os.path.join(G.TRAV, "carte_pilote.npz"), K0=K0, D0=D0, K1=K1, D1=D1, E=np.array(E)); print("%.1f s" % (time.time() - t0))
