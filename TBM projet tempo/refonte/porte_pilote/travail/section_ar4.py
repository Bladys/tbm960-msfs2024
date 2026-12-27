import numpy as np, sys
src = open("refonte/porte_pilote/travail/section_ar2.py", encoding="utf8").read(); exec(src.split("# lignes relevees")[0]); PTS = {"hg": ((88, 560), (425, 718), (490, 735)), "hd": ((252, 592), (557, 750), (608, 775)), "bd": ((185, 965), (482, 1003), (525, 1008)), "bg": ((22, 940), (370, 968), (425, 982))}
org = dict(c980=(120, 60, 5), cho=(90, 140, 3.2), cdh=(130, 160, 4)); im = lambda c, x, y: (c, org[c][0] + x / org[c][2], org[c][1] + y / org[c][2])
sf = np.arange(52.0, 62.0, .02); IP = lambda A: np.stack([np.interp(sf, s, A[:, k]) for k in range(3)], 1); P0f, Wf, Nf = IP(P0), IP(W), IP(N)
def sed(P):
    n = np.cross(Wf, Nf); n /= np.linalg.norm(n, axis=1)[:, None]; b = int(np.argmin(np.abs(((P - P0f) * n).sum(1)))); x = np.linalg.lstsq(np.stack([Wf[b], Nf[b]], 1), P - P0f[b], rcond=None)[0]; return sf[b], x[0], x[1]
def coupe(c, x, y, pente, base=-.80, db=-.78):
    o, d = rayon(*im(c, x, y)); m = np.linalg.norm(P0[40] - o); t = np.arange(m - 7, m + 7, .02); R = np.array([sed(o + v * d) for v in t]); g = R[:, 1] - (base - pente * (db - R[:, 2])); ok = (R[:, 2] < -1.0) & (R[:, 2] > -4) & (np.abs(R[:, 1]) < 3); j = np.nonzero(ok[:-1] & ok[1:] & (g[:-1] * g[1:] <= 0))[0]; return R[j[0]] if len(j) else np.full(3, np.nan)
for pente in (.08, .14, .45):
    print("pente", pente); T = {}
    for k, c in enumerate(("c980", "cho", "cdh")):
        A = {n: coupe(c, *PTS[n][k], pente) for n in PTS}; M_ = np.mean([A[n] for n in A], 0); la = np.mean([abs(A["hg"][2] - A["hd"][2]), abs(A["bg"][2] - A["bd"][2])]); lo = np.mean([abs(A["hg"][0] - A["bg"][0]), abs(A["hd"][0] - A["bd"][0])]); print("  ", c, "centre s %.2f d %.2f" % (M_[0], M_[2]), "large %.2f long %.2f" % (la, lo), {n: np.round(v, 2).tolist() for n, v in A.items()})
o, d = rayon(*im("c980", 328, 655)); m = np.linalg.norm(P0[40] - o)
for v in np.arange(m - 7, m + 7, .05):
    r = sed(o + v * d)
    if -3.7 < r[2] < -3.0: print("voyant (s, e, d)", np.round(r, 2).tolist(), end="  ")
print()
