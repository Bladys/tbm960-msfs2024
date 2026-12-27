from com import *
import collections
def pose(g, a, t):
    over = collections.defaultdict(dict)
    for (ni, path), (T, V, interp) in anim(g, a).items():
        if len(T) == 1 or t <= T[0]: v = V[0]
        elif t >= T[-1]: v = V[-1]
        else:
            j = np.searchsorted(T, t) - 1; u = (t - T[j]) / (T[j+1] - T[j]); v0, v1 = V[j], V[j+1]
            if interp == "STEP": v = v0
            else:
                if path == "rotation" and np.dot(v0, v1) < 0: v1 = -v1
                v = v0 * (1-u) + v1 * u
        if path == "rotation": v = v / np.linalg.norm(v)
        over[ni][path] = v
    return over
def worlds(g, over=None):
    memo = {}
    return {g.name(i): world(g, i, over, memo) for i in range(len(g.nodes))}
def diff(M1, M2):
    d = np.linalg.norm(M1[:3,3]-M2[:3,3]) * 1000
    R = M1[:3,:3].T @ M2[:3,:3]
    ang = np.degrees(np.arccos(np.clip((np.trace(R)/ (np.linalg.norm(M1[:3,0])*np.linalg.norm(M2[:3,0])) - 1)/2, -1, 1)))
    return d, ang, np.abs(np.linalg.norm(M1[:3,:3],axis=0)-np.linalg.norm(M2[:3,:3],axis=0)).max()
for k in range(5):
    ref = lod("FUSELAGE", k, REF); gs = {m: lod(m, k, PK + "/attachments/Rays/TBM960_%s/model" % m.capitalize()) for m in MODS}
    ra = {a["name"]: a for a in ref.d.get("animations", [])}; na = collections.defaultdict(list)
    for m, g in gs.items():
        for a in g.d.get("animations", []): na[a["name"]].append((m, a))
    multi = {n: [m for m,_ in v] for n, v in na.items() if len(v) > 1}
    print("LOD%d anims ancien %d nouveau %d ; absentes %s ; en plus %s ; dans plusieurs modules %s" % (k, len(ra), len(na), sorted(set(ra)-set(na)), sorted(set(na)-set(ra)), multi))
    # poses au repos de tous les noeuds
    rw = worlds(ref); worst = (0,0,0,None)
    parbad = []
    for m, g in gs.items():
        w = worlds(g)
        for n, M in w.items():
            if n in rw:
                d = diff(rw[n], M); 
                if d[0] > worst[0]: worst = (d[0], worst[1], worst[2], n)
                if d[1] > worst[1]: worst = (worst[0], d[1], worst[2], worst[3])
                if d[2] > worst[2]: worst = (worst[0], worst[1], d[2], worst[3])
                pr = ref.pname(ref.names().index(n)); pn = g.pname(g.names().index(n))
                if pr != pn and not (pr in ("TBM960_FUSELAGE",) and pn and pn.startswith("TBM960_")): parbad.append((m, n, pr, pn))
    print("  repos: ecart max %.4f mm %.4f deg echelle %.5f (%s) ; peres differents %s" % (worst[0], worst[1], worst[2], worst[3], parbad[:8]))
    mx = (0, 0, None); durbad = []
    for name, lst in na.items():
        if name not in ra: continue
        m, a = lst[0]; g = gs[m]
        T1 = np.unique(np.concatenate([v[0] for v in anim(ref, ra[name]).values()])); T2 = np.unique(np.concatenate([v[0] for v in anim(g, a).values()]))
        if abs(T1.max()-T2.max()) > 1e-4 or abs(T1.min()-T2.min()) > 1e-4: durbad.append((name, T1.min(), T1.max(), T2.min(), T2.max()))
        c1 = {(ref.name(n), p) for n, p in anim(ref, ra[name])}; c2 = {(g.name(n), p) for n, p in anim(g, a)}
        if c1 != c2: print("   canaux differents", name, "perdus", sorted(c1-c2)[:6], "en plus", sorted(c2-c1)[:6])
        ts = np.unique(np.concatenate([T1, T2, T1.min() + (T1.max()-T1.min())*np.linspace(0,1,41)]))
        for t in ts:
            w1 = worlds(ref, pose(ref, ra[name], t)); w2 = worlds(g, pose(g, a, t))
            for n in w2:
                if n in w1:
                    d, ang, s = diff(w1[n], w2[n])
                    if d > mx[0]: mx = (d, mx[1], (name, n, float(t)))
                    if ang > mx[1]: mx = (mx[0], ang, mx[2])
    print("  animations: ecart max %.4f mm %.4f deg %s ; durees differentes %s" % (mx[0], mx[1], mx[2], durbad))
