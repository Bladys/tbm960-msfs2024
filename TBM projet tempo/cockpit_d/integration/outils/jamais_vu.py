# -*- coding: utf-8 -*-
"""jamais_vu.py : triangles du poste qu'aucun oeil ne voit, au repos. Chaque triangle est eprouve en sept points (centre, milieux, coins rentres) contre l'image de profondeur de chaque vue : places de l'equipage, tete penchee, allee, vues rapprochees, dehors par les vitres. Vitres transparentes.
Un triangle dos tourne a tous les yeux, ou cache a tous, est dit jamais vu. Les pieces mobiles sont comptees a part : ce qui est cache au repos peut se voir en mouvement. Ecrit <travail>/jamais_vu.json et jamais_vu.npz (noms des noeuds, numeros des triangles). python jamais_vu.py [taille]"""
import collections, json, os, sys, time
import numpy as np
from scipy import ndimage
ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); sys.path[:0] = [ICI, ICI + "/../../socle"]
import croquis as C, lieux, vues
AX = [((0, 0, 1)), ((0, 0, -1)), ((1, .001, 0)), ((-1, .001, 0)), ((0, 1, .001)), ((0, -1, .001))]
YEUX = {"pilote": (12.6, 22.3, -142.5), "copilote": (-12.6, 22.3, -142.5), "pilote penche": (8, 18, -128), "copilote penche": (-8, 18, -128), "pilote a la vitre": (17, 23, -138), "copilote a la vitre": (-17, 23, -138), "bas gauche": (12, 6, -126), "bas droite": (-12, 6, -126), "milieu": (0, 21, -128), "console": (0, 14, -122), "allee": (0, 21, -160), "allee basse": (0, 4, -162), "fond": (0, 16, -200)}
DEHORS = {"dehors gauche": ((58, 24, -130), (0, 8, -128)), "dehors droite": ((-58, 24, -130), (0, 8, -128)), "dehors avant gauche": ((34, 42, -78), (0, 8, -125)), "dehors avant droite": ((-34, 42, -78), (0, 8, -125)), "dehors devant": ((0, 46, -70), (0, 8, -125))}


def fait(n):
    A = [q for q in C.charge(["COCKPIT"], set())]; F = []
    for q in C.charge(lieux.VUS_DU_POSTE, set()):
        c = q[2].mean(1); g = (c[:, 2] > -265) & (c[:, 2] < -60); F.append((*q[:2], q[2][g], q[3][g], *q[4:])) if g.any() else None
    L = A + F; V = [q[2] for q in A]; B = np.array([[1 / 3] * 3, [.5, .5, 0], [0, .5, .5], [.5, 0, .5], [.9, .05, .05], [.05, .9, .05], [.05, .05, .9]]); S = [np.einsum("kc,tcd->tkd", B, v) for v in V]; N = [np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]) for v in V]; vu = [np.zeros(len(v), bool) for v in V]; face = [np.zeros(len(v), bool) for v in V]
    vv = [(k, o, np.array(o, float) + a, 1.02) for k, o in YEUX.items() for a in np.array(AX, float)] + [(k, o, np.array(b, float), .75) for k, (o, b) in DEHORS.items()] + [("vue %s" % x[0], x[4], np.array(x[5], float), 1.02) for x in vues.VUES]
    for nom, o, but, ch in vv:
        o = np.array(o, float); _, Z, (d, h, a, f) = C.tire(L, o, but, ch, n, n, None); Zm = ndimage.maximum_filter(np.where(Z > 1e8, 1e4, Z), 3)
        for i, s in enumerate(S):
            P = s - o; z = P @ a; g = (N[i] * (V[i][:, 0] - o)).sum(1); devant = (g < 0) | bool(A[i][8]); face[i] |= devant; x = np.floor(n / 2 + f * (P @ d) / np.maximum(z, 1e-6)); y = np.floor(n / 2 - f * (P @ h) / np.maximum(z, 1e-6)); ok = devant[:, None] & (z > .4) & (x >= 0) & (x < n) & (y >= 0) & (y < n); xi, yi = np.where(ok, x, 0).astype(int), np.where(ok, y, 0).astype(int); vu[i] |= (ok & (z < Zm[yi, xi] + .06)).any(1)
    return A, vu, face, len(vv)


if __name__ == "__main__":
    t0 = time.time(); n = int(sys.argv[1]) if len(sys.argv) > 1 else 600; A, vu, face, k = fait(n); R = collections.OrderedDict(); D = {}
    for q, v, f in zip(A, vu, face):
        r = R.setdefault(q[1], {}).setdefault(q[0], [0, 0, 0]); r[0] += len(v); r[1] += int((~v).sum()); r[2] += int((~f).sum()); D["%s|%s" % (q[0], q[1])] = np.nonzero(~v)[0].astype(np.int32)
    np.savez_compressed(lieux.TRAVAIL + "/jamais_vu.npz", **D); json.dump(R, open(lieux.TRAVAIL + "/jamais_vu.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for m, e in R.items():
        fixe = [v for x, v in e.items() if x.startswith("COCKPIT_") or x.endswith("_GRAVURES")]; tous = list(e.values()); print("%-16s %6d triangles, jamais vus %6d (dont dos a tous %6d) ; pieces fixes %6d, jamais vus %6d ; %s" % (m, sum(x[0] for x in tous), sum(x[1] for x in tous), sum(x[2] for x in tous), sum(x[0] for x in fixe), sum(x[1] for x in fixe), ", ".join("%s %d/%d" % (a, v[1], v[0]) for a, v in sorted(e.items(), key=lambda z: -z[1][1])[:8])))
    print("%d vues de %d points ; %.0f s" % (k, n, time.time() - t0))
