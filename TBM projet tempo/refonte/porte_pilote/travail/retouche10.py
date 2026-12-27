S="H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage/"; f=S+"pieces_fus_porte_pilote.py"; t=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]); t=t.replace(a,b)
r("    return paroi(r) - bosse_pm(P, r)\n",'''    p = paroi(r); k = np.nonzero((np.abs(qv(P)[0] - PM_Q[0]) < PM_Q[1]) & (np.abs(r[4]) < 3.2) & (r[2] < -2.45) & (r[2] > -5.0) & (P[:, 2] > -141) & (P[:, 1] > 16))[0]
    if len(k): q = r[:2, k].T; u, v = (paroi5(q, np.full(len(k), x), r[12, k]) for x in (-2.45, -2.35)); w = lisse_(fond_pm(qv(P[k])[0]), 0, .25); p[k] = p[k] * (1 - w) + (u + (u - v) * (-2.45 - r[2, k]) * 10) * w          # sous la bosse, la paroi file tout droit : le petit chanfrein du bord y faisait un pli
    return p - bosse_pm(P, r)
''')
r("PM_H, PM_C, PM_Q = .24, .13,","PM_H, PM_C, PM_Q = .22, .08,")
r("np.where(np.abs(bosse_pm(P, REL(P))) > .01, .70,","np.where(np.abs(bosse_pm(P, REL(P))) > .01, .55,")
open(f,"w",encoding="utf-8",newline="\n").write(t)
f=S+"dessins_fus_porte_pilote.py"; t=open(f,encoding="utf-8").read()
r('c=(-124.80, 6.10), r=(1.10, 1.66), t=(-7.5, 162.0), haut=82.5, boite=(-1.675, 1.675, -.235, 1.675), limite=110.5, fleche=None, blanc="HOLD", rouge="TO UNLOCK", a_blanc=(156.5, 114.0), a_rouge=(103.2, 1.4), lettre=.262','c=(-124.80, 5.97), r=(1.06, 1.57), t=(-13.0, 156.5), haut=77.0, boite=(-1.59, 1.59, -.24, 1.585), limite=105.0, fleche=None, blanc="HOLD", rouge="TO UNLOCK", a_blanc=(151.0, 108.5), a_rouge=(97.7, -4.1), lettre=.248')
r("pt(r0 + .012, 103.0 - 23.6 * k / 30) for k in range(31)] + [pt(.925, 91.2)]","pt(r0 + .012, 97.5 - 23.6 * k / 30) for k in range(31)] + [pt(1.005, 85.7)]")
r("c=(-128.32, 6.49)","c=(-128.32, 6.46)")
open(f,"w",encoding="utf-8",newline="\n").write(t)
