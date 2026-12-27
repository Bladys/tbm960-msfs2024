"""bosses.py : ecart entre la peau et une surface lisse (polynome) : montre les bosses ; et pas des anneaux du maillage"""
import pickle, numpy as np
from rendu import *
F = pickle.load(open(W + "fuite_ferme.pkl", "rb")); k = F["k"].sum(1); M = F["M"]; P = F["P"].astype(float); G = F["G"]; pc = F["pieces"]
def pan(nom, module, noeud, mat, ax, lo, hi, nmin=.3, deg=4):
    """ax : axe exprime comme fonction des deux autres"""
    i = [j for j, p in enumerate(pc) if p[0] == module and p[1] == noeud and p[2] == "TBM960_" + mat][0]; g = (M == i) & (k > 0); X = P[g].reshape(-1, 3); N = np.repeat(G[g], 3, 0); q = ((X >= lo) & (X <= hi)).all(1) & (np.abs(N[:, ax]) > nmin) & (N[:, ax] * np.sign(np.mean(lo[ax] + hi[ax])) > 0); X = np.unique(X[q].round(5), axis=0); o = [a for a in range(3) if a != ax]; u, v = [(X[:, a] - X[:, a].mean()) / (np.ptp(X[:, a]) / 2) for a in o]; B = np.stack([u ** a * v ** b for a in range(deg + 1) for b in range(deg + 1 - a)], 1)
    w = np.ones(len(X), bool)
    for _ in range(6): c = np.linalg.lstsq(B[w], X[w, ax], rcond=None)[0]; r = X[:, ax] - B @ c; s = r[w].std(); w = np.abs(r) < max(3 * s, 3e-4)
    z = np.unique(X[:, 2].round(3)); dz = np.diff(z); print("%-34s %5d sommets | ecart a la surface lisse : %.2f mm (type), %.2f mm (max sur 99 %%) | anneaux : %d plans z, pas median %.0f mm, max %.0f mm" % (nom, len(X), s * 1000, np.percentile(np.abs(r[w]), 99) * 1000, len(z), np.median(dz) * 1000, dz.max() * 1000))
A = np.array
pan("porte de capot gauche", "CAPOT", "PORTE_G_MESH", "CAPOT", 0, A((.4, -.16, -1.86)), A((.8, .2, -.92)))
pan("flanc avant gauche", "FUSELAGE", "FUSELAGE_MESH", "FUSELAGE_AV", 0, A((.4, -.3, -2.6)), A((.8, .3, -1.95)))
pan("dessus avant (devant pare-brise)", "FUSELAGE", "FUSELAGE_MESH", "FUSELAGE_AV", 1, A((-.35, .3, -2.4)), A((.35, .7, -1.9)))
pan("toit cabine", "FUSELAGE", "FUSELAGE_MESH", "FUSELAGE_AV", 1, A((-.3, .7, -4.2)), A((.3, 1., -3.6)))
pan("toit arriere", "FUSELAGE", "FUSELAGE_MESH", "FUSELAGE_AR", 1, A((-.25, .6, -6.0)), A((.25, 1., -4.5)))
pan("flanc arriere gauche", "FUSELAGE", "FUSELAGE_MESH", "FUSELAGE_AR", 0, A((.2, -.1, -8.6)), A((.8, .35, -6.3)))
pan("flanc arriere droit", "FUSELAGE", "FUSELAGE_MESH", "FUSELAGE_AR", 0, A((-.8, -.1, -8.6)), A((-.2, .35, -6.3)))
pan("derive gauche", "FUSELAGE", "FUSELAGE_MESH", "EMPENNAGE", 0, A((.02, 1.1, -9.3)), A((.12, 2.3, -8.3)))
pan("direction gauche", "FUSELAGE", "QUEUE_DIRECTION_MESH", "EMPENNAGE", 0, A((.004, .9, -9.7)), A((.1, 2.2, -9.0)))
pan("stab dessus gauche", "FUSELAGE", "FUSELAGE_MESH", "EMPENNAGE", 1, A((.4, .5, -9.6)), A((2.2, .9, -9.2)))
pan("aile dessus gauche", "AILE_GAUCHE", "AILES_G_MESH", "AILE", 1, A((1.2, -.6, -4.2)), A((4.2, .2, -3.5)))
pan("capot dessus", "CAPOT", "PORTE_G_MESH", "CAPOT", 1, A((.1, .2, -1.86)), A((.4, .5, -.95)))
