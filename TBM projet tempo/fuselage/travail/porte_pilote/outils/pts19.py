import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()):
    from pts2 import *
import cam330n as N3
from cam980 import r980, p980
from camh3 import rh3, ph3
def ray2(n, px): o, d = {"980": lambda: r980(px), "330": lambda: N3.r330(px), "hls": lambda: rh3(px)}[n](); d = np.asarray(d, float).reshape(-1, 3)[0]; return np.asarray(o, float).ravel(), d / np.linalg.norm(d)
def croise2(**k):
    A = np.zeros((3, 3)); b = np.zeros(3); L = []
    for n, px in k.items(): o, d = ray2(n[1:], px); M = np.eye(3) - np.outer(d, d); A += M; b += M @ o; L.append((n, o, d))
    P = np.linalg.solve(A, b); return P, {n: round(float(np.linalg.norm((np.eye(3) - np.outer(d, d)) @ (P - o))), 2) for n, o, d in L}
def info(P): r = REL(np.asarray(P, float)[None])[:, 0]; return "s %.1f e %.2f d %.2f" % (s_ex(P), r[3], r[2])
def montre(n, **k):
    P, e = croise2(**k); print("%-26s H (%.2f %.2f %.2f) %s | %s | f_bas %.2f f_haut %.2f f_acc %.2f" % (n, *P, info(P), e, f_bas(P[None])[0], f_haut(P[None])[0], f_acc(P[None])[0])); return P
if __name__ == "__main__":
    D = 30.
    for P in ([23.5, 6, -124.5], [22, 5.6, -119.3], [20, -10, -125]):
        P = np.array(P, float); J = np.array([N3.p330(P + e)[0] - N3.p330(P - e)[0] for e in np.eye(3) * .5]); print("px/in n330 en", P, "dx", J[0].round(1), "dy", J[1].round(1), "da", J[2].round(1))
    for n, k in [("PULL bout droit ext", dict(_980=(467, 675), _330=(117, 707), _hls=(796, 658))), ("PULL bout droit int", dict(_980=(459, 678), _330=(93, 723), _hls=(775, 664))), ("PULL limite ext", dict(_980=(446, 640), _330=(40, 655), _hls=(757, 585))),
                 ("HOLD sommet ext", dict(_980=(480, 668), _330=(173, 691), _hls=(890, 596))), ("HOLD bout droit", dict(_980=(496, 711), _330=(240, 770), _hls=(932, 660))), ("bouton", dict(_980=(478, 706), _330=(172, 772), _hls=(865, 684))), ("bouche", dict(_980=(571, 702), _330=(405, 748), _hls=(1166, 583))), ("coin bas", dict(_980=(605, 1112), _330=(180, 1512)))]:
        montre(n, **k)
        if "_hls" in k: montre("   980+330", _980=k["_980"], _330=k["_330"]); montre("   hls+330", _hls=k["_hls"], _330=k["_330"])
