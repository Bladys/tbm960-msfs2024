# -*- coding: utf-8 -*-
"""remplissage des planches de texture : part de la planche utilisee par chaque module, recouvrements gauche/droite, densite par noeud (px/mm) pour une planche de 4096"""
from outils_rendu import *
from PIL import ImageDraw
def masque(S, n=1024):
    im = Image.new("L", (n, n)); d = ImageDraw.Draw(im)
    for s in S:
        q = (s["UV"] % 1.000001) * n
        for t in q: d.polygon([tuple(p) for p in t], fill=255)
    return np.asarray(im) > 0
def dens(S, n=4096):
    V = np.concatenate([s["V"] for s in S]); U = np.concatenate([s["UV"] for s in S]) * n; a = np.linalg.norm(np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]), axis=1) / 2 * 1e6; e, f = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; b = np.abs(e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]) / 2; return a.sum() / 1e6, float(np.sqrt(b.sum() / max(a.sum(), 1e-9))), b.sum() / n / n
if __name__ == "__main__":
    PL = {"TBM960_TRAIN_PRINCIPAL": ["TRAIN_GAUCHE", "TRAIN_DROIT", "AILE_GAUCHE", "AILE_DROITE"], "TBM960_TRAIN": ["TRAIN"], "TBM960_SOUTE": ["TRAIN"], "TBM960_ROUE": ["TRAIN"], "TBM960_HELICE": ["HELICE"], "TBM960_CONE": ["HELICE"], "TBM960_CALES": ["CALES_AVANT", "CALES_GAUCHE", "CALES_DROITE"], "TBM960_TABLETTE": ["TABLETTE"]}
    for mat, mods in PL.items():
        M = []; print("==", mat)
        for m in mods:
            S = [s for s in charge([m], FERME) if s["mat"].startswith(mat)]
            if not S: print("   ", m, "rien"); continue
            print("   materiaux", m, sorted(set(s["mat"] for s in S)))
            k = masque(S); M.append((m, k)); s, d, b = dens(S); print("   %-13s surface %.2f m2  densite moyenne %.2f px/mm (si 4096)  somme UV %.0f %%  couverture %.0f %%" % (m, s, d, 100 * b, 100 * k.mean()))
            par = {}
            for q in S: par.setdefault(q["noeud"], []).append(q)
            for n, L in sorted(par.items(), key=lambda e: -dens(e[1])[0])[:12]: print("        %-26s %.3f m2  %.2f px/mm" % (n, *dens(L)[:2]))
        if len(M) > 1:
            for i in range(len(M)):
                for j in range(i): print("   recouvrement %s / %s : %.0f %% de la planche" % (M[j][0], M[i][0], 100 * (M[i][1] & M[j][1]).mean()))
        print("   total couvert %.0f %%" % (100 * np.any([k for _, k in M], 0).mean()))
