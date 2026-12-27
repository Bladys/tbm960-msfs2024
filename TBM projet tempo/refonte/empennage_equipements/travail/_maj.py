import sys; f=sys.argv[1]; s=open(f,encoding="utf-8").read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:60]); s=s.replace(a,b)
r("0 if min(c[0], c[2]) <= min(c[1], c[3]) else 1\n","0 if min(c[0], c[2]) <= min(c[1], c[3]) else 1\n            plan = [abs(x[0]) < 1e-5 for x in q]; k = 1 if plan[0] and plan[2] else 0 if plan[1] and plan[3] else k      # jamais une coupe dans le plan de symétrie : l'autre flanc y aurait la même arête\n")
i=s.rindex("])")
s=s[:i]+'''    ("""    for l in range(nl):
        k = pres[vi[l]]
        if k: d = R[k] @ N[f[l]]; j = int(np.argmax(d)); C[l], n = (R[k[j]], n + 1) if d[j] > m else (C[l], n)
""", """    pris = np.zeros(nl, bool); autour = {}
    for l in range(nl):
        k = pres[vi[l]]; autour.setdefault(int(vi[l]), []).append(l)
        if k: d = R[k] @ N[f[l]]; j = int(np.argmax(d)); C[l], pris[l] = (R[k[j]], True) if d[j] > m else (C[l], False)
    for L in autour.values():                                                      # une face un peu trop tournée suit sa voisine presque plane : sinon leur arête commune ferait un pli dans le reflet
        reste = [l for l in L if not pris[l]]; bons = [l for l in L if pris[l]]
        while reste and bons:
            s_, l, b = max((float(N[f[l]] @ N[f[b]]), l, b) for l in reste for b in bons)
            if s_ < .966 or C[b] @ N[f[l]] < .82: break
            C[l] = C[b]; pris[l] = True; reste.remove(l); bons.append(l)
    n = int(pris.sum())
"""),
])
'''
open(f,"w",encoding="utf-8").write(s)
