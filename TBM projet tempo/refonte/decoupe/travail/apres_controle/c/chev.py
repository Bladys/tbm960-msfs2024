from raster import *
for k in (0,1):
    s = Scene(newg((k,k,k,k)))
    i = np.nonzero(s.blend)[0]
    B = np.array([(1/3,1/3,1/3),(.8,.1,.1),(.1,.8,.1),(.1,.1,.8),(.45,.45,.1),(.45,.1,.45),(.1,.45,.45)])
    P = np.einsum("kj,tjc->tkc", B, s.X[i]).reshape(-1,3); I = np.repeat(i, len(B))
    found = {}
    cell = {}
    for p, t in zip(P, I): cell.setdefault(tuple(np.floor(p/.02).astype(int)), []).append(t)
    for c, ts in cell.items():
        ts = list(dict.fromkeys(ts))
        if len({s.mod[t] for t in ts}) < 2: continue
        for a in ts:
            na = s.N[a]/np.linalg.norm(s.N[a])
            for b in ts:
                if s.mod[b] <= s.mod[a]: continue
                nb = s.N[b]/np.linalg.norm(s.N[b])
                if na@nb < .9: continue
                d = abs((s.X[b].mean(0)-s.X[a,0])@na)
                if d > .004: continue
                # recouvrement dans le plan
                e1 = s.X[a,1]-s.X[a,0]; e1/=np.linalg.norm(e1); e2 = np.cross(na,e1)
                pr = lambda T: np.c_[(T-s.X[a,0])@e1, (T-s.X[a,0])@e2]
                A2, B2 = pr(s.X[a]), pr(s.X[b])
                def sep(U,V):
                    for j in range(3):
                        ed = U[(j+1)%3]-U[j]; n = np.array((-ed[1],ed[0])); n/=max(np.linalg.norm(n),1e-12)
                        x, y = U@n, V@n
                        if x.max() <= y.min()+2e-4 or y.max() <= x.min()+2e-4: return True
                    return False
                if sep(A2,B2) or sep(B2,A2): continue
                key = (MODS[s.mod[a]], str(s.node[a]), str(s.mat[a]), MODS[s.mod[b]], str(s.node[b]), str(s.mat[b]))
                found.setdefault(key, set()).add((int(a),int(b), round(float(d)*1000,2)))
    print("niveau", k, "recouvrements de transparences entre modules :", len(found))
    for key, v in found.items():
        a, b, d = next(iter(v)); print("   ", key, len(v), "paires, ex. a", s.X[a].mean(0).round(3), "ecart mm", d)
