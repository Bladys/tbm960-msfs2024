# -*- coding: utf-8 -*-
"""Trous et pieces perdues dans les niveaux de detail du moteur et du capot : chaque niveau est compare au niveau 0, pixel par pixel, a la distance ou le jeu l'affiche. Ni Blender ni carte graphique.
    python niveaux_vus.py <dossier model> [rapport.json] [images=<dossier>] [cote=900]
Pour chaque niveau : part des pixels du moteur ou l'on voit le vide a travers (jour), part ou la surface a recule de plus de trois centimetres (piece disparue), portes ouvertes et fermees, huit places autour du nez, oeil a 1,70 m du sol. Code 6 si un niveau 1 ou 2 laisse plus de 5 pixels de jour sur 10 000."""
import sys, os, json, math, subprocess, tempfile
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(os.path.dirname(ICI), "avion", "src"); sys.path.insert(0, S)
import numpy as np
from gltf_np import Modele
A = [a for a in sys.argv[1:] if "=" not in a]; O = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); MODELE = A[0]; N = int(O.get("cote", 900)); IN = .0254; CENTRE = np.array([0, -.05, -.95])      # milieu du compartiment, metres : x gauche, y haut, z nez
DIST = {1: (8.0, 10.0, 13.0), 2: (18.0, 25.0), 3: (45.0,)}; TMP = O.get("images", MODELE); os.makedirs(TMP, exist_ok=True)


def charge(k, portes):
    X, D = [], []
    for m in ("MOTEUR", "CAPOT"):
        f = os.path.join(MODELE, "TBM960_%s_LOD%d.gltf" % (m, k))
        for n, _, ma, P, I in Modele(f).morceaux({"CAPOT_PORTE_G": 3.34 * portes, "CAPOT_PORTE_D": 3.34 * portes} if m == "CAPOT" and portes and k < 4 else None):
            if "COLLISION" in ma.get("name", "") or n.startswith("MOTEUR_PUITS") and portes: continue
            if m == "MOTEUR" and not portes and not n.startswith(("MOTEUR_PUITS", "MOTEUR_OUVERTURES", "ARBRE")): continue      # portes fermees, le jeu cache le compartiment
            X.append(P[I]); D.append(np.full(len(I), bool(ma.get("doubleSided")), np.uint8))
    f = os.path.join(os.path.dirname(os.path.abspath(MODELE)), "pieces_export.npz")      # la virole du fuselage, que le vrai fuselage remplace : elle cache le bord de la cloison pare-feu, a tous les niveaux
    if os.path.exists(f): z = np.load(f); T = z["X"][np.isin(z["piece"], [i for i, n in enumerate(z["noms"]) if str(n).startswith("VIROLE_AR")])]; X.append(np.stack([T[..., 0], T[..., 2], -T[..., 1]], -1)); D.append(np.ones(len(T), np.uint8))
    return np.concatenate(X), np.concatenate(D)


def photos(X, d, C):
    t = os.path.join(TMP, "_niv_%d" % os.getpid()); open(t + ".tri", "wb").write(np.int32(len(X)).tobytes() + np.ascontiguousarray(X, np.float32).tobytes()); d.tofile(t + ".drap"); R = []
    for c in C:
        open(t + ".cam", "wb").write(np.int32(1).tobytes() + np.float32(c).tobytes()); r = subprocess.run([os.path.join(S, "rayons_moteur.exe"), "photos", t + ".tri", t + ".drap", t + ".s", t + ".cam", str(N), "6", "1"], capture_output=True, text=True, encoding="cp850"); assert r.returncode == 0, r.stdout + r.stderr; z = np.fromfile(t + ".s", np.float32).reshape(N, N, 4); R.append(np.where(z[..., 0] >= 0, z[..., 3], np.inf))
    for e in (".tri", ".drap", ".cam", ".s"): os.path.exists(t + e) and os.remove(t + e)
    return np.array(R)


def cameras(dist):
    L = []
    for a in (90, 60, 35, 10, -10, -35, -60, -90):      # azimut depuis le nez, positif a gauche
        o = CENTRE + dist * np.array([math.sin(math.radians(a)), 0, math.cos(math.radians(a))]); o[1] = -.35 + dist * .02; f = CENTRE - o; f /= np.linalg.norm(f); r = np.cross(f, (0, 1., 0)); r /= np.linalg.norm(r); L.append(np.r_[o, f, r, 1.25 / dist])
    return L


def bord(m):      # pixels voisins du vide : le contour bouge toujours d'un pixel
    b = m.copy(); b[:, 1:] |= m[:, :-1]; b[:, :-1] |= m[:, 1:]; b[:, :, 1:] |= m[:, :, :-1]; b[:, :, :-1] |= m[:, :, 1:]; return b


if __name__ == "__main__":
    B, mauvais = [], 0
    for portes in (1, 0):
        X0, d0 = charge(0, portes)
        for k, D in DIST.items():
            Xk, dk = charge(k, portes)
            for dist in D:
                C = cameras(dist); a, b = photos(X0, d0, C), photos(Xk, dk, C); plein = np.isfinite(a); coeur = ~bord(bord(~plein)); jour = coeur & ~np.isfinite(b); recul = coeur & np.isfinite(b) & (b - a > .03); n = max(1, plein.sum()); j, r = 1e4 * jour.sum() / n, 100 * recul.sum() / n; pire = int(np.argmax(jour.sum((1, 2)))); mauvais += j > 5 and k < 3
                B.append(dict(niveau=k, portes="ouvertes" if portes else "fermees", metres=dist, jour_pour_10000=round(float(j), 2), recul_pour_cent=round(float(r), 2))); print("niveau %d, portes %-8s, %4.0f m : jour %6.2f pixels sur 10 000 (place %d), surface reculee de plus de 3 cm %5.2f %%" % (k, B[-1]["portes"], dist, j, pire, r), flush=True)
                if "images" in O:
                    from PIL import Image
                    im = np.zeros((N, 2 * N, 3), np.uint8); g = lambda z: np.where(np.isfinite(z), np.clip(235 - 60 * (z - dist + 1.2), 20, 235), 0).astype(np.uint8); im[:, :N] = g(a[pire])[..., None]; q = np.repeat(g(b[pire])[..., None], 3, 2); q[jour[pire]] = (255, 0, 0); q[recul[pire]] = (255, 170, 0); im[:, N:] = q; Image.fromarray(im).save(os.path.join(TMP, "niveau%d_%s_%dm.png" % (k, B[-1]["portes"], dist)))
    if len(A) > 1: json.dump(B, open(A[1], "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("niveaux : %s" % ("bons" if not mauvais else "%d cas avec trop de jour" % mauvais)); sys.exit(6 if mauvais else 0)
