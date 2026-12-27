# -*- coding: utf-8 -*-
"""Pixels que recoit chaque triangle du moteur ou de l'helice. python compte.py <module> <niveau> <lot> [graine=1] [retire=<npz>] [fils=5]
moteur : A capot ouvert ; B capot ferme, par le puits de train, train en cinq positions ; C capot ferme, par la prise d'air, les echappements, les fentes.   helice : H pales a cinq pas."""
import os, sys, time
import numpy as np
import scene as S, cameras as C

O = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); MOD, Q, LOT = [a for a in sys.argv[1:] if "=" not in a][:3]; Q = int(Q); GR = int(O.get("graine", 1)); FILS = int(O.get("fils", 5)); T0 = time.time(); g = np.random.default_rng([GR, Q, ord(LOT)])
RET = np.load(O["retire"]) if "retire" in O else None; K4 = lambda q: min(q, 4); PAS = lambda b: (90 - b) / 30


def scene(sans=(), portes=None, train=10, pas=86.1, tour=0.0, cible="TBM960_MOTEUR"):
    s = S.Scene(); vise = lambda n, m: True
    s.ajoute("TBM960_MOTEUR", Q if MOD.endswith("MOTEUR") else min(Q + 1, 5), sans=sans, cible=vise if cible.endswith("MOTEUR") else None)
    s.ajoute("TBM960_CAPOT", K4(Q), {"CAPOT_PORTE_G": portes, "CAPOT_PORTE_D": portes} if portes and Q < 4 else None); s.ajoute("TBM960_TRAIN", K4(Q + 1), {"TRAIN_AVANT": train}); s.ajoute("TBM960_FUSELAGE", K4(Q + 1))
    s.ajoute("TBM960_HELICE", Q if cible.endswith("HELICE") else K4(Q + 1), {"PROPELLER_PITCH": PAS(pas)}, sans=("PROP_ROTATION",), base=S.tour(tour), cible=vise if cible.endswith("HELICE") else None); return s


def retires(s):
    if RET is None: return None
    r = np.zeros(s.n, bool)
    for d, k, m, n, cle, nom, mat in s.T:
        if m == MOD and "%d_%d" % cle in RET: r[d:d + k] = RET["%d_%d" % cle]
    return r


SOMME, TROUS, PIRE, BILAN = {}, {}, [], np.zeros(4, np.int64)


def compte(nom, s, K, cote=200):
    v, c = C.vues("%s_%d_%s_%d_%s" % (MOD[7:], Q, LOT, GR, nom), s, K, cote, FILS, retires(s), G := [None])
    for d, k, m, n, cle, nn, mat in s.T:
        if m == MOD: x = "%d_%d" % cle; SOMME[x] = SOMME.get(x, 0) + v[d:d + k].astype(np.int64); TROUS[x] = TROUS.get(x, 0) + G[0][d:d + k].astype(np.int64)
    BILAN[:] += c.sum(1); PIRE.extend((int(c[2, i]), int(c[3, i]), int(c[0, i]), int(c[1, i]), nom, *K[i].tolist()) for i in np.argsort(-(c[2] * 4 + c[3]))[:4] if c[0, i]); return v, c


def resserre(K, c, n):
    """Nouvelles cameras, pres de celles qui ont vu une cible, au champ plus etroit."""
    i = np.nonzero(c[1])[0]; i = g.choice(i, n, p=np.sqrt(c[1][i]) / np.sqrt(c[1][i]).sum()); B = K[i].astype(float); u, w = g.uniform(-.6, .6, (2, n)); h = np.cross(B[:, 6:9], B[:, 3:6]); a = B[:, 3:6] + (B[:, 6:9] * u[:, None] + h * w[:, None]) * B[:, 9:10]; o = B[:, :3] + g.normal(0, .04, (n, 3)); o = np.where(C.dehors(o)[:, None], o, B[:, :3]); return C.camera(o, o + a, B[:, 9] * .5)


