# -*- coding: utf-8 -*-
"""Choisit la repartition des os, ajuste, range les formes dans gb23/mouv_gb23_cable.npz (ou dans le fichier donne en argument). Les cles du rouleau, du cable alternatif et de la correction de pente sont gardees.
Anneaux : trois par intervalle entre deux os, plus deux a la sortie du presse-etoupe ; os_anneaux = rang de l'os + poids de l'os suivant, les poids memes qui servent a l'ajustement. Remplace ecrit_poids.py et ajoute_anneaux.py."""
from ajuste import *
SORTIE = sys.argv[1] if len(sys.argv) > 1 else FD_NPZ
M_, K1, K2 = 13, 3, 3; sk = repartition(24, 31, M_)
O, m, base, vr = tous(sk, M_, True, k1=K1, k2=K2, lin=True); bilan("retenu", m, vr); q = np.array([[C._quat(M[:3, :3]) for M in E] for E in O])
for i in range(1, len(q)): s_ = np.sign((q[i] * q[i - 1]).sum(1)); q[i] *= np.where(s_ == 0, 1, s_)[:, None]
ROUL = {k: v for k, v in np.load(FD_NPZ).items() if k.startswith(('rouleau', 'arche', 'alt', 'poids'))}
s, j, w = base["s"], base["j"], base["w"]; n_ = np.array([.5 * (s[1] + s[2]), .5 * (s[2] + s[3])]); o = np.r_[j + w, (sk[0] - n_) / (sk[0] - sk[1])]; s = np.r_[s, n_]; r = np.argsort(-s); s, o = s[r], o[r]
P1, D1 = cible(S[-1][0], S[-1][3], S[-1][2], s); L = np.array([x[1] for x in S])
np.savez_compressed(SORTIE, v=np.arange(101) / 100, x=O[:, :, :3, 3].astype(np.float32), q=q.astype(np.float32), s_os=sk, s_anneaux=s, os_anneaux=o, anneaux=P1, tangentes=D1, longueur=L + GUIDE, guide=GUIDE, fond=FOND, **ROUL); print("ecrit", SORTIE, os.path.getsize(SORTIE))
