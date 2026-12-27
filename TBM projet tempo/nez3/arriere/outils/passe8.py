Z='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/arriere/neuf/alternateur.py'
t=open(Z,encoding='utf-8',newline='').read(); rate=[]
def r(a,b,n=1):
    global t
    if t.count(a)!=n: rate.append((t.count(a),a[:110])); return
    t=t.replace(a,b)
i=t.index("    # bornier noir nervure sur le chant avant du carter"); j=t.index("\n",t.index("    p = p + aux(chc(.11, \"visserie\"), [(0, 0)]).T(repere(l(*polaire(2.42, 96), 54.16), z))",i))
t=t[:i]+'''    # couvercle noir lisse sur la face avant du carter, bossage du bas et deux vis zinguees [F] (vue 892)
    sect = lambda a0, a1, r0, r1, n: [polaire(r1, a0 + (a1 - a0) * i / n) for i in range(n + 1)] + [polaire(r0, a1 - (a1 - a0) * i / 3) for i in range(4)]
    p = p + bloc(adouci(sect(89, 148, 1.75, 2.52, 9), .05), 53.98, 54.43, .035, "noir_brillant", bas=.035).T(M) + bloc(adouci(sect(112, 143, 1.85, 2.44, 5), .08), 53.78, 54.02, .06, "noir_satin", bas=.06).T(M)
    for a, r_, z_ in ((95, 2.38, 53.98), (138, 2.26, 53.78)): p = p + (six_pans(.24, .13, fin="visserie") + revolution([(0, .17), (.02, .17), (.02, .10)], 12, "visserie")).T(M @ tra(*polaire(r_, a), z_) @ rot("X", 180))'''+t[j:]
r("w = [r + k * .30, r + k * .52, r + k * .90 + z * .06, r + k * 1.35 + z * .28, r + k * 1.85 + z * .48, V(15.15, 3.2, 53.15), V(14.55, 2.55, 53.05)]","w = [r + k * .30, r + k * .52 + z * .06, r + k * .82 + z * .26, r + k * 1.25 + z * .50, r + k * 1.80 + z * .74, V(15.10, 3.2, 52.88), V(14.62, 2.45, 52.88)]")
r("V(13.52, 5.7, 53.02), V(13.50, 4.4, 52.95), V(13.75, 3.0, 53.0), V(14.05, 1.9, 52.85), V(14.25, .7, 52.80)], .4)","V(14.02, 5.78, 52.95), V(14.60, 5.05, 52.72), V(14.62, 4.0, 52.60), V(14.36, 3.0, 52.55), V(14.12, 1.9, 52.60), V(14.12, .7, 52.65)], .4)")
open(Z,'w',encoding='utf-8',newline='').write(t); print(rate)
