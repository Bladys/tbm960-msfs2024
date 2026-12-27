# -*- coding: utf-8 -*-
"""Bilan chiffre du module cable, pour le compte rendu."""
from commun_cable import *
import mouv_gb23_cable as C, mouvement as K
n = C.N_OS; print("os :", n, "; longueur souple dehors (de la tole au bout du deuxieme anneau jaune) : 0 : %.0f mm ; 1 : %.0f mm ; fiche rigide %.0f mm de plus" % (C.dehors(0) * 25.4, C.dehors(1) * 25.4, C.LF * 25.4))
print("abscisse des os depuis la fiche, mm :", np.round(np.asarray(C.S_OS) * 25.4).astype(int).tolist()); print("part de correction de pente :", np.round(C.POIDS_SOL, 3).tolist())
for v in (0.0, 1.0): P = np.array([np.asarray(m)[:3, 3] for m in C.poses(v)]) * 25.4; L = C.dehors(v) - C.GUIDE; print("cable %.0f : os (x, h, a) mm" % v, np.round(P).astype(int).tolist(), "; os sortis", int((np.asarray(C.S_OS) < L + .01).sum()))
F = C.fiche(1.0); print("fiche branchee : face avant (mm)", np.round(F[:3, 3] * 25.4).tolist(), "axe vers le cable", np.round(F[:3, 2], 3).tolist()); F = C.fiche(0.0); print("fiche rangee : face avant (mm)", np.round(F[:3, 3] * 25.4).tolist())
for k in ("rouleau_a", "rouleau_u", "rouleau_x", "arche_1", "arche_2"): P = C.ROULEAU[k] * 25.4; print(k, "long %.0f mm" % np.linalg.norm(np.diff(P, axis=0), axis=1).sum(), "h %.0f a %.0f" % (P[:, 1].min(), P[:, 1].max()))
P = C.ALTERNATIF * 25.4; print("alternatif long %.0f mm" % np.linalg.norm(np.diff(P, axis=0), axis=1).sum(), "h %.0f a %.0f" % (P[:, 1].min(), P[:, 1].max()), "; enfoncement du rouleau %.0f mm" % (C.ENFONCEMENT * 25.4))
t = sum(np.linalg.norm(np.diff(C.ROULEAU[k], axis=0), axis=1).sum() for k in C.ROULEAU) * .0254; print("cable montre a 1 : bac %.2f + dehors %.2f + fiche %.2f = %.2f m ; a 0 : %.2f m" % (t, C.dehors(1) * .0254, C.LF * .0254, t + (C.dehors(1) + C.LF) * .0254, t + (C.dehors(0) + C.LF) * .0254))
print("groupes :", {k: (g["anim"], g["parent"], np.round(np.array(g["origine"]) * 25.4).tolist()) for k, g in C.GROUPES.items()})
