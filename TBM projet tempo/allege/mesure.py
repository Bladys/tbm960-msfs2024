# Ce qui se voit du moteur : A capot ouvert (portes absentes de l'obstacle : toutes les positions a la fois), B capot ferme par le puits de train, train en 5 positions. python mesure.py <niveau>
import sys, os, numpy as np, scene as S, time
q = int(sys.argv[1]); T0 = time.time(); OBS = min(q, 1) if q == 0 else q; R = {}
def clef(sc, x):
    out = {}
    for d, k, m, niv, cle, nom, mat in sc.T:
        if m == "TBM960_MOTEUR": out[cle] = (nom, x[d:d + k].copy())
    return out
def lance(nom, sans, porte, t, n1, n2):
    s = S.Scene(); s.ajoute("TBM960_MOTEUR", q, sans=sans, cible=lambda n, m: True); s.ajoute("TBM960_CAPOT", q if q < 5 else 4, sans=() if porte else ("PORTE_G", "PORTE_D"), cible=None); s.ajoute("TBM960_TRAIN", q if q < 5 else 4, {"TRAIN_AVANT": t}); s.ajoute("TBM960_FUSELAGE", max(1, min(q, 4))); s.ajoute("TBM960_HELICE", max(1, min(q, 4)), {"PROPELLER_PITCH": (90 - 86.1) / 30}, sans=("PROP_ROTATION",))
    return clef(s, S.fuite(nom, s, n1, n2, 4))
a = lance("A%d" % q, ("MOTEUR_PUITS",), False, 10, 256, 2048); np.savez_compressed(os.path.join(S.TRAVAIL, "vuA_L%d.npz" % q), **{"%d_%d" % k: v for k, (n, v) in a.items()}); print("A en %.0f s" % (time.time() - T0), flush=True)
b = {}
for t in (.5, 2, 4, 6.67, 10):
    for k, (n, v) in lance("B%d_%s" % (q, t), ("COMPARTIMENT_MOTEUR",), True, t, 128, 1024).items(): b[k] = (n, v if k not in b else b[k][1] + v)
np.savez_compressed(os.path.join(S.TRAVAIL, "vuB_L%d.npz" % q), **{"%d_%d" % k: v for k, (n, v) in b.items()}); print("fini en %.0f s" % (time.time() - T0))
for nom, r, tot in (("A capot ouvert", a, 256), ("B par le puits", b, 640)):
    print("==", nom, "niveau", q); s = np.zeros(4, int)
    for k, (n, v) in r.items():
        c = [len(v), int((v.sum(1) > 0).sum()), int((v[:, 0] > 0).sum()), int((v[:, 0] > .02 * tot).sum())]; s += c; print("  %-26s %-9s total %7d  vus %7d  vus au premier essai %7d  bien vus (2 %%) %7d" % (n, k, *c))
    print("  TOTAL %d, vus %d, premier essai %d, bien vus %d" % tuple(s))
