S="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges/src/siege.py"
s=open(S,encoding="utf8").read(); a="w, s = pts.T; V = F(w, s); lw = 40.0;"; assert s.count(a)==1
s=s.replace(a,"""w, s = pts.T; V = F(w, s); lw = 40.0
    ex = [((0.0, s_), c.dessus(L, q_)) for s_, q_ in zip(st, qt)] + [((w_, 1.0), c.dessus(L, q_)) for w_, q_ in zip(wb, QR[1:])] + [((w_, 1.0), c.flanc(t_, 1.0)) for w_, t_ in zip(wb[len(QR) - 1:], tf[1:-1])] + [((1.0, s_), coque(tc, s_)) for s_ in (0, .93, .985, 1.0)]      # sommets du bord : exactement ceux des nappes voisines
    for (w_, s_), p_ in ex:
        for sg in (1, -1): i = int(np.argmin(np.hypot(w - w_, s - sg * s_))); assert np.hypot(w[i] - w_, s[i] - sg * s_) < 1e-6; V[i] = np.asarray(p_) * [sg, 1, 1]
    """)
open(S,"w",encoding="utf8",newline="\n").write(s)
