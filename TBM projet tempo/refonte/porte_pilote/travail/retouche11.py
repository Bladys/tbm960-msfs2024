S="H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage/"; f=S+"pieces_fus_porte_pilote.py"; t=open(f,encoding="utf-8").read()
i=t.index("    p = paroi(r); k = np.nonzero((np.abs(qv(P)[0] - PM_Q[0])"); j=t.index("    return p - bosse_pm(P, r)\n",i)+len("    return p - bosse_pm(P, r)\n")
t=t[:i]+'''    p = paroi(r); b = bosse_pm(P, r); k = np.nonzero((b != 0) & (np.abs(r[4]) < 3.2) & (r[2] > -5.0))[0]
    if len(k): p[k] = paroi5(r[:2, k].T + b[k, None] * au([82.0])[1], r[2, k], r[12, k])          # la paroi elle-meme, deplacee vers la glace : aucun saut a son petit chanfrein
    return p
'''+t[j:]; open(f,"w",encoding="utf-8",newline="\n").write(t)