MOTEUR = dict(vise_z=(-1.75, -.15), vise_r=.38)
if LOT == "A":
    s = scene(("MOTEUR_PUITS",), 3.3334); compte("ouvert", s, np.vstack([C.autour(500, g, (.62, 2.6), (-2.5, .9), (-35, 80), champ=(.10, .5), **MOTEUR), C.autour(450, g, (.56, .95), (-1.9, -.1), (-25, 70), (-1.75, -.15), .30, (.25, .6)), C.autour(250, g, (2.6, 12), (-7, 6), (-10, 55), champ=(.03, .14), **MOTEUR)]))
    s = scene(("MOTEUR_PUITS",), 1.6667); compte("mi-ouvert", s, C.autour(200, g, (.60, 2.6), (-2.5, .9), (-35, 80), champ=(.10, .5), **MOTEUR))
elif LOT == "B":
    for t in (.5, 2, 4, 6.67, 10):
        s = scene(("COMPARTIMENT_MOTEUR",), None, t); K = C.dessous(170, g); v, c = compte("t%s" % t, s, K); compte("t%sb" % t, s, resserre(K, c, 60))
elif LOT == "C":
    for i, (p, a) in enumerate(((86.1, 0), (19.5, 36))):
        s = scene(("COMPARTIMENT_MOTEUR", "MOTEUR_PUITS"), None, 0, p, a); K = np.vstack([C.autour(350, g, (.62, 3), (-2.2, 2.2), (-80, 80), (-1.9, .25), .55, (.05, .4), sol=False), C.bouches(150, g, [((0, 0, 0), (0, -.1, 1), 50, .5)], (.4, 2.5), (.05, .4))]); v, c = compte("p%d" % i, s, K); K2 = resserre(K, c, 300); v, c = compte("p%db" % i, s, K2); compte("p%dc" % i, s, resserre(K2, c, 200))
elif LOT == "H":
    for i, (p, a) in enumerate(((86.1, 0), (60, 20), (35, 45), (19.5, 10), (-9.3, 60))):
        s = scene(("MOTEUR_PUITS", "COMPARTIMENT_MOTEUR"), None, 10, p, a, "TBM960_HELICE"); K = np.vstack([C.autour(90, g, (.30, 1.6), (-.35, .75), (-85, 85), (-.12, .25), .26, (.08, .5), sol=False), C.bouches(60, g, [((0, 0, .1), (0, 0, 1), 85, .25)], (.6, 3), (.06, .35)), C.autour(60, g, (.27, .48), (-.10, .15), (-88, 88), (-.10, .12), .15, (.2, .6), sol=False)]); compte("b%d" % i, s, K)
np.savez_compressed(os.path.join(S.TRAVAIL, "px_%s_L%d_%s_g%d%s.npz" % (MOD[7:], Q, LOT, GR, "_controle" if RET is not None else "")), **SOMME, **({"trou_" + a: b for a, b in TROUS.items()} if RET is not None else {})); t = sum(len(v) for v in SOMME.values()); x = np.concatenate(list(SOMME.values()))
print("%s niveau %d lot %s : %d triangles, sans pixel %d, 1 px %d, 2-4 %d, 5-19 %d, %d pixels, %.0f s" % (MOD, Q, LOT, t, (x == 0).sum(), (x == 1).sum(), ((x > 1) & (x < 5)).sum(), ((x > 4) & (x < 20)).sum(), x.sum(), time.time() - T0))
if RET is not None:
    print("CONTROLE : %d pixels sur les pieces, %d sur un triangle retire (%.4f %%), trous %d, creux %d" % (BILAN[1], BILAN[0], 100 * BILAN[0] / max(BILAN[1], 1), BILAN[2], BILAN[3]))
    for p in sorted(PIRE, key=lambda p: -(p[0] * 4 + p[1]))[:6]: print("   pire : trous %d creux %d retires %d sur %d, %s oeil (%.2f %.2f %.2f) avant (%.2f %.2f %.2f) champ %.2f" % (*p[:4], p[4], *p[5:11], p[14]))
