import numpy as np, time, sys, os, scene as S, cameras as C
g = np.random.default_rng(1); q = 0; T0 = time.time()
def moteur(sc, sans): sc.ajoute("TBM960_MOTEUR", 0, sans=sans, cible=lambda n, m: True)
def reste(sc, ouvert, t):
    sc.ajoute("TBM960_CAPOT", 0, {"CAPOT_PORTE_G": 3.3334, "CAPOT_PORTE_D": 3.3334} if ouvert else None); sc.ajoute("TBM960_TRAIN", 1, {"TRAIN_AVANT": t}); sc.ajoute("TBM960_FUSELAGE", 1); sc.ajoute("TBM960_HELICE", 1, {"PROPELLER_PITCH": .13}, sans=("PROP_ROTATION",))
a = S.Scene(); moteur(a, ("MOTEUR_PUITS",)); reste(a, True, 10)
K = np.vstack([C.autour(500, g, (.62, 2.6), (-2.5, .9), (-35, 80), (-1.75, -.15), .38, (.10, .5)), C.autour(300, g, (.56, .95), (-1.9, -.1), (-25, 70), (-1.75, -.15), .30, (.25, .6))])
v, _, c = C.vues("a", a, K); d, k = 0, 0
print("cameras qui voient le moteur : %d sur %d ; pixels moteur %d" % ((c > 0).sum(), len(c), c.sum())); s = np.zeros(6, int)
for d, k, m, n, cle, nom, mat in a.T:
    if m != "TBM960_MOTEUR": continue
    x = v[d:d + k]; r = np.array([k, (x == 0).sum(), (x == 1).sum(), ((x > 1) & (x < 5)).sum(), ((x >= 5) & (x < 20)).sum(), x.sum()]); s += r; print("  %-26s %-20s" % (nom, mat) + " ".join("%8d" % y for y in r))
print("  total, 0 px, 1 px, 2-4, 5-19, pixels :", s, "%.0f s" % (time.time() - T0))
