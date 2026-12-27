"""croise les rayons de plusieurs photos : points homologues -> position H par moindres carres, avec l'ecart par photo"""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from lev3 import *; from cam980 import p980, r980; from cam330 import p330, r330; from camh3 import ph3, rh3
DEC3 = np.zeros(2)          # camera n330 refaite avec le vrai centre optique : plus de biais local
def ray(nom, px):
    px = np.array(px, float); o, d = {"980": lambda: r980(px), "330": lambda: r330(px - DEC3), "hls": lambda: rh3(px)}[nom](); d = d[0] if np.ndim(d) > 1 else d; return np.asarray(o, float).ravel(), d / np.linalg.norm(d)
def croise(**k):
    A = np.zeros((3, 3)); b = np.zeros(3); L = []
    for n, px in k.items(): o, d = ray(n[1:], px); M = np.eye(3) - np.outer(d, d); A += M; b += M @ o; L.append((n, o, d))
    P = np.linalg.solve(A, b); return P, {n: round(float(np.linalg.norm((np.eye(3) - np.outer(d, d)) @ (P - o))), 2) for n, o, d in L}
if __name__ == "__main__":
    for nom, k in [("PULL bout droit ext", dict(_980=(467, 675), _330=(117, 707), _hls=(796, 658))), ("PULL bout droit int", dict(_980=(459, 678), _330=(93, 723), _hls=(775, 664))), ("PULL limite rouge/blanc ext", dict(_980=(446, 640), _330=(40, 655), _hls=(757, 585))),
                   ("HOLD sommet ext", dict(_980=(480, 668), _330=(173, 691), _hls=(890, 596))), ("HOLD bout droit", dict(_980=(496, 711), _330=(240, 770), _hls=(932, 660))), ("bouton", dict(_980=(478, 706), _330=(172, 772), _hls=(865, 684))), ("bouche", dict(_980=(571, 702), _hls=(1166, 583)))]:
        P, e = croise(**k); print(nom, P.round(2), "ecarts", e)
        for a, b in (("_980", "_hls"), ("_980", "_330")):
            if a in k and b in k: Q, e = croise(**{a: k[a], b: k[b]}); print("     ", a, b, Q.round(2), e)
