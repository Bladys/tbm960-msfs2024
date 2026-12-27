"""chocs_cm.py [src=essai|avion] : un de mes tubes traverse-t-il une autre piece ? Le long de l'axe, distance a la surface etrangere la plus proche, comparee au rayon ; on ignore les 1,2 r + .45 in de chaque bout (raccords). Et boites englobantes comparees au depart."""
import sys, re
src = open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/cables_moteur/travail/bouts_cm.py", encoding="utf-8").read()
exec(src[:src.index("BO = {}")])
import atelier as AT
TT = tubes + [(n, t) for n, p in D.items() if n not in MES for t in getattr(p, "tubes", [])]; out = []
for n, t in tubes:
    P = np.asarray(t["P"], float); rr = np.asarray(t["r"], float) * np.ones(len(P))
    if len(P) < 2 or rr.max() < .05: continue
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; g = np.arange(0, l[-1], .12); G = np.stack([np.interp(g, l, P[:, i]) for i in range(3)], 1); r_ = np.interp(g, l, rr); m = 1.2 * rr.max() + .45; ok = (g > m) & (g < l[-1] - m)
    if not ok.any(): continue
    G, g, r_ = G[ok], g[ok], r_[ok]; vo = A.query_ball_point(G, r_ * .80); H = {}
    for i, j in enumerate(vo):
        j = np.array(j, int); j = j[TI[j] != t["no"]] if len(j) else j
        if len(j):
            q = np.linalg.norm(X[j] - G[i], axis=1); k_ = int(np.argmin(q)); H.setdefault(int(S[j[k_]]), []).append((float(r_[i] - q[k_]), i))
    for s_, L in H.items():
        d, i = max(L); t2 = next((u[1] for u in TT if u[1]["no"] == TI[o[deb[s_]]]), None)
        if t2 is not None:                                                                  # tube contre tube : recouvrement vrai (somme des rayons moins ecart des axes) ; meme axe = manchon ou graine
            P2 = np.asarray(t2["P"], float); R2 = np.asarray(t2["r"], float) * np.ones(len(P2)); B_ = []
            for q, i in L:
                a_, b_ = P2[:-1], P2[1:]; w = b_ - a_; k_ = np.clip(((G[i] - a_) * w).sum(1) / np.maximum((w * w).sum(1), 1e-12), 0, 1); e_ = np.linalg.norm(a_ + w * k_[:, None] - G[i], axis=1); m_ = int(np.argmin(e_)); B_.append((float(r_[i] + R2[m_] - e_[m_]) if e_[m_] > .35 * max(r_[i], R2[m_]) else 0., i))
            d, i = max(B_)
        elif diag[s_] < 2.6 * r_[i] + .5: continue                                          # embout ou bague coaxiale
        if d > .02: ot = [u for u in tubes if u[1]["no"] == TI[o[deb[s_]]]]; out.append((d, len(L), n, "%s:%d" % t["qui"][0][:2], t["fin"], round(float(r_[i]), 3), "(%.2f ; %.2f ; s %.2f)" % (G[i][0], G[i][1], -3.85 - G[i][2]), nom[s_], ot[0][1]["fin"] if ot else ""))
for x in sorted(out, reverse=True): print("%.3f in  %2d  %s" % (x[0], x[1], "  ".join(map(str, x[2:]))))
print(len(out), "traversees")
