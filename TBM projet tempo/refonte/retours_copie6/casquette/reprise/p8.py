p="reprise/nappe_corps.py"; s=open(p,encoding="utf-8").read()
a="    fo = E_ - nE_ * (.6 * PROF"; 
if a not in s: a=s[s.index("fo = E_ - nE_ * (.6 * PROF")-0:][:26]
i=s.index("fo = E_ - nE_ * (.6 * PROF"); s=s[:i]+"i42 = int(np.searchsorted(ti[it:], 42)); gE[:i42] = gE[i42]; "+s[i:]
b="k0 = len(A); nk = len(iE);"; assert s.count(b)==1
s=s.replace(b,"dm, df_ = signee(mu, M)[0], signee(fo, M)[0]; q_ = dm > df_ - .5; mu[q_] = fo[q_]; print('gorge : points rabattus', int(q_.sum())); "+b)
open(p,"w",encoding="utf-8").write(s)
