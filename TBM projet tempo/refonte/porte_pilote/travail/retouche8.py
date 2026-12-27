S="H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage/"; f=S+"pieces_fus_porte_pilote.py"; t=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]); t=t.replace(a,b)
r("(r[2] > -3.2) & (r[2] < -1.2) & (P[:, 2] > -141))[0]","(r[2] > -4.4) & (r[2] < -1.2) & (P[:, 2] > -141))[0]")
r("b[k] = (1 - lisse_(np.abs(q[k] - PM_Q[0]), PM_Q[1] - PM_Q[2], PM_Q[1])) * (PM_H * c(d + 2.36, .80) - PM_C * c(d + 1.66, .44))","b[k] = fond_pm(q[k]) * (PM_H * (1 - lisse_(d, -2.45, -1.25)) - PM_C * c(d + 1.70, .48))")
r("def bosse_pm(P, r):",'''def fond_pm(q):
    """fondu de la prise de main le long du montant : 1 au milieu, 0 aux deux bouts, a tangente nulle"""
    return 1 - lisse_(np.abs(q - PM_Q[0]), PM_Q[1] - PM_Q[2], PM_Q[1])


def bosse_pm(P, r):''')
r("[.36, .20])) * (1 - ap) + .11 * ap)          #","[.36, .20])) * (1 - ap) + .11 * ap + .42 * np.where((P[:, 2] > -141) & (P[:, 1] > 16), fond_pm(qv(P)[0]), 0))          #")
open(f,"w",encoding="utf-8",newline="\n").write(t)
