import sys; sys.dont_write_bytecode = True
exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/tuyaux/essais/p24.py", encoding="utf-8").read().split("INT = {")[0])
src = open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/tuyaux/essais/p24.py", encoding="utf-8").read(); exec("def bord" + src.split("def bord")[1].split("PX =")[0])
from formes import souple
HAUT = {"906": [(420,628),(440,634),(460,640),(480,646),(500,651),(520,657),(540,661),(560,667),(578,673),(603,670),(620,655),(630,645),(640,635),(650,626),(660,618),(670,610),(680,603)],
        "874": [(349,625.5),(372,632.5),(394,642),(419,655),(441,663),(460.5,670),(474,673)], "873": [(301,459),(322,464),(345,474),(369,486),(392,498),(413,503.5),(428,506.5)]}
BAS = {"906": [(390,716),(420,723),(440,729),(460,735),(480,742),(500,750),(520,757),(540,763),(560,766)], "874": [(322,698),(338,703),(360.5,713),(383,723),(402,731),(424,739.5),(447,745)], "873": [(286.5,524),(304,533),(322,542),(342,550.6),(363,559.4),(383.5,568)]}
Sx = [31.0, 33.0, 35.0, 36.5, 38.0, 39.3, 40.6, 42.2]; X0 = [16.3, 16.38, 16.3, 15.6, 14.7, 14.05, 13.6, 13.35]; Y0 = [2.5, 2.48, 2.35, 1.95, 1.5, 1.65, 2.3, 3.3]
def courbe(w): return souple(np.array([w[:8], w[8:16], Sx]).T, .2)
def res(w, det=False):
    P = courbe(w); r = w[16]; R, D = [], {}
    for s, M in ((1, HAUT), (-1, BAS)):
        for v, L in M.items():
            best = None
            B = bord(P, v, r, s * SG); e = [dist(np.array(q, float), B) for q in L]; R += e; D[(v, "haut" if s > 0 else "bas")] = np.round(e, 1).tolist()
    k = np.array(w[:8]); y = np.array(w[8:16]); R += list(LX * (k - X0)); R += list(6 * np.diff(k, 2)) + list(3 * np.diff(y, 2)); return D if det else np.array(R)
for SG in (1, -1):
    w0 = np.array(X0 + Y0 + [.85]); LX = 6.0; print(SG, round(float((res(w0) ** 2).mean()) ** .5, 1))
    if (res(w0) ** 2).mean() > 3000: continue
    for LX in (30.0, 6.0, 1.5):
        s = least_squares(res, w0, loss="soft_l1", f_scale=3); w = s.x; print("LX", LX, "cout", round(s.cost, 1), "rayon", w[16].round(3)); print("   x", w[:8].round(2).tolist()); print("   y", w[8:16].round(2).tolist())
        if LX == 6.0:
            for k, e in res(w, True).items(): print("      ", k, e)
