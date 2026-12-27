S="H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage/"; f=S+"pieces_fus_porte_pilote.py"; t=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]); t=t.replace(a,b)
r("+ .42 * np.where((P[:, 2] > -141) & (P[:, 1] > 16), fond_pm(qv(P)[0]), 0))          #","+ (.24 + .18 * fond_pm(qv(P)[0])) * montant_(P))          #")
r('def fond_pm(q):','''def montant_(P):
    """1 le long du montant oblique, 0 au retour de l'arriere et au coin avant : le conge entre la face et la paroi s'y ouvre"""
    return lisse_(P[:, 2], -139.6, -136.6) * lisse_(P[:, 1], 15.6, 18.0)


def fond_pm(q):''')
i=t.index("    k = np.nonzero((V[:, 1] > 15.6)"); j=t.index("    for c in range(3): j = J[F_[:, c]]",i)
t=t[:i]+'''    k = np.nonzero((V[:, 1] > 15.6) & (V[:, 2] > -140.5) & (r[2] < -1.25) & (np.abs(f_haut(V, 1)) < .012))[0]; J = np.full(len(V), -1); J[k] = np.arange(len(k)); pente = lambda Q: _n2(np.stack([f_haut(Q + e, 1) - f_haut(Q - e, 1) for e in np.eye(3) * .035], 1))
    G0 = pente(V[k]); a = _n2(np.cross(G0, [0.0, .6, .8])); b = np.cross(G0, a); G = G0.copy()          # montant oblique et prise de main : pente exacte de la surface, moyennee sur la taille d'une facette ; la reduction ne la froisse plus
    for R0 in (.18, .36):
        for u in range(8):
            Q = V[k] + R0 * (math.cos(u * 45 * RAD) * a + math.sin(u * 45 * RAD) * b)
            for _ in range(3): Q = Q - np.clip(f_haut(Q, 1), -.06, .06)[:, None] * G0
            g = pente(Q); c = lisse_((g * G0).sum(1), .55, .80) * (np.abs(f_haut(Q, 1)) < .02); G += g * c[:, None]
    G = _n2(G)
'''+t[j:]
r("np.where(np.abs(bosse_pm(P, REL(P))) > .01, .55,","np.where((np.abs(bosse_pm(P, REL(P))) > .01) | (montant_(P) > .5) & (np.abs(REL(P)[2] + 2.75) < .45), .55,")
r("tri=(4560, 4330, 1800)","tri=(4760, 4330, 1800)")
open(f,"w",encoding="utf-8",newline="\n").write(t)
