# -*- coding: utf-8 -*-
"""Vues quasi orthogonales (oeil a 400 m) par le lanceur de rayons du dossier allege (lecture seule), profondeur en pouces.
Fonction prof(P, dirvue, centre, demi, large, haut) -> profondeur (pouces, le long de la vue), triangle."""
import os, subprocess, sys
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/allege")
import numpy as np
RAY = "H:/TBM 980/TBM 960/TBM projet tempo/allege/rayons.exe"; TRAV = "H:/TBM 980/TBM 960/TBM projet tempo/collisions/travail"
VUES = {"gauche": ((-1, 0, 0), (0, 1, 0)), "droite": ((1, 0, 0), (0, 1, 0)), "dessus": ((0, -1, 0), (0, 0, 1)), "dessous": ((0, 1, 0), (0, 0, 1)), "face": ((0, 0, -1), (0, 1, 0)), "arriere": ((0, 0, 1), (0, 1, 0))}


def prof(P, vue, centre, demi, large, haut, deux=False, nom="v", drap=None):
    """P : n x 9 en pouces ; vue : nom ou (direction, haut) ; centre en pouces ; demi : demi-hauteur visee, en pouces. Rend D (haut x large), T."""
    d, h = VUES[vue] if isinstance(vue, str) else vue; d = np.asarray(d, float); d /= np.linalg.norm(d); h = np.asarray(h, float); r = np.cross(d, h); r /= np.linalg.norm(r); L = 4000.0; c = np.asarray(centre, float)
    o = c - d * L; g = demi / L; Q = (P.reshape(-1, 3) - o) * 0.0254      # l'oeil a l'origine : garde la precision des flottants
    # change de repere : axe -z = vue
    R = np.stack([r, np.cross(r, d), -d]); Q = (Q @ R.T).reshape(-1, 9).astype(np.float32); f = os.path.join(TRAV, "%s_%d" % (nom, os.getpid()))
    # les distances valent environ 100 m : float32 donne 8 micrometres
    with open(f + ".tri", "wb") as s: s.write(np.int32(len(Q)).tobytes()); s.write(Q.tobytes())
    (np.full(len(Q), 1 if deux else 0, np.uint8) if drap is None else drap.astype(np.uint8)).tofile(f + ".drap")
    K = np.float32([[0, 0, 0, 0, 0, -1, 1, 0, 0, g]]); open(f + ".cam", "wb").write(np.int32(1).tobytes() + K.tobytes())
    p = subprocess.run([RAY, "image", f + ".tri", f + ".drap", f + ".im", f + ".cam", "%dx%d" % (large, haut), "4", "0"], capture_output=True, text=True, encoding="cp850"); assert p.returncode == 0, p.stderr
    X = np.fromfile(f + ".im", np.float32).reshape(haut, large, 4)
    for e in (".tri", ".drap", ".cam", ".im"): os.remove(f + e)
    T = X[..., 0].astype(int); yy, xx = np.mgrid[0:haut, 0:large]; sx = ((xx + .5) / large * 2 - 1) * g * large / haut; sy = (1 - (yy + .5) / haut * 2) * g; D = X[..., 3] / np.sqrt(1 + sx ** 2 + sy ** 2) / 0.0254 - L
    return np.where(T >= 0, D, np.inf), T
