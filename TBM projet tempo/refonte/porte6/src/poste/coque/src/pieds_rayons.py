# -*- coding: utf-8 -*-
"""pieds_rayons.py ($PY, ESSAI_DIR=.../essai_montage/c3 COQUE=.../final_neuf.npz) : bas avant du poste. 1) nappe temoin a 45 mm puis 85 mm derriere la peau (a -115..-95,6, y -15,4..8, des deux cotes) : rayon qui la touche = passe a travers. 2) tout rayon qui ne touche rien (vitres comptees pleines, exterieur de l'avion ote) = vide, note a l'endroit ou il traverse la peau. TEMOIN=1 retire les pieds neufs."""
import sys, os, numpy as np; sys.argv = sys.argv[:1]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plafond_scene as PS, rendu; import peau as K
IN = .0254; S = PS.scene(); TEM = "TEMOIN" in os.environ; nom = np.array([p["noeud"] for p in S.pieces], object); mod = np.array([p["module"] for p in S.pieces], object)
ote = np.array([n.startswith(("SIE_", "VOL_")) or (TEM and n.startswith("COQ_PIEDS")) for n in nom]); op = ~ote[S.M]; n0 = len(S.P); FL = []
TETES = dict(pilote=(12.6, 22.28, -142.5), copilote=(-12.6, 22.28, -142.5), bas_g=(10, -8, -119), bas_d=(-10, -8, -119), pedale_g=(13, -3, -108), pedale_d=(-13, -3, -108), centre_bas=(0, 4, -130), penche_g=(8, 12, -128), penche_d=(-8, 12, -128)); L = 1400
def lance(o2, o, v, ch): KK = np.asarray(rendu.regarde(tuple(np.array(o) * IN), tuple(np.array(v, float) * IN), ch), float); r = S.lance(o2, KK, L, L); return KK, r[0], r[3]
s, a = np.arange(33, 68, .4), np.arange(-115, -95.55, .35)
for PROF in (45., 85.):
    PP, FF, k0 = [], [], 0
    for c in (1, -1):
        q = np.stack(np.meshgrid(s * c, a, indexing="ij"), -1).reshape(-1, 2); P = K.point(q) - 0; P0 = P.copy(); P = K.point(q, np.full(len(q), -PROF)); i = np.arange(len(q)).reshape(len(s), len(a)); A, B, C, D = (x.ravel() for x in (i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:])); f = np.r_[np.c_[A, B, C], np.c_[A, C, D]]; bon = (P0[:, 1] > -15.2) & (P0[:, 1] < 8); f = f[bon[f].all(1)]; PP.append(P); FF.append(f + k0); k0 += len(P)
    P, f = np.concatenate(PP) * IN, np.concatenate(FF); S.P = np.r_[S.P[:n0], P[f]]; S.M = np.r_[S.M[:n0], np.full(len(f), len(S.pieces))]; S.pieces.append(dict(deux=True, noeud="NAPPE", module="NAPPE", mat="NAPPE")); o2 = np.r_[op[:n0], np.ones(len(f), bool)]; tot = 0
    for t, o in TETES.items():
        for v, cote in (((21, -4, -106), "G"), ((-21, -4, -106), "D")):
            KK, I, z = lance(o2, o, v, .6 if abs(o[1]) > 13 else 1.1); h = I[I >= n0] - n0; tot += len(h)
            if len(h): m = P[f[h]].mean(1) / IN; u, n = np.unique(m.round(0), axis=0, return_counts=True); j = np.argsort(-n)[:4]; print("nappe %d" % PROF, t, cote, "jours", len(h), [(u[x].tolist(), int(n[x])) for x in j], flush=True)
    print("TOTAL nappe", PROF, tot, "sur", len(TETES) * 2 * L * L, flush=True)
    if TEM: sys.exit()
o3 = np.r_[op[:n0] & ~np.isin(mod, ["CAPOT", "AILE_GAUCHE", "AILE_DROITE", "EMPENNAGE"])[S.M[:n0]], np.zeros(len(f), bool)]; tot = 0
for t in ("bas_g", "bas_d", "pedale_g", "pedale_d", "centre_bas"):
    o = np.array(TETES[t], float)
    for v in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (.01, -1, .01)):
        KK, I, z = lance(o3, o, o + np.array(v) * 10, 1.0); fw, r, tg = KK[3:6], KK[6:9], KK[9]; hh = np.cross(r, fw); y, x = np.nonzero(I < 0)
        if len(y): Dd = fw + r * (((x + .5) / L * 2 - 1) * tg)[:, None] + hh * ((1 - (y + .5) / L * 2) * tg)[:, None]; Q = o + Dd * np.min([np.where(np.abs(Dd[:, 0]) > 1e-6, (21.5 * np.sign(Dd[:, 0]) - o[0]) / np.where(np.abs(Dd[:, 0]) > 1e-6, Dd[:, 0], 1), 1e9), np.where(Dd[:, 1] < -1e-6, (-15.6 - o[1]) / np.minimum(Dd[:, 1], -1e-6), 1e9), np.where(Dd[:, 2] > 1e-6, (-95.4 - o[2]) / np.maximum(Dd[:, 2], 1e-6), 1e9)], 0)[:, None]; k = (Q[:, 1] < 9); tot += int(k.sum()); u, n = np.unique(Q[k].round(0), axis=0, return_counts=True); j = np.argsort(-n)[:6]; print("vide", t, v, int(k.sum()), [(u[i].tolist(), int(n[i])) for i in j], flush=True)
print("TOTAL vide sous y 9 :", tot)
