# -*- coding: utf-8 -*-
"""plafond_rayons.py ($PY) : rayons serres tires des tetes du poste vers tout le haut, sur l'assemblage en memoire. Une nappe temoin est posee PROF mm derriere la peau S (a -174..-102, |s| < 18, hors vitre) : tout rayon qui la touche est passe a travers le plafond, un joint ou le montant = jour. Faces de dos ignorees comme en jeu ; sieges, volants, pare-soleil et masques enleves."""
import sys, os, numpy as np; sys.argv = sys.argv[:1]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plafond_scene as PS, rendu; from plafond_scene import W; import peau as K
IN = .0254; S = PS.scene(); op = S.C == 0; TEMOIN = "TEMOIN" in os.environ      # TEMOIN=1 : on retire le plafond, le controle DOIT alors crier
nom = np.array([p["noeud"] for p in S.pieces], object); mob = np.array([n.startswith(("SIE_", "VOL_", "SUP_032", "MASQ")) or "SIEGES" in p["mat"] or (TEMOIN and n == "COQ_PLAFOND") for n, p in zip(nom, S.pieces)]); op &= ~mob[S.M]
s, a = np.arange(-18, 18.01, .4), np.arange(-174, -101.9, .4); g = np.stack(np.meshgrid(s, a, indexing="ij"), -1); q = g.reshape(-1, 2); vit = np.zeros(len(q), bool)
for c in ("pare_brise_g", "pare_brise_d"): w = np.flatnonzero(q[:, 1] > -128.5); vit[w] |= K.C(c).proche(q[w])[1] < 2
n0 = len(S.P)
for PROF in (15., 60.):
    P = (K.point(q) - K.normale(q) * (PROF / 25.4)) * IN; ny = len(a); i = np.arange(len(q)).reshape(len(s), ny); A, B, C, D = (x.ravel() for x in (i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:])); f = np.r_[np.c_[A, B, C], np.c_[A, C, D]]
    if PROF < 50:
        from plafond_forme import trous
        for _n, c in trous(): vit |= c.proche(q)[1] < 9      # boitiers des lampes et bouches : plus profonds que 15 mm, controles par la nappe a 60 mm
        vit |= (np.abs(q[:, 0]) < 14) & (q[:, 1] > -137.5) & (q[:, 1] < -128)      # caisson du panneau d'interrupteurs : idem
        v1 = vit.copy()
    else:
        vit = np.zeros(len(q), bool)
        for c in ("pare_brise_g", "pare_brise_d"): w = np.flatnonzero(q[:, 1] > -128.5); vit[w] |= K.C(c).proche(q[w])[1] < 2
    f = f[~vit[f].any(1)]; S.P = np.r_[S.P[:n0], P[f]]; S.M = np.r_[S.M[:n0], np.full(len(f), len(S.pieces))]; S.pieces.append(dict(deux=True, noeud="NAPPE", module="NAPPE", mat="NAPPE")); o2 = np.r_[op[:n0], np.ones(len(f), bool)]
    TETES = dict(pilote=(12.6, 22.28, -142.5), copilote=(-12.6, 22.28, -142.5), penche_centre=(4, 23.6, -138), penche_vitre=(17, 22, -139), penche_avant=(9.8, 21.6, -120.1), penche_haut=(2, 27, -146), penche_arriere=(9.8, 24, -157), milieu_bas=(0, 14, -133), copilote_penche=(-4, 23.6, -138))
    VISEES = [(0, 31, -160), (0, 31, -138), (0, 24, -112), (13, 28, -140), (-13, 28, -140)]; L = 1400; tot = 0
    for t, o in TETES.items():
        if os.environ.get('TETE', t) not in t: continue
        o = np.array(o, float); pts = []; nt = 0
        for v in VISEES:
            KK = np.asarray(rendu.regarde(tuple(o * IN), tuple(np.array(v) * IN), .8), float); I = S.lance(o2, KK, L, L)[0]; nt += int((I >= 0).sum()); h = I[I >= n0] - n0
            if len(h):      # ou le rayon a-t-il traverse la peau S ? (point reel du jour)
                yy, xx = np.nonzero(I >= n0); fw, r, tg = KK[3:6], KK[6:9], KK[9]; hh = np.cross(r, fw); yy, xx = yy[:4000], xx[:4000]; Dd = fw + r * (((xx + .5) / L * 2 - 1) * tg)[:, None] + hh * ((1 - (yy + .5) / L * 2) * tg)[:, None]; lo, hi = np.zeros(len(Dd)), np.full(len(Dd), 60.)
                for _ in range(16): m = (lo + hi) / 2; k = K.vers_carte(o + Dd * m[:, None])[1] > -1; lo = np.where(k, m, lo); hi = np.where(k, hi, m)
                pts.append(K.vers_carte(o + Dd * lo[:, None])[0])
        n = sum(map(len, pts)); tot += n; print("nappe %d mm  %-16s rayons %8d  jours %6d" % (PROF, t, nt, n), end=" ")
        if n: u, c = np.unique(np.round(np.concatenate(pts), 1), axis=0, return_counts=True); j = np.argsort(-c)[:6]; print([(float(x[0]), float(x[1]), int(m)) for x, m in zip(u[j], c[j])], end="")
        print(flush=True)
        if TEMOIN: break
    print("TOTAL nappe", PROF, ":", tot, flush=True)
