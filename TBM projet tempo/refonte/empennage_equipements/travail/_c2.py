import sys; f=sys.argv[1]; s=open(f,encoding="utf-8").read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r('T, K, D = [], [], []\n','T, K, D, Q, V = [], [], [], [], {}\n')
r('C = coins(o.data); g','C = coins(o.data); mt = np.array([V.setdefault(x.name, len(V)) if x else 0 for x in o.data.materials] or [0]); g')
r('K.append(case[st[k]])','K.append(case[st[k]]); Q.append(mt[np.minimum(C["mi"][n[k]], len(mt) - 1)])')
r('T, k = T[o], k[o]; b','T, k, Q = T[o], k[o], np.concatenate(Q)[o]; b')
r('s, P = range_image(I, marge)','cl = {i: int(np.bincount(Q[b[i]:b[i + 1]]).argmax()) for i in range(len(N))}; s, P = range_image(I, marge, cl=cl)')
open(f,"w",encoding="utf-8").write(s)
