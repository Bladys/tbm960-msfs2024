# -*- coding: utf-8 -*-
"""Deux anneaux de plus dans le premier intervalle (sortie du presse-etoupe), places sur la courbe branchee ; poids proportionnels, comme les autres anneaux de cet intervalle."""
from ajuste import *
Z_ = dict(np.load(FD_NPZ)); sk = Z_["s_os"]; s, P, D, o = (Z_[k] for k in ("s_anneaux", "anneaux", "tangentes", "os_anneaux")); assert len(s) == 71, len(s)
n_ = np.array([.5 * (s[1] + s[2]), .5 * (s[2] + s[3])]); X_ = S[-1]; P1, D1 = cible(X_[0], X_[3], X_[2], np.r_[s, n_]); print("anneaux deja ranges, ecart a la courbe :", np.abs(P1[:71] - P).max(), np.abs(D1[:71] - D).max())
s2 = np.r_[s, n_]; o2 = np.r_[o, (sk[0] - n_) / (sk[0] - sk[1])]; r = np.argsort(-s2); Z_.update(s_anneaux=s2[r], anneaux=P1[r].astype(P.dtype), tangentes=D1[r].astype(D.dtype), os_anneaux=o2[r]); np.savez_compressed(FD_NPZ, **Z_); print("anneaux", len(r), "abscisses mm", np.round(s2[r][:7] * 25.4).tolist(), "os", np.round(o2[r][:7], 3).tolist())
