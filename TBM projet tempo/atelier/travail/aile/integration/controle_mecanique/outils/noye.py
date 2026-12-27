# pièces posées sur une peau : part de chaque coque recouverte de moins de 0,08 in par une AUTRE pièce de même sens (peau qui passe au travers), et hauteur au-dessus de ce qui la porte
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
A = sys.argv[sys.argv.index("--") + 1:]; COTE = A[1]
P = lit(A[0], COTE, etiquettes=True); pose(P); T, I, L, V, F = reunit(P); S = coques(F, len(V)); N, AR = normales(V, F); rng = np.random.default_rng(3); i = np.arange(80) + .5; ph = np.pi * (1 + 5 ** .5) * i; z = 1 - 2 * i / 80; q = np.sqrt(1 - z * z); D = np.stack([q * np.cos(ph), z, q * np.sin(ph)], 1)
ordre = np.argsort(S, kind="stable"); u, deb = np.unique(S[ordre], return_index=True); fin = np.r_[deb[1:], len(S)]; H = .08
print("--- coques en partie noyees")
for s, a, b in zip(u, deb, fin):
    t = ordre[a:b]; p = P[I[t[0]]]
    if p["mod"] not in MIENS: continue
    vis = cou = 0.0; X_, Q = [], {}
    for j in t:
        if AR[j] < 1e-6: continue
        m = min(80, max(1, int(np.ceil(AR[j] / .01)))); r = rng.random((m, 2)); r = np.where(r.sum(1, keepdims=True) > 1, 1 - r, r)
        if m == 1: r[:] = 1 / 3
        A0, B0, C0 = V[F[j]]; X = A0 + r[:, :1] * (B0 - A0) + r[:, 1:] * (C0 - A0); n = N[j]; w = AR[j] / m
        for x in X:
            h, nn, k, d = T.ray_cast(Vector(x + n * 1e-4), Vector(n), H)
            if h is not None and S[k] != s and N[k] @ n > .8 and I[k] != I[j]:
                # la nappe qui recouvre est-elle vue du dehors ici ?
                y = np.array(h) + N[k] * 2e-3
                if any(T.ray_cast(Vector(y), e)[0] is None for e in D[(D @ N[k]) > .15][::3]): cou += w; X_.append(x); Q[P[I[k]]["nom"]] = Q.get(P[I[k]]["nom"], 0) + 1
            elif h is None:
                y = x + n * 2e-3
                if any(T.ray_cast(Vector(y), e)[0] is None for e in D[(D @ n) > .15][::3]): vis += w
    if cou > .004 and vis > .004 and cou / (cou + vis) > .02:
        X_ = np.array(X_); print("NOYE %-30s aire visible %.3f, recouverte %.3f in2 (%.0f %%) par %s, boite %s .. %s" % (p["nom"], vis, cou, 100 * cou / (cou + vis), sorted(Q.items(), key=lambda w: -w[1])[:3], X_.min(0).round(2).tolist(), X_.max(0).round(2).tolist()), flush=True)
print("--- hauteur des etiquettes et pieces plates")
import json, glob
SUR = {}
for m in MIENS:
    for d in json.load(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/controle1/modules/mod_%s.json" % m, encoding="utf-8"))["decors"]: SUR["ETIQUETTE_" + d["nom"].upper()] = d["sur"]
for k_, p in enumerate(P):
    if p["mod"] not in MIENS or not (p["nom"].startswith("ETIQUETTE_") or p["nom"] in ("AILERON_TRAPPE", "AILERON_TRAPPE_JOINT", "AILERON_CARTER_SEMELLE", "AILERON_BANDE", "SAUMON_MECHE_SOCLE_BAS", "SAUMON_MECHE_SOCLE_HAUT", "SAUMON_JOINTS", "PORTE_BASSE_JOINT", "PORTE_JAMBE_JOINT", "ROUEP_LETTRES_PNEU_G", "ROUEP_LETTRES_PNEU_D", "ROUEP_REPERE_JANTE", "ROUEP_REPERE_PNEU", "JAMBE_FILM_PLACARD", "JAMBE_PLAQUE_BRAS", "AILERON_FIXATIONS", "TAB_FIXATIONS", "PORTE_BASSE_VIS", "AILERON_TRAPPE_VIS", "AILERON_CARTER_VIS", "SAUMON_VIS_JOINT", "SAUMON_VIS_COUPELLES", "SAUMON_MECHE_VIS", "PORTE_JAMBE_DOUBLEUR")): continue
    f = np.nonzero(I == k_)[0]; h_, sans = [], 0; X_ = []
    for j in f:
        if AR[j] < 1e-7: continue
        m = min(40, max(1, int(np.ceil(AR[j] / .01)))); r = rng.random((m, 2)); r = np.where(r.sum(1, keepdims=True) > 1, 1 - r, r)
        if m == 1: r[:] = 1 / 3
        A0, B0, C0 = V[F[j]]; X = A0 + r[:, :1] * (B0 - A0) + r[:, 1:] * (C0 - A0); n = N[j]
        for x in X:
            # vue du dehors ?
            if T.ray_cast(Vector(x + n * 1e-4), Vector(n), .3)[0] is not None: continue
            o = x - n * 1e-5; h = None; dd = 0.0
            for _ in range(8):
                h, nn, k, d = T.ray_cast(Vector(o), Vector(-n), .5 - dd)
                if h is None: break
                dd += d
                if I[k] != k_ and N[k] @ n > .3: break
                o = np.array(h) - n * 1e-5
            else: h = None
            if h is None: sans += 1
            else: h_.append(dd); X_.append(x)
    if h_: h_ = np.array(h_); X_ = np.array(X_); j = int(h_.argmax()); print("HAUT %-32s sur %-20s hauteur min %.4f mediane %.4f p95 %.4f max %.4f in en %s ; sans support a .5 in : %d sur %d" % (p["nom"], SUR.get(p["nom"], ""), h_.min(), np.median(h_), np.percentile(h_, 95), h_.max(), X_[j].round(2).tolist(), sans, len(h_) + sans), flush=True)
