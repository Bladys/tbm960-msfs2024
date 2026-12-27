# -*- coding: utf-8 -*-
"""restes.py : ce qui se voit encore de l'ancien poste depuis les places de l'equipage, sur la copie. Trois yeux, six directions ; pour chaque pixel ou la premiere surface est une piece du fuselage en avant de la jonction (a > -152,4), ce que le poste neuf montre derriere elle, sur le meme rayon :
  a moins de 15 mm : la vieille piece passe DEVANT la neuve (a corriger) ; plus loin, ou rien : elle se voit par une ouverture du neuf (a regarder).
Les pieces permises (PERMIS) sont celles du fuselage qui doivent se voir. Ecrit travail/restes.json, lu par controle.py."""
import json, os, sys, time
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); sys.path[:0] = [ICI, ICI + "/../../socle"]
import croquis as C, cabine, lieux
YEUX = {"pilote": (12.6, 22.3, -142.5), "copilote": (-12.6, 22.3, -142.5), "milieu": (0, 21, -128)}; AXES = {"nez": (0, 0, 1), "arriere": (0, 0, -1), "gauche": (1, .001, 0), "droite": (-1, .001, 0), "haut": (0, 1, .001), "bas": (0, -1, .001)}; SEUIL = 15.
PORTE = ("PORTE_PILOTE_MESH", "PP_", "VITRE_PILOTE")        # porte pilote de l'avion, gardee entiere
PERMIS = {"MP_HAUT_MESH": "marchepied de la porte pilote, replie", "MP_BAS_MESH": "marchepied de la porte pilote, replie"}


def cherche(n=200):
    A = C.charge(lieux.VUS_DU_POSTE, set()); B = C.charge(["COCKPIT"], set()); k = len(A); R = {}; total = 0
    for nom, o in YEUX.items():
        for ax, d in AXES.items():
            o = np.array(o, float); v = o + np.array(d, float); Q, Z, (dr, h, a, f) = C.tire(A + B, o, v, 1.0, n, n, None); m = (Q >= 0) & (Q < k); total += n * n
            if not m.any(): continue
            _, Zn, _ = C.tire(B, o, v, 1.0, n, n, None); y, x = np.nonzero(m); z = Z[y, x]; X = o + z[:, None] * (a + ((x + .5 - n / 2) / f)[:, None] * dr + ((n / 2 - y - .5) / f)[:, None] * h); s = np.sqrt(1 + ((x + .5 - n / 2) / f) ** 2 + ((n / 2 - y - .5) / f) ** 2); e = np.minimum((Zn[y, x] - z) * s * 25.4, 9999)
            arbre, nm = cabine.semis(); dp, ip = arbre.query(X); colle = (dp < .3) & np.isin(nm[ip], cabine.garde_devant())      # joues du cadre de la porte et degivrage : gardes expres
            for q, p, w, c in zip(Q[y, x], X, e, colle):
                n_, m_ = A[q][:2]
                if c or cabine.PORTE == "fuselage" and (n_.startswith(PORTE) or p[0] > 17.5 and -151 < p[2] < -112 and m_.startswith(("TBM960_OUVRANTS", "TBM960_PORTES_INT"))): continue
                if p[2] > -152.0: R.setdefault((A[q][0], A[q][1]), []).append((nom, ax, *p.round(1).tolist(), round(float(w), 1)))
    return R, total


if __name__ == "__main__":
    t0 = time.time(); n = int(sys.argv[1]) if len(sys.argv) > 1 else 200; R, total = cherche(n); S = []; devant = 0
    for (no, m), L in sorted(R.items(), key=lambda e: -len(e[1])):
        X = np.array([q[2:5] for q in L]); e = np.array([q[5] for q in L]); s = e < SEUIL; c = np.round(X / 5).astype(int); u, i, inv = np.unique(c, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); k = np.bincount(inv); ks = np.bincount(inv, weights=s); ou_ = [dict(vers=X[inv == j].mean(0).round(1).tolist(), pixels=int(k[j]), devant=int(ks[j]), ecart_mm=round(float(np.median(e[inv == j])), 1)) for j in np.lexsort((-k, -ks))[:8]]
        S.append(dict(noeud=no, matiere=m, permis=PERMIS.get(no, ""), pixels=len(L), devant=int(s.sum()), boite=[X.min(0).tolist(), X.max(0).tolist()], lieux=ou_, vues=sorted({"%s vers %s" % q[:2] for q in L}))); devant += 0 if no in PERMIS else int(s.sum())
        print("%-22s %-20s %6d px, dont %5d a moins de %d mm devant une piece neuve ; %s..%s%s" % (no, m, len(L), s.sum(), SEUIL, X.min(0).round(1).tolist(), X.max(0).round(1).tolist(), " ; permis : " + PERMIS[no] if no in PERMIS else "")); print("      " + " ; ".join("(%.1f %.1f %.1f) %d px, %d devant, %.0f mm" % (*l["vers"], l["pixels"], l["devant"], l["ecart_mm"]) for l in ou_[:6]))
    part = devant / total; r = dict(pixels=total, devant=devant, part=part, taille=n, pieces=S, texte="vieilles pieces devant le poste neuf, vues des trois places de l'equipage : %d points sur %d (%.2f pour mille)" % (devant, total, 1000 * part), ok=part < .001)
    open(lieux.TRAVAIL + "/restes.json.neuf", "w", encoding="utf-8", newline="\n").write(json.dumps(r, ensure_ascii=False, indent=1, default=float)); os.replace(lieux.TRAVAIL + "/restes.json.neuf", lieux.TRAVAIL + "/restes.json"); print(r["texte"], "; %.0f s" % (time.time() - t0))
