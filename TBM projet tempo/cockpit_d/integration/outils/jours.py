# -*- coding: utf-8 -*-
"""jours.py : jours et tole nue autour de la porte pilote, sur la copie, vus des places de l'equipage et de tout pres. Les vitres sont rendues opaques : un pixel de ciel qui reste est un vrai trou ; un pixel de peau exterieure vue par dedans est un manque de garniture.
Controle aussi la porte cliquable du siege : premiere surface touchee vers le levier et le milieu de la porte. Ecrit <travail>/jours.json. python jours.py [taille]"""
import json, os, sys, time
import numpy as np
from scipy import ndimage
ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); sys.path[:0] = [ICI, ICI + "/../../socle"]
import croquis as C, lieux
BUTS = {"montant avant": (22.5, 18, -115), "pied avant": (22, 2, -115), "coin haut avant": (20.5, 25, -117), "haut": (19, 27.5, -131), "montant arriere": (22.5, 18, -148), "pied arriere": (22, 0, -148), "seuil": (22, -11, -131)}
YEUX = {"pilote": (12.6, 22.3, -142.5), "pilote penche": (8, 16, -132), "milieu": (0, 20, -138)}
PEAU = ("TBM960_FUSELAGE", "TBM960_PEAU", "TBM960_TOLE", "TBM960_LIVREE", "TBM960_EXTERIEUR")


def cherche(n):
    A = C.charge(lieux.VUS_DU_POSTE + ["COCKPIT"], set(), 0, True); L = []
    for q in A:
        q = list(q)
        if any(k in q[1] for k in ("HUBLOTS", "PARE_BRISE", "VITRAGE", "VITRE", "GLACE", "CKP_VERRE")) and "CADRE" not in q[1]: q[4], q[5], q[6], q[7], q[8] = None, np.array((.5, .7, .9, 1), np.float32), False, False, True
        L.append(tuple(q))
    S = []
    for nom, o in YEUX.items():
        for b, v in BUTS.items():
            o, v = np.array(o, float), np.array(v, float); Q, Z, (dr, h, a, f) = C.tire(L, o, v, .32, n, n, None); y, x = np.mgrid[0:n, 0:n]; R = a + ((x + .5 - n / 2) / f)[..., None] * dr + ((n / 2 - y - .5) / f)[..., None] * h; X = o + Z[..., None] * R
            for genre, m in (("jour", Q < 0), ("peau vue par dedans", np.isin(Q, [i for i, q in enumerate(L) if q[1].startswith(PEAU) and not q[0].startswith(("PORTE_PILOTE", "PP_"))]))):
                g, k = ndimage.label(m)
                for i in range(1, k + 1):
                    p = g == i; t = int(p.sum())
                    if t < 6: continue
                    bord = ndimage.binary_dilation(p, iterations=2) & (Q >= 0) & ~m; P = X[bord] if bord.any() else X[p]; c = np.median(P, 0)
                    if not (c[0] > 14 and -153 < c[2] < -108 and -16 < c[1] < 31): continue
                    vo = [L[u][0] for u in np.unique(Q[bord])][:6]; S.append(dict(oeil=nom, vers=b, genre=genre, pixels=t, centre=c.round(1).tolist(), taille_mm=round(float(np.sqrt(t) * np.median(Z[bord] if bord.any() else [40]) / f * 25.4), 1), voisins=vo))
    P = {}
    for b, v in {"levier": (23.3, 6.2, -131), "milieu de la porte": (24, 0, -130), "accoudoir": (22, 5.5, -125)}.items():
        o, v = np.array(YEUX["pilote"], float), np.array(v, float); Q, Z, _ = C.tire(L, o, v, .10, 21, 21, None); u, k = np.unique(Q, return_counts=True); P[b] = {(L[i][0] if i >= 0 else "CIEL"): int(c) for i, c in zip(u, k)}
    return S, P


if __name__ == "__main__":
    t0 = time.time(); n = int(sys.argv[1]) if len(sys.argv) > 1 else 420; S, P = cherche(n); S.sort(key=lambda s: -s["pixels"])
    for s in S[:30]: print("%-14s vers %-16s %-20s %5d px ~%5.1f mm en %s, entre %s" % (s["oeil"], s["vers"], s["genre"], s["pixels"], s["taille_mm"], s["centre"], ", ".join(s["voisins"])))
    print("porte, vue du siege (pixels sur 441) :", P); r = dict(jours=[s for s in S if s["genre"] == "jour"], peau=[s for s in S if s["genre"] != "jour"], porte=P); f = lieux.TRAVAIL + "/jours.json"; open(f + ".neuf", "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=1)); os.replace(f + ".neuf", f); print("%d jours, %d endroits de peau nue autour de la porte ; %.0f s" % (len(r["jours"]), len(r["peau"]), time.time() - t0))
