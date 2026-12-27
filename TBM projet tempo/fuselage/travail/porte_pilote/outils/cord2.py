"""cordon coude : trace dans l'etat ouvert, ramene ferme par l'inverse de l'etirement ; distances dans tous les etats"""
import sys
sys.argv = ["x"]
exec(open("cord1.py", encoding="utf-8").read().split("for t in (0, .14, .3, .5, .66):")[0])
R_ = .11; Mo = E[.66]["PP_CORDON"]; A = C[0]; Mr = Q.sur_cadre(Q.s_y(1.64, False), -2.62); n = Mr[:3, 2]; b = (Mo @ np.r_[C[1], 1])[:3]; u1 = (b - A) / np.linalg.norm(b - A); L1 = np.linalg.norm(b - A); v1 = n - (n @ u1) * u1; v1 /= np.linalg.norm(v1); print("normale bague", n.round(3), "u1", u1.round(3), "n.u1 %.3f" % (n @ u1), "v1", v1.round(3), "L1 %.2f" % L1)
def chemin(H): return np.array([A + s * u1 + h * v1 for s, h in H])
def ferme(P): return (np.linalg.inv(Mo) @ np.c_[P, np.ones(len(P))].T)[:3].T
def dense(P, n=60): d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return np.stack([np.interp(np.linspace(0, d[-1], n), d, P[:, k]) for k in range(3)], 1)
def essai(H, etats=(0, .14, .2, .3, .4, .5, .6, .66)):
    H = np.array([(s if s >= 0 else s, h) for s, h in H]); F0 = ferme(chemin(H)); print("ferme", F0.round(3).tolist())
    for t in etats:
        M = E[t]["PP_CORDON"]; X_ = dense((M @ np.c_[F0, np.ones(len(F0))].T)[:3].T); P = E[t]["PORTE_PILOTE"]; o = []
        for noms, MM in ((FUS, None), (POR, P)):
            for nm, N in nuage(noms, MM, cen=X_.mean(0), n=40000):
                d = np.array([np.linalg.norm(N - x, axis=1).min() for x in X_]); k = d.argmin()
                if d[k] < R_ + .03: o.append("%s %.3f (i=%d %s)" % (nm, d[k] - R_, k, X_[k].round(2)))
        print("  etat %.2f" % t, " ; ".join(o))
if __name__ == "__main__":
    essai([(-.13, -.10), (.0, -.02), (.22, .10), (.60, .19), (1.4, .22), (2.6, .20), (3.6, .11), (4.5, .03), (L1, 0)])
