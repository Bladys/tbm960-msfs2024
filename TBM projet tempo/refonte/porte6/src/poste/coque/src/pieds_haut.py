# -*- coding: utf-8 -*-
"""pieds_haut.py ($PY) : ou prolonger le fond noir entre la ceinture et la casquette ? Nappe sur la peau (e -3) de s 15 a 33,5 ; par case, rayons recus d'en haut (yeux, dehors a travers les vitres) et d'en bas (sous la planche)."""
import sys, os, numpy as np; sys.argv = sys.argv[:1]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plafond_scene as PS, rendu, peau as K
IN = .0254; S = PS.scene(); n0 = len(S.P); nom = np.array([p["noeud"] for p in S.pieces], object); op = (S.C[:n0] != 2) & ~np.array([n.startswith(("SIE_", "VOL_")) for n in nom])[S.M]
s, a = np.arange(15, 34, 1.), np.arange(-112, -94.9, 1.); q = np.stack(np.meshgrid(s, a, indexing="ij"), -1).reshape(-1, 2); i = np.arange(len(q)).reshape(len(s), len(a)); A, B, C, D = (x.ravel() for x in (i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:])); f0 = np.r_[np.c_[A, B, C], np.c_[A, C, D]]; nc = len(A)
P = np.concatenate([K.point(q * [c, 1], np.full(len(q), -3.)) for c in (1, -1)]) * IN; f = np.r_[f0, f0 + len(q)]; S.P = np.r_[S.P, P[f]]; S.M = np.r_[S.M, np.full(len(f), len(S.pieces))]; S.pieces.append(dict(deux=True, noeud="NAPPE", module="NAPPE", mat="NAPPE")); o2 = np.r_[op, np.ones(len(f), bool)]; L = 1200
def tire(V):
    T = np.zeros(len(f))
    for o, v, ch in V: KK = np.asarray(rendu.regarde(tuple(np.array(o, float) * IN), tuple(np.array(v, float) * IN), ch), float); I = S.lance(o2, KK, L, L)[0]; h = I[I >= n0] - n0; T += np.bincount(h, minlength=len(f))
    T = T[:nc] + T[nc:2 * nc] + T[2 * nc:3 * nc] + T[3 * nc:]; return T.reshape(len(s) - 1, len(a) - 1).astype(int)
H = [((c * x, y, z), (c2 * 20, 12, -104), .8) for c in (1, -1) for c2 in (1, -1) for x, y, z in ((12.6, 22.3, -142.5), (12.6, 27, -128), (6, 24, -122), (18, 26, -125), (20, 45, -70), (70, 30, -100), (60, 45, -70), (2, 60, -100))]
B_ = [((c * x, y, z), (c2 * 21, 11, -104), 1.1) for c in (1, -1) for c2 in (1, -1) for x, y, z in ((10, -8, -119), (13, -3, -108), (8, 2, -122), (3, -5, -110))]
np.set_printoptions(linewidth=220); th, tb = tire(H), tire(B_); print("colonnes a", a[:-1].astype(int)); print("vu d'en haut"); [print(int(x), r) for x, r in zip(s, th)]; print("vu d'en bas"); [print(int(x), r) for x, r in zip(s, tb)]
