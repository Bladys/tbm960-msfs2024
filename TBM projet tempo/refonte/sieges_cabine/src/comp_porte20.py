# -*- coding: utf-8 -*-
"""Meme point de vue que la photo 20 (vrai 960, siege arriere vu de la porte) : camera calee sur le hublot R4 et quelques coins du siege, puis comparaison cote a cote."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from lumiere import *
from cote_a_cote_outil import cote
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
from scipy.spatial import ConvexHull
O = MOI + "images/"; ph = Image.open(T + "cockpit_d/cabine/images/20_aopa_siege_arriere_porte.jpg").convert("RGB")
d = Modele(P + "model/TBM960_FUSELAGE_LOD0.gltf"); V = np.concatenate([X for n, _, _, X, I in d.morceaux() if n == "VITRE_HUBLOT_R4"]); h = ConvexHull(V[:, [2, 1]]).vertices; b = V[h]; C3 = np.concatenate([b[i] + (b[(i + 1) % len(b)] - b[i]) * np.linspace(0, 1, 5, endpoint=False)[:, None] for i in range(len(b))])
cad = np.array([(165, 660), (250, 665), (340, 700), (372, 760), (355, 880), (320, 960), (260, 985), (180, 975), (125, 940), (112, 890), (125, 780), (145, 690)], float)
A3 = np.array([(.35, .54, -6.10), (-.14, .54, -6.10), (.476, -.03, -5.86), (.476, -.18, -5.47), (.476, -.12, -5.43)]); A2 = np.array([(1120, 567), (600, 742), (1120, 1640), (575, 2135), (365, 1960)], float)
def proj(p, X): R = Rot.from_rotvec(p[3:6]).as_matrix(); c = (np.atleast_2d(X) - p[:3]) @ R.T; z = np.maximum(c[:, 2], .05); return np.c_[p[6] * c[:, 0] / z + 675, p[6] * c[:, 1] / z + 1200], c[:, 2]
err = lambda p: np.r_[((proj(p, A3)[0] - A2) / 40).ravel(), np.linalg.norm(cad[:, None] - proj(p, C3)[0][None], axis=2).min(1) / 20, (p[6] - 1400) / 500]
best = None
for C in ((1.1, 0, -4.8), (1.3, .1, -4.6), (.9, -.1, -4.9)):
    a = np.array((.2, .1, -5.9)) - C; a /= np.linalg.norm(a); r = np.cross(a, (0, 1., 0)); r /= np.linalg.norm(r); o = least_squares(err, np.r_[C, Rot.from_matrix(np.stack([r, np.cross(a, r), a])).as_rotvec(), 1400], loss="soft_l1", max_nfev=300)
    if best is None or o.cost < best.cost: best = o
p = best.x; print("camera", p[:3].round(3), "focale %.0f" % p[6], "ecarts", np.linalg.norm(proj(p, A3)[0] - A2, axis=1).round(0), np.linalg.norm(cad[:, None] - proj(p, C3)[0][None], axis=2).min(1).round(0))
R = Rot.from_rotvec(p[3:6]).as_matrix(); K = np.r_[p[:3], R[2], R[0], 1200 / p[6]].astype(np.float32)      # position, avant, droite, tangente verticale
S = charge(["FUSELAGE"], scene.OUVERT, lambda n, m: not n.startswith(("IMMAT", "GPU_CABLE", "CABLE_PP", "RAMPE", "ESC_BARRES")))
a, Q, X = rend(S, K, 675, 1200, O + "cabine_porte_meme_vue.png", x2=2, cle=(.6, .6, .5), force=.5, expo=1.7, fond=(.5, .6, .75))
cote([("NOUS, cabine 0.7.0, siege arriere gauche", a), ("VRAI TBM 960 (AOPA, 2022, F-HAHF)", ph)], O + "comp_cabine_porte_vrai960.png", 1200)
