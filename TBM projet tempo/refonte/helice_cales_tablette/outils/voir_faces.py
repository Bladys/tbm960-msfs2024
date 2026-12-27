# -*- coding: utf-8 -*-
"""Cherche les triangles visibles de l'helice sans Blender, sur la scene ecrite par construire.py avec VUES=ecrit (vus_scene.npz).
python voir_faces.py <dossier de travail> [px=60] [fils=6] [n=0]      ecrit <travail>/faces_vues.npz, relu par construire.py
Mesure : 1 108 yeux a 25, 45 et 90 cm de chaque decoupe du cone et de l'arriere, dans toutes les directions, nez du capot en place, a six calages ; nombre de pixels de chaque face, somme des vues (240 millions de pixels). Une face est gardee si elle couvre <px> pixels au moins ; ensuite on retire les autres pour de bon, on regarde de nouveau, et on rend toute face dont le manque couvre plus de <px> pixels.
n > 0 : releve aussi la part des directions d'ou chaque face est vue (faces_part.npz), long, pour information."""
import os, subprocess, sys, time
import numpy as np
D = sys.argv[1]; O = dict(a.split("=", 1) for a in sys.argv[2:]); n, fils, PX = int(O.get("n", 0)), int(O.get("fils", 6)), int(O.get("px", 200)); VUS = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/outils/vus.exe"; T0 = time.time()
Z = np.load(os.path.join(D, "vus_scene.npz")); cles, pales, fige, nf, CAL, K = (Z[k] for k in ("cles", "pales", "fige", "faces", "calages", "cam")); S = [(Z["T%d" % i], Z["P%d" % i], Z["Q%d" % i]) for i in range(len(CAL))]; NP = len(cles); NF = dict(zip(cles, nf)); meca = np.array([k for k in range(NP) if k not in fige]); f = os.path.join(D, "rayons_tmp"); cam = os.path.join(D, "rayons_tmp.cam")


def rayons(mode, T, drap, *reste):
    open(f + ".tri", "wb").write(np.int32(len(T)).tobytes() + T.tobytes()); np.asarray(drap, np.uint8).tofile(f + ".drap")
    r = subprocess.run([VUS, mode, f + ".tri", f + ".drap", f + ".oct"] + [str(x) for x in reste], capture_output=True, text=True, encoding="cp850"); assert r.returncode == 0, r.stdout + r.stderr
    return np.fromfile(f + ".oct", np.uint16 if mode == "fuite" else np.int32), r.stdout.strip().splitlines()[-1]


AIRE = {}
for k in range(NP):
    if cles[k] not in AIRE: g = S[0][1] == k; t = S[0][0][g].astype(float); AIRE[cles[k]] = np.bincount(S[0][2][g], np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2 * 1e6, minlength=NF[cles[k]])
assez = lambda c, v: v >= np.maximum(3, PX * np.minimum(1, AIRE[c] / 10.0))      # comme dans construire.py : sous 10 mm2, le seuil baisse avec la taille


def compte(VU, seuil):
    """triangles gardes du mecanisme, et du cone (vis, cloison avant)"""
    T, P, Q = S[0]; n = {cles[k]: 0 for k in meca}
    for k in meca: n[cles[k]] += int((VU[cles[k]][Q[P == k]] >= seuil).sum())
    c = sum(v for m, v in n.items() if m in ("VIS_CONE", "CLOISON_AV")); return sum(n.values()) - c, c, n


if n:
    part = {c: np.zeros(k, np.float32) for c, k in NF.items()}
    for i in range(len(CAL)):
        T, P, Q = S[i]; cible = (P >= 0) & ~np.isin(P, pales); r, txt = rayons("fuite", T, cible * 4, n, 0, fils); g = np.where(cible, r.reshape(-1, 2).max(1) / n, 0)
        for k in range(NP): np.maximum.at(part[cles[k]], Q[P == k], g[P == k])
        print("     calage %5.1f :" % CAL[i], txt, flush=True)
    np.savez_compressed(os.path.join(D, "faces_part.npz"), cle=str(Z["cle"]), **{"v_" + c: v for c, v in part.items()})
open(cam, "wb").write(np.int32(len(K)).tobytes() + K.astype(np.float32).tobytes()); px = {c: np.zeros(k, np.int64) for c, k in NF.items()}
for i in range(len(CAL)):
    T, P, Q = S[i]; r, txt = rayons("vues", T, np.zeros(len(T), np.uint8), cam, 190, fils)
    for k in range(NP): np.add.at(px[cles[k]], Q[P == k], r[P == k])
    print("     calage %5.1f : %s ; %.0f s" % (CAL[i], txt, time.time() - T0), flush=True)
np.savez_compressed(os.path.join(D, "faces_pixels.npz"), cle=str(Z["cle"]), **{"v_" + c: v for c, v in px.items()})
for s in (1, 10, 30, 60, 100, 200, 400, 800): a, b, _ = compte(px, s); print("     %4d pixels et plus : %d triangles du mecanisme, %d du cone (vis et cloison avant)" % (s, a, b))
VU = {c: assez(c, v) for c, v in px.items()}; a, b, d = compte({c: v.astype(int) for c, v in VU.items()}, 1); print("     regle retenue : %d triangles du mecanisme, %d du cone" % (a, b), flush=True)
for tour in range(4):
    manque = {c: np.zeros(k, np.int64) for c, k in NF.items()}; bil = []
    for i in range(len(CAL)):
        T, P, Q = S[i]; ote = np.concatenate([~VU[cles[k]][Q[P == k]] if k not in fige else np.zeros((P == k).sum(), bool) for k in range(NP)] + [np.zeros((P < 0).sum(), bool)]); r, txt = rayons("vues", T, ote * 8, cam, 190, fils); bil.append(txt.split("dont")[-1])
        for k in meca: m = (P == k) & ote; np.add.at(manque[cles[k]], Q[m], r[m])
    rendu = sum(int(assez(c, v).sum()) for c, v in manque.items())
    for c, v in manque.items(): VU[c] |= assez(c, v)
    print("     tour %d : %d faces a rendre ; %s ; %.0f s" % (tour + 1, rendu, " |".join(bil), time.time() - T0), flush=True)
    if not rendu: break
np.savez_compressed(os.path.join(D, "faces_vues.npz"), cle=str(Z["cle"]), **{"v_" + c: v for c, v in VU.items()}); a, b, d = compte({c: v.astype(int) for c, v in VU.items()}, 1); print("faces vues ecrites : %d triangles du mecanisme, %d du cone, %.0f s ;" % (a, b, time.time() - T0), {k: v for k, v in sorted(d.items(), key=lambda e: -e[1])})
for e in ("tri", "drap", "oct", "cam", "oct.cam", "oct.trou"):
    if os.path.exists(f + "." + e): os.remove(f + "." + e)
